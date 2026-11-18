"""Export saved search results; the search and frozen judgments are untouched."""
from collections import Counter
import csv
import gzip
import hashlib
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
if len(sys.argv) > 1:
    HERE = Path(sys.argv[1]).resolve()
sys.path[:0] = [str(ROOT), str(ROOT / 'validation'), str(ROOT.parent / 'workbench')]
from run_typical_acceptance import setup
setup()
from disk_backend.src.mechanism_search import _grow_provenance, _mol
from disk_backend.src.mechanism_io import _network, verify_result
from mechanism_api import export_result
from polymer_pathway_ui.presentation import view
from polymer_pathway_ui.exporter import path_svg
from rdkit import Chem, RDLogger
RDLogger.DisableLog('rdApp.warning')


def write(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2), encoding='utf-8')


def compact(result):
    network = _network(result)
    ids = set()
    for path in result['paths']:
        cursor = path['node_id']
        while cursor is not None:
            ids.add(cursor)
            cursor = result['network']['mixtures'][cursor]['parent']
    if not ids: ids = {result['initial_mixture_id']}
    nodes = {k: v for k, v in result['network']['mixtures'].items() if k in ids}
    tokens = {t for node in nodes.values() for t in node['tokens']}
    events = {v['event']: result['network']['events'][v['event']] for v in nodes.values() if v.get('event')}
    groups = result['network']['chemical_state_groups']
    result['network'] = {'species': {t: network.descriptor(t) for t in tokens}, 'events': events,
        'mixtures': nodes, 'transitions': [{'source': v['parent'], 'event': v['event'], 'target': k}
                                         for k, v in nodes.items() if v.get('parent')],
        'chemical_state_groups': {k: [i for i in v if i in ids] for k, v in groups.items() if any(i in ids for i in v)}}
    result['electronic_states'] = {t: network.descriptor(t) for t in tokens}
    provenance = {str(m): {'source_id': e['source_id'], 'role': e['role']} for e in result['input_ledger'] for m in e['atom_maps']}
    for node in nodes.values(): provenance = _grow_provenance(network, node['tokens'], provenance)
    result['atom_provenance'] = provenance
    result['projection'] = {'scope': 'saved candidate paths with complete coexisting inventories', 'full_search_counts_retained': True}
    result['pending'] = {'projection_only': True}
    result['deferred'] = []
    result['generation_trace'] = []
    result.pop('checkpoint_reference', None)
    result.pop('checkpoint', None)
    return result, network


def mapped(network, tokens):
    return ' + '.join(Chem.MolToSmiles(Chem.RemoveHs(_mol(network, token), sanitize=False), isomericSmiles=True)
                      for token in tokens)


def isotope_observations(result, network):
    water = [e for e in result['input_ledger'] if e.get('source_id') == 'feed_1']
    origin = {}
    for record in water:
        for atom in _mol(network, record['token']).GetAtoms():
            if atom.GetSymbol() == 'O': origin[atom.GetAtomMapNum()] = atom.GetIsotope()
    paths = []
    for path in result['paths']:
        atoms = []
        provenance = path.get('atom_provenance', result.get('atom_provenance', {}))
        for token in path['final_tokens']:
            for atom in _mol(network, token).GetAtoms():
                atom_map = atom.GetAtomMapNum()
                if atom_map in origin:
                    atoms.append({'map': atom_map, 'initial_isotope': origin[atom_map], 'final_isotope': atom.GetIsotope(),
                                  'bound_to': [{'map': n.GetAtomMapNum(), 'element': n.GetSymbol(),
                                                'source': provenance.get(str(n.GetAtomMapNum()), {}).get('source_id')}
                                               for n in atom.GetNeighbors() if n.GetAtomicNum() != 1]})
        linked = [a for a in atoms if any(n['element'] == 'C' and n['source'] == 'substrate' for n in a['bound_to'])]
        changes = []
        for index, event in enumerate(path['steps']):
            maps = event.get('source_atom_maps', [])
            for edit in event.get('physical_edits', []):
                changed = [maps[i] for i in edit['atoms']]
                if any(m in origin for m in changed):
                    changes.append({'step': index + 1, 'rule_id': event.get('rule_id'), 'maps': changed,
                                    'before': edit.get('before'), 'after': edit.get('after')})
        paths.append({'water_oxygen': atoms, 'water_oxygen_bonded_to_substrate_carbon': linked,
                      'physical_edits_involving_original_water_oxygen': changes,
                      'isotope_preserved': all(a['initial_isotope'] == a['final_isotope'] for a in atoms)})
    return {'input_water_oxygen_maps': origin, 'paths': paths}


