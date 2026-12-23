"""Replay visible tool exchanges locally. No provider client, network, or DFT jobs."""
from collections import Counter
from copy import deepcopy
import argparse
import gzip
import json
import math
import os
import subprocess
import sys
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
import xml.etree.ElementTree as XML

from rdkit import rdBase

from archive import MANIFEST_SCHEMA, SCHEMA, checked, outcome, publication_sources, receipt, sha
from case_report import report, index
from study import digest, isolated, public_input, questions, read, seed
from polymer_mechanism_agent import evidence, jobs, sample_graph, session
from polymer_mechanism_agent.rule_cards import prompt_rule_cards
from dft import audit
from local_evidence import admit


def require(ok, reason):
    if not ok:
        raise ValueError(reason)


def verify_deltas(result, projection):
    """Independently subtract absolute stationary energies in both directions and references."""
    if result.get('kind')!='reaction':
        return
    points={p['side']:p for p in result['endpoints']}
    fragments=result.get('fragments', [])
    def energy(point,key):
        e=point['energy_Eh']
        if key=='electronic_only':
            return e
        if key=='with_unscaled_zpe':
            return e + sum(f for f in point['frequencies_cm1'] if f>0)/438949.2627264
        return point['thermal'][{'internal_energy':'u_Eh','enthalpy':'h_Eh','gibbs_free_energy':'g_Eh'}[key]]
    for name in ('electronic_only','with_unscaled_zpe','internal_energy','enthalpy','gibbs_free_energy'):
        saddle=energy(result['stationary'],name)
        data=projection['entry'][name+'_kJ_mol']
        for ref in ['optimized_endpoints']+(['separated_molecules'] if fragments else []):
            def total(side):
                group=[p for p in fragments if p['side']==side] if ref=='separated_molecules' else []
                return math.fsum(energy(p,name) for p in group or [points[side]])
            a,b=total('reactants'),total('products')
            gaps=(saddle-a, saddle-b, b-a)
            got=[data[ref][k] for k in ('forward','reverse','products_minus_reactants')]
            require(all(abs(v-g*2625.49964)<0.00501 for v,g in zip(got,gaps)),f'{name} {ref} energy mismatch')
            require(abs(got[0]-got[1]-got[2])<0.01001,'Broken reaction energy identity')


def verify_attempt(request, result, events):
    """Independently check admission and a fresh read-back without importing PySCF."""
    audit.path(request['calculation'],result,events)
    copy=deepcopy(result)
    admit(request,copy)
    require(copy==result,'Stored point or derived quantity inconsistent')
    row=dict(id='replay', request=json.dumps(request),result=json.dumps(result), state='computed')
    public=evidence._public(row)
    verify_deltas(result,public)
    return public


def evidence_results(folder, record):
    public={}
    with evidence.inbox() as db:
        for row in db.execute("SELECT * FROM evidence WHERE state='computed'"):
            public[row['id']]=evidence._public(row)
    for item in record['dft']:
        data=read(folder/item['file'])
        require(all(data[k]==v for k,v in item.items()),'Calculation metadata mismatch')
        req,raw=data['request'],data['result']
        key=evidence.digest([req[k] for k in ('protocol','method','calculation')])
        require(key==item['job'],'Calculation identity mismatch')
        events=[]
        if item.get('trace'):
            payload=checked(gzip.decompress((folder/item['trace']).read_bytes()))
            events=list(map(json.loads,payload.splitlines()))
        if item['state']=='computed':
            out=verify_attempt(req,raw,events)
        else:
            require(item['state']=='failed' and raw.get('error') and 'entry' not in raw,'Invalid failure record')
            out=evidence._public(dict(id=key,request=json.dumps(req),result=json.dumps(raw),state='failed'))
        out['id']=key
        public[key]=out
    return public


