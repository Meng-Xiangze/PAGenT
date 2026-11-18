"""Export actual unlimited-study paths while keeping full networks local."""
from collections import Counter
import argparse
import csv
import gzip
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import re
import shutil
import sys
import tempfile

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / 'validation'), str(ROOT.parent / 'workbench')]
from run_typical_acceptance import setup
setup()
from rdkit import RDLogger
RDLogger.DisableLog('rdApp.warning')
from disk_backend.src.mechanism_io import _network, verify_result
from mechanism_api import export_result
from polymer_pathway_ui.presentation import view
from polymer_pathway_ui.exporter import path_svg

spec = importlib.util.spec_from_file_location('publication_helper', HERE.parent / 'user_release_20261118/export_additional.py')
helper = importlib.util.module_from_spec(spec)
spec.loader.exec_module(helper)


def read(path):
    if path.suffix == '.gz':
        with gzip.open(path, 'rt', encoding='utf-8') as stream:return json.load(stream)
    return json.loads(path.read_text(encoding='utf-8'))


def write(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2), encoding='utf-8')


def file_hash(path):
    digest = hashlib.sha256()
    with path.open('rb') as stream:
        while chunk := stream.read(1024 * 1024):digest.update(chunk)
    return digest.hexdigest()


def same_path(a, b):
    """Reuse a figure only when the complete mapped path and inventories agree."""
    keys = ('target_token', 'steps', 'final_tokens', 'photons')
    return all(a.get(key) == b.get(key) for key in keys)