def topology_observations(result, name):
    expected = ({'ring_exterior': {'cycle_left', 'cycle_right'}} if name == 'new_exterior_shared'
                else {'left_exterior': {'cycle_right'}, 'right_exterior': {'cycle_left'}})
    def observe(events):
        attachments = {key: set() for key in expected}
        valid_bonds = True
        repeated = False
        for event in events:
            if event.get('event_kind') != 'context_expansion': continue
            for token in event.get('product_tokens', []):
                descriptor = result['network']['species'].get(token, {})
                snap = descriptor.get('snapshot', {})
                instances = [x['external_id'] for x in snap.get('instances', [])]
                repeated |= any(instances.count(key) > 1 for key in expected)
                bonds = {frozenset((b['a'], b['b'])) for b in snap.get('bonds', [])}
                before = len((event.get('context_before') or {}).get('expansion_ledger', []))
                for index, line in enumerate(snap.get('expansion_ledger', [])):
                    key = line.get('external_id')
                    if key not in expected: continue
                    for attach in line.get('attachments', []):
                        attachments[key].add(attach['port_id'])
                        # Older attachments can have been cleaved by an intervening
                        # reaction. Check each new attachment at its creation event.
                        if index >= before:
                            valid_bonds &= frozenset((attach['anchor_map'], attach['external_atom_map'])) in bonds
        complete = all(attachments[k] >= v for k, v in expected.items())
        return {'attachments': {k: sorted(v) for k, v in attachments.items()},
                'all_attachments_materialized': complete, 'attachment_bonds_present': valid_bonds,
                'duplicate_external_instance': repeated}
    all_events = result['network']['events']
    if isinstance(all_events, dict): all_events = all_events.values()
    return {'expected_attachments': {k: sorted(v) for k, v in expected.items()},
            'selected_paths': [observe(p['steps']) for p in result['paths']],
            'recorded_network': observe(all_events)}