def replay(folder, r, question, config, *, exposure=None):
    require(r['question_hash']==digest(question) and r['id']==folder.name and r['schema']==SCHEMA,'Question mismatch')
    calls={c['id']:c for t in r['turns'] for c in t['calls']}
    current=0
    errors=[]
    def exchange(messages,tools):
        nonlocal current
        t=r['turns'][current]
        current+=1
        if exposure is not None:
            functions = [tool['function'] for tool in tools]
            for f in functions:
                if f['name'] == 'evidence':
                    exposure['evidence_turns'] += 1
                    if 'compute' in f['parameters']['properties']['action']['enum']:
                        exposure['compute_turns'] += 1
            if primitives and primitives in messages[0]['content']:
                exposure['primitive_turns'] += 1
            if cards and cards in messages[0]['content']:
                exposure['comparison_turns'] += 1
        if public_input(messages,tools,question)!=t['input_hash']:
            errors.append(f'Visible input at call {current}')
        msg=dict(role='assistant',content=t['text'] if t['calls'] else r['answer'] or r['unconfirmed_text'] or '')
        if t['calls']:
            msg['tool_calls']=[dict(id=c['id'],type='function',function=dict(name=c['name'],arguments=c['arguments']))
                               for c in t['calls']]
        return msg, {}
    execute=session.execute

    def replay_tool(root,state,name,args,key,**kwargs):
        info=calls[key]['receipt']
        if name=='define_structure' and 'sample_seed' in info:
            with patch.object(sample_graph,'randbits',return_value=info['sample_seed']):
                return execute(root,state,name,args,key,**kwargs)
        value=execute(root,state,name,args,key,**kwargs)
        if name!='evidence':
            return value
        # Recompute request validation and cache keys. Results arriving asynchronously are observations.
        saved=info['result']
        if value.get('status')!='returned' or args.get('action') not in ('compute','read'):
            return value
        if args['action']=='compute' and saved.get('id')!=value.get('id'):
            errors.append(f'Request identity for {key}')
        if value.get('card')!=saved.get('card') or value.get('cards')!=saved.get('cards'):
            errors.append(f'Literature lookup for {key}')
        for record in saved.get('records', []):
            if record['state'] in ('computed','failed') and public.get(record['id'])!=record:
                errors.append(f'Numerical readback for {key}')
        return deepcopy(saved)

    with TemporaryDirectory() as temp, isolated(Path(temp)):
        require(seed()==config['snapshot']['evidence'],'Wrong baseline')
        public=evidence_results(folder,r)
        cards=evidence.render(evidence.snapshot(), config['language'])
        primitives=prompt_rule_cards(config['language'])
        with patch.object(session,'execute',replay_tool),patch.object(jobs,'register'), \
                patch.object(jobs,'launch',side_effect=AssertionError('No launch in offline replay')):
            # Invalid proposals are expected during replay. Compare every tool
            # error below instead of printing the parser's original diagnostics.
            with rdBase.BlockLogs():
                session.ask(question,Path(temp)/'session',language=config['language'],origin='research',
                            custom_rules=[],exchange=exchange,local_sources=True,max_calls=config['max_calls'])
        state=read(Path(temp)/'session/session.json')
        require(current==len(r['turns']) and calls.keys()==state['journal'].keys(),'Reply or action count')
        for key,entry in state['journal'].items():
            item=receipt(entry)
            want=dict(calls[key]['receipt'])
            want.pop('submitted',None)
            if item!=want:
                errors.append(f'Receipt {key} ({entry["tool"]})')
        for key,value in outcome(state).items():
            if value!=r[key]:
                errors.append(key)
    require(not errors, f"{r['id']} mismatch: "+', '.join(errors[:6]))
    return state


