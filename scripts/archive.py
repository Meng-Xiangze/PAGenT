"""Export compact, replayable first answers. Workspaces and credentials stay private."""
from contextlib import closing
import argparse
import gzip
import hashlib
import json
from importlib.metadata import version
import os
import platform
import re
import sqlite3
from pathlib import Path
from tempfile import TemporaryDirectory

from study import ROOT, digest, initial_snapshot, isolated, questions, read, rows
from polymer_mechanism_agent import pathway
from polymer_mechanism_agent.chemistry_drawing import pool_species, page_reaction_view
from pagent_engine.material_pool import pool_on

SCHEMA = 'pagent-first-answer/1'
PRIVATE = re.compile(r'(?i)(?:[A-Z]:[\\/]+(?:Users|Program Files)|/home/|/Users/|/tmp/|sk-[A-Za-z0-9_-]{18,}'
                     r'|bearer\s+[a-z0-9._-]{16,}|"(?:api_key|reasoning_content|provider_output|access_token)"\s*:)')


# Keep run-relative timings and source fingerprints intact when extending a study.
MANIFEST_SCHEMA = 'pagent-study/2'


def manifest(batches):
    """Factor shared settings out of one or more ordered execution batches."""
    common = ('runtime', 'live', 'language', 'max_calls')
    settings = {k:v for k,v in batches[0]['snapshot'].items() if k not in ('files', 'questions')}
    result = dict(schema=MANIFEST_SCHEMA, **select(batches[0], *common), snapshot=settings,
                  requests=0, runs=[], files={})
    for batch in batches:
        original = batch['snapshot']
        expected = dict(settings, **select(original, 'files', 'questions'))
        if any(result[k] != batch[k] for k in common) or original != expected:
            raise ValueError('Incompatible study settings')
        run = select(batch, 'commit', 'started', 'finished', 'requests')
        run.update(cases=list(batch['files']), questions=original['questions'], files=original['files'],
                   execution_sha256=digest([run['commit'], original]))
        result['runs'].append(run)
        result['requests'] += run['requests']
        result['files'].update(batch['files'])
    result['publication'] = publication_sources(result)
    return result


def publication_sources(config):
    """Check the exact prompts for each run and bind the reader to the current checkout."""
    prompts = questions()
    with TemporaryDirectory() as temp, isolated(Path(temp)):
        current = initial_snapshot()
    if config['snapshot']['model'] == 'gpt-6.3-astra':
        current.update(model='gpt-6.3-astra', api_format='chatgpt')
    if current != dict(config['snapshot'], files=current['files'], questions=digest(prompts)):
        raise ValueError('Study settings or baseline changed')
    if [n for run in config['runs'] for n in run['cases']] != list(prompts):
        raise ValueError('Missing, duplicate or out-of-order cases')
    for run in config['runs']:
        inputs = {n:prompts[n] for n in run['cases']}
        original = dict(config['snapshot'], files=run['files'], questions=digest(inputs))
        if run['questions'] != original['questions'] or digest([run['commit'], original]) != run['execution_sha256']:
            raise ValueError('Execution snapshot or original questions changed')
    return dict(questions=current['questions'], files=current['files'])


def checked(data):
    if PRIVATE.search(data.decode('utf8')):
        raise ValueError('A private field was found in the export')
    return data


