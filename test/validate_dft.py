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


def check(name, folder):
    folder.mkdir(parents=True)
    os.environ['POLYMER_UI_DATA'] = str(folder.resolve())
    request = dict(action='compute', question='Can the proposed mapped channel be verified?', **PROBES[name])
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
        events = [json.loads(line) for line in gzip.decompress(run['trace']).splitlines()]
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


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('output', type=Path, help='Fresh private directory outside the repository')
    parser.add_argument('probes', nargs='*', metavar='PROBE', help=', '.join(sorted(PROBES)))
    args = parser.parse_args()
    if args.output.resolve().is_relative_to(ROOT):
        parser.error('Keep numerical test data outside the repository')
    failed = 0
    for case in args.probes or PROBES:
        try:
            check(case, args.output / case)
        except Exception as error:
            failed += 1
            print(case, repr(error), file=sys.stderr, flush=True)
    sys.exit(failed)
