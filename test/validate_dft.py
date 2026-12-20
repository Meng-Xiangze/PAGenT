"""Independent local reaction checks. Requires a configured DFT environment. No API requests."""
import argparse
import gzip
import json
import math
import os
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / x) for x in ('', 'mechanism', 'mechanism_agent', 'scripts')]
from polymer_mechanism_agent import evidence, facade, jobs

PROBES = {
    'minimum': dict(smiles='O', template='Water'),
    'cis': dict(smiles=r'F/C=C\F', template='cis-1,2-difluoroethene'),
    'trans': dict(smiles='F/C=C/F', template='trans-1,2-difluoroethene'),
    'radical': dict(smiles='[OH]', multiplicity=2, template='Hydroxyl'),
    'singlet': dict(mapped_smiles='[CH2:1]=[O:2].[NH3:3]', rule_id='primitive.cyclic_4center',
                    atom_roles=dict(v1=3, v2=1, v3=2, v4='H@3')),
    'doublet': dict(mapped_smiles='[OH:1].[OH2:2]', rule_id='primitive.radical_3center_relay',
                    atom_roles=dict(a=1, b='H@2', c=2)),
    'bicarbonate': dict(mapped_smiles='[O-:1][C:2](=[O:3])[OH:4]', rule_id='primitive.polar_3center_relay',
                        atom_roles=dict(a=1, b='H@4', c=4), medium='water'),
    'addition': dict(scan=True, mapped_smiles='[H:1].[CH2:2]=[O:3]', rule_id='primitive.radical_3center_relay',
                     atom_roles=dict(a=1, b=2, c=3)),
    'hydration': dict(scan=True, mapped_smiles='[OH-:1].[CH2:2]=[O:3]', medium='water',
                      rule_id='primitive.polar_3center_relay', atom_roles=dict(a=1, b=2, c=3)),
    'ion': dict(mapped_smiles='[Cl-:1].[CH3:2][Cl:3]', rule_id='primitive.polar_3center_relay',
                atom_roles=dict(a=1, b=2, c=3), medium='water')
}


def proposal(name):
    return dict(action='compute', question='Can the proposed mapped channel be verified?', **PROBES[name])


def check(name, folder):
    folder.mkdir(parents=True)
    os.environ['POLYMER_UI_DATA'] = str(folder.resolve())
    request = proposal(name)
    errors = facade.schema_problems(request, evidence.tool(facade._schema)['function']['parameters'])
    if errors:
        raise ValueError(errors)
    job = evidence.handle(request, session={})
    print(name, job, flush=True)
    if job.get('state') != 'queued':
        raise ValueError(job)
    key = job['id']
    worker = jobs.launch(key)
    if not worker:
        raise RuntimeError('Local solver unavailable')
    worker.wait()
    result, = evidence.handle(dict(action='read', id=key), session={})['records']
    (folder / 'read.json').write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding='utf8')
    with evidence.inbox() as db:
        run, = db.execute("SELECT * FROM attempts WHERE job=?", (key,))
        events = [json.loads(line) for line in gzip.decompress(run['trace'] or b'').splitlines()]
        seconds = run['finished'] - run['started']
    if worker.returncode or result['state'] != 'computed':
        raise RuntimeError(result)
    from verify_archive import verify_attempt
    with evidence.inbox() as db:
        row = db.execute("SELECT request, result FROM evidence WHERE id=?", (key,)).fetchone()
    projection = verify_attempt(json.loads(row['request']), json.loads(row['result']), events)
    if dict(projection, id=key) != result:
        raise ValueError('Read-back does not match the numerical record')
    if 'smiles' in request:
        if 'entry' in result or not result['energies']:
            raise ValueError('Incorrect standalone minimum')
        print(name, round(seconds,1), 's', result['conditions'], flush=True)
        return
    if request.get('scan'):
        profile = result['profile']
        if 'entry' in result or len(profile['distances_angstrom']) != 9:
            raise ValueError('Invalid scan readback')
        print(name, round(seconds,1), 's', profile, flush=True)
        return
    for direction in ('forward', 'backward'):
        points = [e for e in events if e['stage'] == direction]
        if len(points) < 3 or any(not e['converged'] for e in points):
            raise ValueError('Missing gradients along ' + direction)
    if request.get('medium') == 'water' and any('pcm_Eh' not in e for e in events if 'converged' in e):
        raise ValueError('Missing solvent evidence')
    for k in ('electronic_only', 'with_unscaled_zpe', 'internal_energy', 'enthalpy', 'gibbs_free_energy'):
        quantities = result['entry'][k + '_kJ_mol']
        refs = ['optimized_endpoints']
        if '.' in result['entry']['reaction']:
            refs.append('separated_molecules')
        for ref in refs:
            v = quantities[ref]
            if not math.isclose(v['forward'] - v['reverse'], v['products_minus_reactants'], abs_tol=.011):
                raise ValueError(f'{ref}: {k} reference mismatch')
    print(name, round(seconds, 1), 's', result['entry']['reaction'],
          result['entry']['gibbs_free_energy_kJ_mol'], flush=True)