def path_event_ids(result, path):
    """Follow the recorded mixture lineage, preserving distinct event IDs."""
    ids = []
    cursor = path['node_id']
    while cursor is not None:
        node = result['network']['mixtures'][cursor]
        if node.get('event'):
            ids.append(node['event'])
        cursor = node['parent']
    ids.reverse()
    if len(ids) != len(path['steps']) or any(
            result['network']['events'][event_id] != step
            for event_id, step in zip(ids, path['steps'])):
        raise ValueError('Recorded path events do not match the mixture lineage: ' + path['node_id'])
    return ids


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--run', required=True, type=Path)
    parser.add_argument('--out', type=Path, default=HERE)
    parser.add_argument('--previous', type=Path, default=HERE.parent / 'user_release_20261118/retest')
    args = parser.parse_args()
    run = args.run.resolve(); out = args.out.resolve(); old = args.previous.resolve()
    manifest = read(run / 'study_manifest.json')
    if manifest.get('timing') != 'unlimited':raise ValueError('This exporter expects the unlimited study')
    summary_path=run/'study_summary.json'
    progress_path=run/'additional_progress.json'
    recorded=(read(summary_path).get('cases',{}) if summary_path.exists() else
              read(progress_path) if progress_path.exists() else {})
    record = read(run / 'regression/frozen_manifest.json')
    def suite(entry):
        return 'baseline' if entry['group'] == 'baseline' else 'intermediate_constraints' if entry.get('split') == 'constraint_validation' else 'deep'
    cases = [(suite(e),e['id']) for e in record['cases']]
    cases += [('ordinary',e['id']) for e in manifest['baseline']]
    cases += [('extra',e['id']) for e in manifest['extra']]
    exports = {'regression': [], 'additional': []}
    reading = {'zh':['# 无墙钟限制研究 · 文字机理','','省略号表示真实续链。',''],
               'en':['# Unlimited-wall-time study · pathway equations','','An ellipsis denotes real continuation.','']}
    figures = {'zh':['# 机理图索引',''], 'en':['# Mechanism figure index','']}
    steps = []
    for group, name in cases:
        regression = group in ('baseline','deep','intermediate_constraints')
        source = run / ('regression/' + group if regression else group)
        target = out / ('regression/publication' if regression else 'additional_publication/' + group)
        target.mkdir(parents=True,exist_ok=True)
        source_result = source / (name+'.result.json.gz')
        assessment_path = source / (name+'.assessment.json')
        row = {'id':name, 'suite':group, 'raw_result_sha256':None}
        if not source_result.exists() or not assessment_path.exists():
            run_record=recorded.get(group+'/'+name,{})
            execution=run_record.get('status')
            outcome=('runtime_error' if execution=='error' else 'not_run' if execution=='not_run'
                     else 'missing_output' if execution=='recorded' else 'not_recorded')
            lines=str(run_record.get('reason') or '').splitlines()
            reason=lines[-1] if lines else None
            if reason:
                reason=re.sub(r'[A-Za-z]:\\[^\s]+','<local-path>',reason)
            row.update(status=outcome,path_count=None,reason=reason,exit=run_record.get('exit'))
            exports['regression' if regression else 'additional'].append(row)
            continue
        assessment = read(assessment_path)
        if 'source_input' in assessment:
            assessment['source_input'] = 'case_inputs/'+group+'/'+name+'.job.json'
        result = read(source_result)
        if result['job']['search'].get('time_budget_seconds','missing') is not None:
            raise ValueError('Result retained a wall-clock limit: '+group+'/'+name)
        full_events = result['network']['events']
        full_events = list(full_events.values()) if isinstance(full_events,dict) else full_events
        event_families = dict(Counter(event.get('family','unknown') for event in full_events))
        del full_events
        raw_sha = file_hash(source_result)
        old_dir = old / ('regression/publication' if regression else 'additional_publication/'+group)
        old_path = old_dir / (name+'.result.json.gz')
        old_result = read(old_path) if old_path.exists() else None
        # Read the full recorded network before compacting it: a selected path
        # and a branch elsewhere in the network are distinct observations.
        observations = None
        if group == 'extra' and name.startswith('new_ester_water_'):
            observations = helper.isotope_observations(result, _network(result))
        elif group == 'extra' and name.startswith('new_exterior_'):
            observations = helper.topology_observations(result, name)
        if observations is not None:
            write(target/(name+'.observations.json'), observations)
        result, network = helper.compact(result)
        verification = verify_result(result)
        projection = target / (name+'.result.json.gz')
        with gzip.open(projection,'wt',encoding='utf-8') as stream:json.dump(result,stream,ensure_ascii=False,separators=(',',':'))
        with tempfile.TemporaryDirectory(prefix='pagent-qm-export-') as temp:
            qm_path = Path(temp)/'qm.json'
            export_result(result,qm_path,kind='qm')
            qm = read(qm_path)
        qm['path_order'] = [{'path_id': p['node_id'], 'target_token': p['target_token'],
            'event_ids': path_event_ids(result, p),
            'final_inventory': dict(Counter(p['final_tokens']))} for p in result['paths']]
        qm['initial_inventory'] = dict(Counter(result['initial_tokens']))
        with gzip.open(target/(name+'.qm.json.gz'),'wt',encoding='utf-8') as stream:json.dump(qm,stream,ensure_ascii=False)
        rendered = view(result) if result['paths'] else {'paths':[]}
        for lang in reading:
            reading[lang] += ['## '+group+' / '+name,'']
            figures[lang] += ['## '+group+' / '+name,'']
        graphics = []
        for rank, path in enumerate(result['paths'],1):
            pathview = rendered['paths'][rank-1]
            same = bool(old_result and rank<=len(old_result['paths']) and
                        result['initial_tokens']==old_result['initial_tokens'] and same_path(path,old_result['paths'][rank-1]))
            for lang in reading:
                old_name = name+'.'+lang+'.svg' if regression else name+'.'+str(rank)+'.'+lang+'.svg'
                old_figure = old_dir / old_name
                if same and old_figure.is_file():
                    if out == HERE:
                        reference = os.path.relpath(old_figure,out).replace('\\','/')
                        mode='reused'
                    else:
                        # An arbitrary output directory (including another drive)
                        # receives its own portable copy of any identical SVG.
                        copied = target/(name+'.'+str(rank)+'.'+lang+'.svg')
                        shutil.copy2(old_figure,copied)
                        reference = os.path.relpath(copied,out).replace('\\','/')
                        mode='copied'
                else:
                    new_figure = target/(name+'.'+str(rank)+'.'+lang+'.svg')
                    new_figure.write_text(path_svg(pathview,lang),encoding='utf-8')
                    reference = os.path.relpath(new_figure,out).replace('\\','/')
                    mode='new'
                graphics.append({'rank':rank,'language':lang,'file':reference,'mode':mode})
                figures[lang].append('- '+('路径 ' if lang=='zh' else 'Path ')+str(rank)+': [SVG]('+reference+')')
                reading[lang] += [('### 路径 ' if lang=='zh' else '### Path ')+str(rank),'']
                for step in pathview['steps']:
                    reading[lang] += ['#### '+step['title'][lang],'']
                    if step.get('equation'):reading[lang] += ['$$',step['equation']['latex'],'$$','']
            for index,event in enumerate(path['steps'],1):
                steps.append({'suite':group,'case':name,'path':rank,'step':index,'rule_id':event.get('rule_id'),
                    'family':event.get('family'),'reactants':helper.mapped(network,event['reactant_tokens']),
                    'products':helper.mapped(network,event['product_tokens']),'photons':event.get('photons',0),
                    'physical_edits':json.dumps(event.get('physical_edits',[]),ensure_ascii=False),
                    'evidence':json.dumps(event.get('evidence',{}),ensure_ascii=False)})
        case_status = assessment.get('status')
        if case_status is None and 'passed' in assessment:
            case_status = 'passed' if assessment['passed'] else 'failed'
        row.update(status=case_status or 'recorded',path_count=len(result['paths']),
                   stop_reason=result['stop_reason'],expanded=result['expanded'],verification=verification,
                   raw_result_sha256=raw_sha,event_families=event_families,graphics=graphics)
        write(target/(name+'.assessment.json'),assessment)
        exports['regression' if regression else 'additional'].append(row)
        print(group,name,len(result['paths']),verification.get('status'),flush=True)
    write(out/'regression/exports.json',exports['regression'])
    write(out/'additional_exports.json',exports['additional'])
    for lang in reading:
        (out/('READING.'+lang+'.md')).write_text('\n'.join(reading[lang]),encoding='utf-8')
        (out/('FIGURES.'+lang+'.md')).write_text('\n'.join(figures[lang]),encoding='utf-8')
    with (out/'steps.csv').open('w',encoding='utf-8-sig',newline='') as stream:
        columns=['suite','case','path','step','rule_id','family','reactants','products','photons','physical_edits','evidence']
        writer=csv.DictWriter(stream,fieldnames=columns);writer.writeheader();writer.writerows(steps)
    print('Exported',len(cases),'case records',flush=True)


if __name__=='__main__':main()