def verify(folder, on_record=None):
    config=read(folder/'manifest.json')
    require(config['schema']==MANIFEST_SCHEMA and list(config['files'])==list(questions()),'Batch identity')
    require(publication_sources(config)==config.get('publication'), 'Publication sources or original snapshot differ')
    files={'manifest.json','README.md'}
    records={}
    runs = {n:run for run in config['runs'] for n in run['cases']}
    previous_end = 0
    for n,q in questions().items():
        run = runs[n]
        case=folder/n
        require({'record.json','README.md'} <= config['files'][n].keys(),f'Incomplete record {n}')
        for name,expected in config['files'][n].items():
            path=case/name
            require(path.resolve().is_relative_to(case.resolve()) and sha(path)==expected,f'Invalid attachment {n}/{name}')
            files.add(f'{n}/{name}')
            if path.suffix!='.gz':
                checked(path.read_bytes())
        r=records[n]=read(case/'record.json')
        start = run['started'] + r['offset_s']
        require(r['offset_s'] >= 0 and start >= previous_end - .0002 and r['elapsed_s'] >= 0,
                f'Overlapping sessions at {n}')
        previous_end = start + r['elapsed_s']
        require(previous_end <= run['finished']+.0002, f'Invalid duration at {n}')
        require(0 < len(r['turns']) <= config['max_calls'], f'Request count at {n}')
        require(all(0 <= t['at_s'] <= t['received_s'] <= r['elapsed_s'] for t in r['turns']), f'Turn timing at {n}')
        require(all(a['received_s'] <= b['at_s'] for a,b in zip(r['turns'],r['turns'][1:])), f'Overlapping requests at {n}')
        for t in r['turns']:
            tokens=t['tokens']
            require(set(tokens)=={'input','output','cached'} and
                    all(type(v) is int and v>=0 for v in tokens.values()) and tokens['cached']<=tokens['input'],
                    f'Invalid token counts at {n}')
        listed={'record.json','README.md'}
        if r['path']['steps']:
            listed.add('path.svg')
        for i,item in enumerate(r['dft'],1):
            require(item['file']==f'dft/{i:02d}.json',f'Unexpected computation file at {n}')
            listed.add(item['file'])
            if item.get('trace'):
                require(item['trace']==f'dft/{i:02d}.path.jsonl.gz',f'Unexpected trajectory at {n}')
                listed.add(item['trace'])
        require(listed==set(config['files'][n]),f'Attachment set mismatch {n}')
        exposure=Counter()
        state=replay(case,r,q,config,exposure=exposure)
        if on_record is not None:
            on_record(n, r, state, exposure)
        with rdBase.BlockLogs():
            views=report(r,q,config['live'],state)
        for name,content in views.items():
            if name.endswith('.svg'):
                XML.fromstring(content)
            require(content==(case/name).read_text(encoding='utf8'),f'Presentation mismatch {n}/{name}')
        if int(n)%10==0:
            print(n,'replayed',flush=True)
    require(sha(folder/'README.md')==config['index_hash'] and
            (folder/'README.md').read_text(encoding='utf8')==index(config,records),'Index mismatch')
    require(files=={p.relative_to(folder).as_posix() for p in folder.rglob('*') if p.is_file()},'Unlisted files')
    for run in config['runs']:
        require(sum(len(records[n]['turns']) for n in run['cases']) == run['requests'], 'Run accounting')
    turns=[t for r in records.values() for t in r['turns']]
    require(len(turns)==config['requests'],'Accounting mismatch')
    attempts = sum(len(r['dft']) for r in records.values())
    reproduced = sum('error' in c['receipt'] for t in turns for c in t['calls'])
    print(f'Verified {len(records)} cases and {len(turns)} model responses. '
          f'DFT attempts: {attempts}. Recorded tool errors reproduced: {reproduced}.')


def verify_commit(config):
    """Compare all recorded file digests with each execution commit in local Git history."""
    for run in config['runs']:
        verify_execution(run)


def verify_execution(run):
    import hashlib
    import io
    import re
    import tarfile
    from study import ROOT

    commit = run['commit']
    require(re.fullmatch('[0-9a-f]{40}', commit), 'A Git execution commit is required')
    files = run['files']
    data = subprocess.check_output(['git', 'archive', '--format=tar', commit, '--', *files],
                                   cwd=ROOT, env=dict(os.environ, GIT_NO_LAZY_FETCH='1'))
    with tarfile.open(fileobj=io.BytesIO(data)) as source:
        for name, expected in files.items():
            payload = source.extractfile(name).read()
            if Path(name).suffix not in ('.woff2', '.ico'):
                payload = payload.replace(b'\r\n', b'\n')
            require(hashlib.sha256(payload).hexdigest() == expected, f'Execution source mismatch at {name}')
    print(f'Verified {len(files)} execution files at {commit}')


def use_recorded_seed(folder):
    """A set iteration can change the text order of simultaneous edits. Match every original byte."""
    seed = read(folder/'manifest.json').get('runtime', {}).get('hash_seed')
    if seed is None:
        return
    require(type(seed) is int and 0 <= seed < 2**32, 'Invalid recorded Python hash seed')
    if os.environ.get('PYTHONHASHSEED') != str(seed) or sys.flags.ignore_environment:
        env = dict(os.environ, PYTHONHASHSEED=str(seed))
        raise SystemExit(subprocess.call([sys.executable,'-B','-X','utf8',*sys.argv], env=env))


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('batch',type=Path)
    parser.add_argument('--check-commit', action='store_true', help='Verify the execution snapshot in a full local clone.')
    args=parser.parse_args()
    batch=args.batch.resolve()
    use_recorded_seed(batch)
    verify(batch)
    if args.check_commit:
        verify_commit(read(batch/'manifest.json'))