def run():
    pack = HERE / 'additional_publication'
    pack.mkdir(exist_ok=True)
    output = []
    steps = []
    documents = {lang: ['# PAGenT · 用户排序与留出案例' if lang == 'zh' else '# PAGenT · User ranking and paired cases',
                         '', '每个结构保留原子映射；`*` 代表续链。' if lang == 'zh' else 'Structures retain atom maps; `*` marks continuation.', '']
                 for lang in ('zh', 'en')}
    reading = {'zh': ['# 路径文字机理', '', '省略号表示真实续链。', ''],
               'en': ['# Pathway equations', '', 'An ellipsis represents real polymer continuation.', '']}
    for kind in ('ordinary', 'extra'):
        for result_path in sorted((HERE / kind).glob('*.result.json.gz')):
            name = result_path.name.removesuffix('.result.json.gz')
            assessment_file = HERE / kind / (name + '.assessment.json')
            if not assessment_file.exists(): continue
            assessment = json.loads(assessment_file.read_text(encoding='utf-8'))
            with gzip.open(result_path, 'rt', encoding='utf-8') as stream: result = json.load(stream)
            network = _network(result)
            full_verification = verify_result(result) if kind == 'extra' else None
            extra = None
            if name.startswith('new_ester_water_'): extra = isotope_observations(result, network)
            if name.startswith('new_exterior_'): extra = topology_observations(result, name)
            folder = pack / kind
            folder.mkdir(exist_ok=True)
            if extra is not None: write(folder / (name + '.observations.json'), extra)
            for lang in documents:
                documents[lang] += ['## ' + name, '', f"{assessment['elapsed_seconds']} s · {assessment['stop_reason']}", '']
            for rank, path in enumerate(result['paths'], 1):
                for i, event in enumerate(path['steps'], 1):
                    left = mapped(network, event['reactant_tokens'])
                    right = mapped(network, event['product_tokens'])
                    row = {'suite': kind, 'case': name, 'rank': rank, 'step': i, 'family': event['family'],
                           'rule_id': event.get('rule_id'), 'reactants': left, 'products': right,
                           'photons': event.get('photons', 0), 'edits': json.dumps(event.get('physical_edits', []), ensure_ascii=False),
                           'evidence': json.dumps(event.get('evidence', {}), ensure_ascii=False)}
                    steps.append(row)
                    for lang in documents:
                        documents[lang] += [f"### {rank}.{i} {event['family']}", '', f'`{left} → {right}`', '',
                                            ('吸光次数' if lang == 'zh' else 'Photons') + f": {event.get('photons', 0)}", '']
                for lang in documents:
                    documents[lang] += [('完整最终库存' if lang == 'zh' else 'Complete final inventory') + ':',
                                        '', f"`{mapped(network, path['final_tokens'])}`", '']
            result, network = compact(result)
            verification = verify_result(result)
            with gzip.open(folder / (name + '.result.json.gz'), 'wt', encoding='utf-8') as stream:
                json.dump(result, stream, ensure_ascii=False, separators=(',', ':'))
            qm_path = folder / (name + '.qm.json')
            export_result(result, qm_path, kind='qm')
            qm = json.loads(qm_path.read_text(encoding='utf-8'))
            qm['path_order'] = [{'path_id': p['node_id'], 'target_token': p['target_token'],
                                 'event_ids': [key for event in p['steps'] for key, value in result['network']['events'].items() if value == event],
                                 'final_inventory': dict(Counter(p['final_tokens']))} for p in result['paths']]
            qm['initial_inventory'] = dict(Counter(result['initial_tokens']))
            with gzip.open(str(qm_path) + '.gz', 'wt', encoding='utf-8') as stream: json.dump(qm, stream, ensure_ascii=False)
            qm_path.unlink()
            figures = []
            if result['paths']:
                try:
                    rendered = view(result)
                    for lang in reading:
                        reading[lang] += ['## ' + name, '']
                    for p in rendered['paths']:
                        for lang in documents:
                            file = f"{name}.{p['rank']}.{lang}.svg"
                            (folder / file).write_text(path_svg(p, lang), encoding='utf-8')
                            figures.append(file)
                            reading[lang] += [('### 路径 ' if lang == 'zh' else '### Path ') + str(p['rank']), '']
                            for step in p['steps']:
                                reading[lang] += ['#### ' + step['title'][lang], '']
                                if step.get('equation'):
                                    reading[lang] += ['$$', step['equation']['latex'], '$$', '']
                except Exception as exc:
                    figures = [{'error': repr(exc)}]
            output.append({'suite': kind, 'id': name, 'stop_reason': assessment['stop_reason'],
                           'paths': len(result['paths']), 'verification': verification,
                           'full_network_verification': full_verification, 'figures': figures})
            print(kind, name, len(result['paths']), verification.get('status'), flush=True)
    for lang, lines in documents.items():
        (HERE / ('ADDITIONAL_PATHS.' + lang + '.md')).write_text('\n'.join(lines), encoding='utf-8')
    for lang, lines in reading.items():
        (HERE / ('ADDITIONAL_READING.' + lang + '.md')).write_text('\n'.join(lines), encoding='utf-8')
    with (HERE / 'additional_steps.csv').open('w', newline='', encoding='utf-8-sig') as stream:
        writer = csv.DictWriter(stream, fieldnames=['suite', 'case', 'rank', 'step', 'family', 'rule_id', 'reactants', 'products', 'photons', 'edits', 'evidence'])
        writer.writeheader()
        writer.writerows(steps)
    write(HERE / 'additional_exports.json', output)


if __name__ == '__main__': run()