def save(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    if path.suffix == '.json':
        data = json.dumps(data, ensure_ascii=False, allow_nan=False, separators=(',', ':')) + '\n'
    if isinstance(data, str):
        data = checked(data.encode('utf8'))
    path.write_bytes(data)


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def select(obj, *keys):
    return {k: obj[k] for k in keys if k in obj}


def outcome(s):
    """Only durable chemistry and public conclusions. Derive every displayed step from its receipt."""
    setup = next((e['result'] for e in reversed(s['journal'].values())
                  if e['tool']=='define_structure' and e['result'].get('status')=='accepted'), {})
    initial = setup.get('pool', {})
    final = pool_on(s).complete()
    path = pathway.snapshot(s)
    for row, op in zip(path['steps'], (o for o in s.get('exploration_log', []) if o['kind']=='step'), strict=True):
        key = op['call_id']
        e = s['journal'][key]
        if e.get('withdrawn') or e['result'].get('status')!='accepted':
            raise ValueError('Inactive reaction in retained path')
        row.update(call=key, rule=op['rule_id'], view=page_reaction_view(e['result']))
    verdict = {k:v for k,v in pathway.last_check(s).items() if k not in ('pool','pool_established')}
    plain = next((m['content'] for m in s['messages'] if m['role']=='assistant' and not m.get('tool_calls')), None)
    return dict(status=s['status'], error=s.get('error'), answer=s.get('report'),
                unconfirmed_text=plain if plain and not s.get('report') else None,
                start={**select(setup,'name','written_smiles','assumptions'), 'species':pool_species(initial),
                       'pool':initial}, conditions=s.get('model_conditions'), open_question=s.get('open_question'),
                refinement=s.get('endpoint_refinement'), path=path, verification=verdict,
                final_pool=final, final_species=pool_species(final))


def receipt(e):
    res = e['result']
    item = dict(tool=e['tool'], hash=digest(res),
                **select(res, 'status','reason_code','reason','error','n','direction','accepted_step','confirmed',
                         'endpoint_verified','withdrawn_steps','undone_pool_changes','withdrawn_proposal'))
    if e.get('withdrawn'):
        item['withdrawn'] = True
    if e['tool'] in ('inspect_motif','inspect_geometry'):
        item['result'] = {k:v for k,v in res.items() if k != 'pool'}
    if e['tool']=='evidence':
        item['result'] = res
        if e.get('submitted'):
            item['submitted'] = e['submitted']
    if e['tool']=='define_structure' and (sample := res.get('pool',{}).get('sample')):
        item['sample_seed'] = sample['seed']
    return item


def elapsed(start, end):
    return round(end - start, 4)


def turns(s, ledger, start):
    requests = [e for e in ledger if e['event']=='send']
    replies = [e for e in ledger if e['event']=='response']
    messages = [m for m in s['messages'] if m['role']=='assistant']
    result = []
    for i, (req, res, msg) in enumerate(zip(requests, replies, messages, strict=True),1):
        if not req['call']==res['call']==i or res['input_hash']!=req['input_hash']:
            raise ValueError('Broken accounting sequence')
        calls = []
        for call in msg.get('tool_calls', []):
            key = call['id']
            entry = s['journal'][key]
            calls.append(dict(id=key, **select(call['function'],'name','arguments'),
                              finished_s=elapsed(start,entry['completed_at']), receipt=receipt(entry)))
        if res['tools'] != [c['name'] for c in calls]:
            raise ValueError('Tool list differs from reply')
        result.append(dict(at_s=elapsed(start,req['at']), received_s=elapsed(start,res['at']),
                           input_hash=req['input_hash'], tokens=res['tokens'],
                           text=msg.get('content','') if calls else '', calls=calls))
    return result


def attachments(source, dest, start, finish):
    """Export attempts, including failed work and any evidence arriving after the last reply."""
    items = []
    uri = (source/'evidence.sqlite3').resolve().as_uri()+'?mode=ro'
    with closing(sqlite3.connect(uri, uri=True)) as db:
        db.row_factory = sqlite3.Row
        attempts = db.execute('''SELECT a.*,e.request FROM attempts a JOIN evidence e ON a.job=e.id
                                 ORDER BY a.started, a.sequence''')
        for n, row in enumerate(attempts,1):
            if not row['finished'] or row['state'] not in ('computed','failed'):
                raise ValueError('Do not export an unfinished calculation')
            name = f'dft/{n:02d}'
            item = dict(job=row['job'], sequence=row['sequence'], state=row['state'], file=name+'.json',
                        started_s=elapsed(start,row['started']), finished_s=elapsed(start,row['finished']),
                        late=row['finished']>finish)
            if row['trace']:
                data = checked(gzip.decompress(row['trace']))
                item['trace'] = name+'.path.jsonl.gz'
                save(dest/item['trace'], gzip.compress(data,mtime=0))
            save(dest/item['file'],dict(**item, request=json.loads(row['request']), result=json.loads(row['detail'])))
            items.append(item)
    return items


def export_case(source, dest, q, ledger, *, batch_start=None):
    s, done = read(source/'session/session.json'), read(source/'done.json')
    if done['question_hash']!=digest(q) or done['session_hash']!=digest(s):
        raise ValueError('Session changed after the first answer')
    start = done['started']
    history = turns(s,ledger,start)
    if len(history)!=done['requests'] or not history:
        raise ValueError('Missing replies')
    waits = {e['call_id']:e['at'] for e in ledger if e['event']=='calculation_wait'}
    for turn in history:
        for c in turn['calls']:
            if c['id'] in waits:
                c['wait_s'] = max(0, round(c['finished_s']-elapsed(start,waits[c['id']]),4))
    last = max([history[-1]['received_s'], *(c['finished_s'] for c in history[-1]['calls'])])
    dft = attachments(source,dest,start,start+last)
    record = dict(schema=SCHEMA, id=source.name, question_hash=digest(q), elapsed_s=elapsed(start,done['finished']),
                  turns=history, dft=dft, **outcome(s))
    if batch_start is not None:
        record['offset_s'] = elapsed(batch_start, start)
    save(dest/'record.json',record)
    return record


def runtime():
    """Export in the same environment as the study. No host name, credentials or paths."""
    value = os.environ.get('PYTHONHASHSEED')
    return dict(python=platform.python_version(),
                hash_seed=int(value) if value and value.isdecimal() else None,
                packages={name:version(name) for name in ('rdkit','numpy','networkx','openai','jsonschema','httpx')})


def build(work, dest):
    from case_report import report, index
    if dest.exists() and any(dest.iterdir()):
        raise ValueError('Specify a new export directory')
    config, total = read(work/'batch.json'), read(work/'complete.json')
    if not config['live'] and dest.is_relative_to(ROOT):
        raise ValueError('Rehearsals must remain outside the repository')
    with TemporaryDirectory() as temp, isolated(Path(temp)):
        if initial_snapshot() != config['snapshot']:
            raise ValueError('Study source changed before export')
    log = rows(work/'ledger.jsonl')
    records, hashes = {}, {}
    previous_end = config['started']
    for n,q in questions().items():
        folder = dest/n
        done = read(work/n/'done.json')
        if not previous_end <= done['started'] <= done['finished'] <= total['finished']:
            raise ValueError(f'Non-serial case timing at {n}')
        previous_end = done['finished']
        record = export_case(work/n, folder, q, [e for e in log if e.get('case')==n],
                             batch_start=config['started'])
        records[n] = record
        for name,data in report(record,q,config['live'],read(work/n/'session/session.json')).items():
            save(folder/name,data)
        hashes[n] = {p.relative_to(folder).as_posix(): sha(p) for p in sorted(folder.rglob('*')) if p.is_file()}
    if sum(len(r['turns']) for r in records.values())!=total['requests']:
        raise ValueError('Total requests disagree')
    study = manifest([dict(**config, runtime=runtime(), files=hashes, **select(total, 'finished', 'requests'))])
    save(dest/'README.md', index(study, records))
    save(dest/'manifest.json', dict(study, index_hash=sha(dest/'README.md')))
    print(f"Exported {len(records)} cases, {total['requests']} replies, {sum(len(r['dft']) for r in records.values())} numerical attempts")


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('work', type=Path, help='Completed private run')
    parser.add_argument('dest', type=Path, help='New batch directory')
    args=parser.parse_args()
    build(args.work.resolve(),args.dest.resolve())