def signature():
    from study import __version__, digest, fingerprint
    return dict(version=__version__, source_sha256=digest(fingerprint()))


def publish(source, destination):
    """Export only the solver observations of the independent checks."""
    from archive import checked, read, save, sha
    from study import isolated
    if read(source/'source.json') != signature():
        raise ValueError('Numerical run and source differ')
    destination.mkdir(parents=True)
    files = {}
    for name in PROBES:
        with isolated(source/name), evidence.inbox() as db:
            run, = db.execute("""SELECT a.*, e.request FROM attempts a
                                 JOIN evidence e ON e.id=a.job""")
        if run['state'] not in ('computed','failed') or run['finished'] is None:
            raise ValueError('Unfinished numerical check: '+name)
        row = dict(probe=name, job=run['job'], state=run['state'], request=json.loads(run['request']),
                   result=json.loads(run['detail']), elapsed_s=round(run['finished']-run['started'],3))
        if run['trace']:
            trace = name+'.path.jsonl.gz'
            raw = checked(gzip.decompress(run['trace']))
            save(destination/trace, gzip.compress(raw,mtime=0))
            files[trace] = sha(destination/trace)
            row['trace'] = trace
        save(destination/(name+'.json'),row)
        files[name+'.json'] = sha(destination/(name+'.json'))
    save(destination/'manifest.json',dict(**signature(),files=files))
    verify(destination)


def verify(folder):
    """Rebuild all inputs, then check identity and admission without running PySCF."""
    from archive import checked, read, sha
    from polymer_mechanism_agent.calculations import job
    from verify_archive import require, verify_attempt
    manifest = read(folder/'manifest.json')
    require(all(manifest[k]==v for k,v in signature().items()), 'Numerical checks use different source')
    files = manifest['files']
    require(set(files) == {p.name for p in folder.iterdir()}-{'manifest.json'},'Unexpected numerical files')
    require(all(sha(folder/f)==digest for f,digest in files.items()),'Numerical file checksum mismatch')
    expected = set()
    for name in PROBES:
        key = name+'.json'
        expected.add(key)
        row = json.loads(checked((folder/key).read_bytes()))
        submitted = proposal(name)
        claim = job(submitted,{})
        request = dict(claim, action=submitted['action'], question=submitted['question'])
        require(row['probe']==name and row['request']==request, name+' input drift')
        require(evidence.digest([claim[k] for k in ('protocol','method','calculation')])==row['job'],name+' task mismatch')
        events = []
        if row.get('trace'):
            trace = name+'.path.jsonl.gz'
            require(trace==row['trace'],name+' trajectory mismatch')
            expected.add(trace)
            raw = checked(gzip.decompress((folder/trace).read_bytes()))
            events = list(map(json.loads,raw.splitlines()))
        if row['state']=='computed':
            public = verify_attempt(row['request'],row['result'],events)
            data = public.get('entry',{}).get('gibbs_free_energy_kJ_mol',{})
            print(name,row['result']['kind'],len(events),'events',data)
        else:
            require(row['state']=='failed' and row['result'].get('error') and 'entry' not in row['result'],
                    name+' invalid failure')
            print(name,'failed',row['result']['error'])
    require(set(files)==expected,'Numerical file set mismatch')
    print('Verified',len(PROBES),'independent numerical checks')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('output', type=Path, nargs='?', help='Private numerical run directory')
    parser.add_argument('probes', nargs='*', metavar='PROBE', help=', '.join(sorted(PROBES)))
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument('--verify', action='store_true', help='Offline validation of published numerical checks')
    mode.add_argument('--export', type=Path, help='Export a completed private run to a new public directory')
    args = parser.parse_args()
    if args.verify:
        if args.probes:
            parser.error('Verification always covers every probe')
        verify(args.output or ROOT/'cases/numerical')
        sys.exit()
    if not args.output or args.output.resolve().is_relative_to(ROOT):
        parser.error('Keep private numerical data outside the repository')
    if args.export:
        publish(args.output,args.export)
        sys.exit()
    from study import read,write
    source = args.output/'source.json'
    if source.exists():
        if read(source)!=signature():
            parser.error('Cannot combine numerical checks from different source trees')
    else:
        if args.output.exists() and any(args.output.iterdir()):
            parser.error('Use a fresh numerical directory')
        args.output.mkdir(parents=True,exist_ok=True)
        write(source,signature())
    selected = args.probes or list(PROBES)
    if set(selected)-PROBES.keys() or len(selected)!=len(set(selected)):
        parser.error('Unknown or repeated probe')
    failed = 0
    for case in selected:
        try:
            check(case, args.output / case)
        except Exception as error:
            failed += 1
            print(case, repr(error), file=sys.stderr, flush=True)
    sys.exit(failed)
