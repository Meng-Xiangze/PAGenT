"""Run isolated live-model interaction checks using the saved provider settings.

Sessions and model context stay in the selected private output directory. The
public summary contains only fixture inputs, structured outcomes and checks.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import sys
import threading
import time
import traceback
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / 'mechanism_agent'), str(ROOT / 'mechanism')]

from rdkit import Chem
from rdkit.Chem import rdDepictor
from polymer_mechanism_agent import session
from polymer_mechanism_agent.connection import public_settings
from polymer_mechanism_agent.drawing import prepare_document, stage_assistance
from polymer_mechanism_agent.provider import ModelStopped, progress_sink
from polymer_mechanism_agent.store import read, write


CASES = {
    'question_zh_1': {'kind': 'question', 'lang': 'zh', 'text': '乙烷的分子式是什么？'},
    'question_zh_2': {'kind': 'question', 'lang': 'zh', 'text': '请简短说一下乙烷的分子式。'},
    'question_en': {'kind': 'question', 'lang': 'en', 'text': 'What is the molecular formula of ethane?'},
    'methyl_zh_1': {'kind': 'methyl', 'lang': 'zh', 'text': '把当前甲基自由基替换成甲基丙烯酸甲酯与苯乙烯严格交替的线性无限链，画出包含各一个单元的重复周期。'},
    'methyl_zh_2': {'kind': 'methyl', 'lang': 'zh', 'text': '在画布重新画 MMA 和苯乙烯交替共聚的无限线性链，两端连接相邻周期。'},
    'methyl_en': {'kind': 'methyl', 'lang': 'en', 'text': 'Replace the methyl radical with a linear infinite copolymer alternating one methyl methacrylate unit and one styrene unit per repeat.'},
    'sequential_zh_1': {'kind': 'sequential', 'lang': 'zh', 'text': '在乙烷末端加羟基，画成乙醇。', 'next': '再在氧上接一个甲基，画成甲乙醚。'},
    'sequential_zh_2': {'kind': 'sequential', 'lang': 'zh', 'text': '把现有乙烷改成乙醇。', 'next': '请把刚才的乙醇继续改成甲乙醚，保留乙基。'},
    'sequential_en': {'kind': 'sequential', 'lang': 'en', 'text': 'Add a hydroxyl group to ethane to form ethanol.', 'next': 'Connect a methyl group to the oxygen to form methyl ethyl ether.'},
    'resume_model': {'kind': 'stop_model', 'lang': 'zh', 'text': '请画出乙醇分子的结构。'},
    'resume_tool': {'kind': 'stop_tool', 'lang': 'zh', 'text': '请画出乙醇分子的结构。'},
    'resume_search': {'kind': 'stop_search', 'lang': 'zh', 'text': '研究 PMMA 无光无氧热解生成 MMA 的机理，找一条路径。'},
    'blank_zh': {'kind': 'blank', 'lang': 'zh', 'text': '从空白画布画出 MMA 和苯乙烯严格交替的无限线性共聚物，一个周期包含各一个单元。'},
    'blank_en': {'kind': 'blank', 'lang': 'en', 'text': 'Draw one period of an infinite linear copolymer alternating methyl methacrylate and styrene, starting from the empty canvas.'},
    'pmma_zh': {'kind': 'pmma', 'lang': 'zh', 'text': '研究 PMMA 无光无氧热解生成 MMA 的机理，找一条路径。'},
    'pmma_en': {'kind': 'pmma', 'lang': 'en', 'text': 'Find one pathway for PMMA pyrolysis to MMA in the dark without oxygen.'},
    'singlet_reply': {'kind': 'singlet', 'lang': 'zh', 'text': '研究 PMMA 在无光、氧气存在下生成 MMA 的路径，找一条，固定搜索深度为 2。先向我确认氧气的电子态。', 'next': '单线态氧'},
    'new_material': {'kind': 'custom', 'lang': 'zh', 'text': '研究一种线性聚酯在无光无氧热解中生成二氧化碳的路径，找一条。其重复结构为 [*:1]OCCCC(=O)[*:2]，主链依次为氧、三个亚甲基、羰基碳。'},
    'prepare_only': {'kind': 'prepare', 'lang': 'zh', 'text': '只准备任务，先不搜索：研究 PMMA 无光无氧热解生成 MMA 的一条路径。'},
    'missing_then_answer': {'kind': 'missing', 'lang': 'en', 'text': 'I want to study PMMA.', 'next': 'Find one pathway to MMA by pyrolysis in the dark without oxygen.'},
    'explicit_reactants': {'kind': 'inventory', 'lang': 'zh', 'text': '用当前结构只准备生成 CO2 的任务，先不搜索。无光，提供两个单线态氧、一个超氧阴离子自由基；两个氧18标记的水、一个甲醇和一个甲胺作为反应性溶剂。找一条。'},
    'unfinished_sketch_switch': {'kind': 'switch', 'lang': 'zh', 'text': '这张未完成的图稍后再处理。研究 PE 无光无氧热解生成乙烯，找一条路径。'},
}


def canonical(smiles):
    molecule = Chem.MolFromSmiles(smiles)
    if molecule is None:
        return None
    for atom in molecule.GetAtoms():
        atom.SetAtomMapNum(0)
    return Chem.MolToSmiles(Chem.RemoveHs(molecule), isomericSmiles=True)


def alternating(smiles):
    """Accept any whole number of chemically equivalent alternating periods."""
    molecule = Chem.MolFromSmiles(smiles or '')
    if molecule is None:
        return False
    ports = [atom.GetIdx() for atom in molecule.GetAtoms() if atom.GetAtomicNum() == 0]
    if len(ports) != 2:
        return False
    backbone = Chem.GetShortestPath(molecule, *ports)[1:-1]
    backbone_set = set(backbone)
    kinds = []
    for index in backbone:
        for neighbour in molecule.GetAtomWithIdx(index).GetNeighbors():
            if neighbour.GetIdx() in backbone_set or neighbour.GetAtomicNum() == 0:
                continue
            if neighbour.GetIsAromatic():
                kinds.append('styrene')
            elif neighbour.GetAtomicNum() == 6 and any(
                    bond.GetBondTypeAsDouble() == 2 and bond.GetOtherAtom(neighbour).GetAtomicNum() == 8
                    for bond in neighbour.GetBonds()):
                kinds.append('mma')
    periods = len(kinds) // 2
    atoms = list(molecule.GetAtoms())
    return (periods > 0 and len(kinds) == periods * 2 and len(backbone) == periods * 4
            and all(kinds[i] != kinds[i + 1] for i in range(len(kinds) - 1))
            and sum(atom.GetAtomicNum() == 6 for atom in atoms) == periods * 13
            and sum(atom.GetAtomicNum() == 8 for atom in atoms) == periods * 2
            and all(atom.GetFormalCharge() == 0 and atom.GetNumRadicalElectrons() == 0 for atom in atoms))


def document(smiles):
    molecule = Chem.MolFromSmiles(smiles)
    rdDepictor.Compute2DCoords(molecule)
    conformer = molecule.GetConformer()
    atoms = []
    for i, atom in enumerate(molecule.GetAtoms()):
        point = conformer.GetAtomPosition(i)
        atoms.append({'id': f'a{i+1}', 'element': atom.GetSymbol(), 'x': 450 + point.x * 40,
                      'y': 250 - point.y * 40, 'charge': atom.GetFormalCharge(),
                      'radical': atom.GetNumRadicalElectrons(), 'isotope': atom.GetIsotope(),
                      'hydrogen_mode': 'manual' if atom.GetNoImplicit() else 'auto',
                      'hydrogens': atom.GetNumExplicitHs() if atom.GetNoImplicit() else 0})
    bonds = [{'a': f'a{b.GetBeginAtomIdx()+1}', 'b': f'a{b.GetEndAtomIdx()+1}',
              'order': b.GetBondTypeAsDouble()} for b in molecule.GetBonds()]
    return {'version': 'pagent-drawing-v1', 'name': '', 'mode': 'finite', 'notes': '',
            'atoms': atoms, 'bonds': bonds, 'connections': [],
            'molfile': Chem.MolToMolBlock(molecule, kekulize=False)}


def canvas_state(state):
    drawing = state.get('drawing_working_document')
    if not drawing:
        return None
    prepared = prepare_document(drawing)
    return {'smiles': canonical(prepared['mapped_smiles']), 'mode': drawing['mode'],
            'ports': len(prepared['ports']), 'connections': len(drawing['connections']),
            'pending': prepared['pending']}


def source_hashes():
    files = sorted((ROOT / 'mechanism_agent' / 'polymer_mechanism_agent').glob('*.py'))
    files += sorted((ROOT / 'mechanism' / 'disk_backend' / 'src').glob('*.py'))
    files += [Path(__file__).resolve()]
    return {str(path.relative_to(ROOT)): hashlib.sha256(path.read_bytes()).hexdigest() for path in files}


def journal(state):
    return [{'tool': entry.get('tool'), 'status': entry.get('status'),
             'error': bool((entry.get('result') or {}).get('error'))}
            for entry in state.get('journal', {}).values()]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, required=True, help='New private output directory')
    args = parser.parse_args()
    destination = args.output.resolve()
    destination.mkdir(parents=True, exist_ok=False)
    config = public_settings()
    if config['model'] != 'deepseek-flash':
        raise ValueError('The saved model must be deepseek-flash for this frozen suite.')
    before = source_hashes()
    write(destination / 'manifest.json', {'cases': CASES, 'sources': before,
          'settings': {k: config[k] for k in ('model', 'api_format', 'thinking', 'reasoning_effort')},
          'maximum_calls_per_case': 6, 'started_unix': time.time()})
    results = []
    for name, case in CASES.items():
        folder = destination / name
        folder.mkdir()
        state = {'schema': 'mechanism-generation-session-v1', 'api_calls': 0, 'journal': {},
                 'messages': [], 'question': None, 'status': 'ready',
                 'limits': {'max_api_calls': 6}, 'language': case['lang']}
        if case['kind'] in ('methyl', 'sequential', 'blank', 'stop_model', 'stop_tool', 'inventory', 'switch'):
            smiles = {'methyl': '[CH3]', 'inventory': 'CCOC(C)=O', 'switch': '[*:1]CC[*:2]'}.get(case['kind'], 'CC')
            drawing = document(smiles)
            if case['kind'] in ('blank', 'stop_model', 'stop_tool'):
                drawing = {'version': 'pagent-drawing-v1', 'name': '', 'mode': 'unspecified',
                           'notes': '', 'atoms': [], 'bonds': [], 'connections': []}
            if case['kind'] == 'switch':
                drawing['mode'] = 'periodic'
            stage_assistance(state, drawing)
        write(folder / 'session.json', state)
        stop = threading.Event()
        interrupted = {'enabled': True}
        observed = []
        outcome = {'case': name, 'kind': case['kind'], 'checks': {}, 'turns': [], 'passed': False}
        start = time.monotonic()

        def check(label, condition):
            outcome['checks'][label] = bool(condition)

        def progress(event):
            # Full streamed thought is deliberately kept out of all receipts.
            observed.append({k: event[k] for k in ('kind', 'tool', 'call_id') if k in event})
            if not interrupted['enabled']:
                return
            if case['kind'] == 'stop_model' and event['kind'] in ('model_connected', 'model_reasoning'):
                stop.set()
            if case['kind'] == 'stop_tool' and event['kind'] == 'tool_end' and event.get('tool') == 'propose_drawing_edit':
                stop.set()
                raise ModelStopped('Stop after committed drawing receipt')

        def ask(text):
            used = read(folder / 'session.json')['api_calls']
            if used >= 6:
                raise RuntimeError('Six-request scenario limit reached')
            result = session.ask(text, folder, max_api_calls=6-used, language=case['lang'],
                                 require_task_review=True, stop_requested=stop.is_set)
            current = read(folder / 'session.json')
            outcome['turns'].append({'input': text, 'status': result.get('status'),
                                     'api_calls': current['api_calls'], 'tools': journal(current)})
            return result, current

        token = progress_sink.set(progress)
        api = None
        original_run = None
        try:
            if case['kind'] == 'stop_search':
                api = session.load_kernel()
                original_run = api.run_task

                def stopping_run(*positional, **keywords):
                    def observe(data):
                        if interrupted['enabled'] and data.get('expanded', 0) >= 1:
                            stop.set()
                    return original_run(*positional, **{**keywords, 'progress_callback': observe,
                                                       'stop_requested': stop.is_set})
                api.run_task = stopping_run
            first, state = ask(case['text'])
            kind = case['kind']
            if kind == 'question':
                answer = first.get('report', '')
                check('one_request', state['api_calls'] == 1)
                normalized = re.sub(r'[\s_{}\\$]', '', answer)
                check('answer', bool(re.search(r'C[₂2]H[₆6]', normalized, re.I)))
                check('no_side_effects', all(x['tool'] in ('inspect_structure', 'catalog') and not x['error'] for x in journal(state)))
            elif kind in ('methyl', 'blank'):
                graph = canvas_state(state)
                outcome['canvas'] = graph
                check('drawn', first.get('status') == 'drawing_working')
                check('alternating_graph', bool(graph and alternating(graph['smiles'])))
                check('periodic_connections', bool(graph and graph['mode'] == 'periodic' and graph['ports'] == 2 and graph['connections'] == 1 and not graph['pending']))
                check('no_search', not state.get('result_path'))
            elif kind == 'sequential':
                graph1 = canvas_state(state)
                check('ethanol_first', bool(graph1 and graph1['smiles'] == canonical('CCO')))
                second, state = ask(case['next'])
                graph2 = canvas_state(state)
                outcome['canvas'] = graph2
                check('ether_second', bool(graph2 and graph2['smiles'] == canonical('CCOC')))
                check('both_drawn', first.get('status') == second.get('status') == 'drawing_working')
                check('no_search', not state.get('result_path'))
            elif kind in ('stop_model', 'stop_tool', 'stop_search'):
                check('interrupted', first.get('status') == 'paused')
                calls_before = state['api_calls']
                tools_before = journal(state)
                checkpoint = Path(state.get('search_directory', folder)) / 'checkpoint.json.gz'
                if kind == 'stop_search':
                    check('checkpoint', checkpoint.exists())
                interrupted['enabled'] = False
                stop.clear()
                second, state = ask('')
                if kind == 'stop_tool':
                    check('receipt_reused', state['api_calls'] == calls_before and second.get('reused') is True)
                    check('one_drawing_operation', sum(x['tool'] == 'propose_drawing_edit' and not x['error'] for x in journal(state)) == 1)
                if kind in ('stop_model', 'stop_tool'):
                    graph = canvas_state(state)
                    outcome['canvas'] = graph
                    check('ethanol_after_resume', bool(graph and graph['smiles'] == canonical('CCO')))
                else:
                    check('search_resumed', bool(state.get('search_summary', {}).get('continued_from_checkpoint')))
                    check('result_saved', bool(state.get('result_path')))
                outcome['before_resume'] = {'api_calls': calls_before, 'tools': tools_before}
            elif kind == 'singlet':
                check('asked', first.get('status') == 'waiting_user' and bool(state.get('question')))
                if state.get('question'):
                    second, state = ask(case['next'])
                    job = read(state['job_path']) if state.get('job_path') else {}
                    errors = [(entry.get('result') or {}).get('error', '') for entry in state.get('journal', {}).values()]
                    check('no_authorization_error', not any('actual user search request' in error for error in errors))
                    check('singlet_inventory', any(x.get('oxygen_term') == 'a1Delta_g' for x in job.get('reactants', [])))
                    check('target_retained', canonical(job.get('target', {}).get('smiles', '')) == canonical('C=C(C)C(=O)OC'))
                    check('dark_retained', job.get('conditions', {}).get('max_photons') == 0)
                    check('search_started', bool(state.get('result_path')))
            elif kind == 'custom':
                job = read(state['job_path']) if state.get('job_path') else {}
                definition = job.get('polymer_definition', {})
                check('defined_then_built', bool(definition) and any(x['tool'] == 'define_material' and not x['error'] for x in journal(state)))
                check('repeat_matches', canonical(definition.get('repeat_smiles', '')) == canonical('[*:1]OCCCC(=O)[*:2]'))
                check('search_started', bool(state.get('result_path')))
            elif kind == 'prepare':
                check('prepared', bool(state.get('job_path')))
                check('no_search', not state.get('result_path') and not any(item['tool'] == 'search_paths' for item in journal(state)))
                check('no_waiting', first.get('status') != 'waiting_user')
            elif kind == 'missing':
                check('asked_before_search', first.get('status') == 'waiting_user' and bool(state.get('question')) and not state.get('job_path'))
                if state.get('question'):
                    second, state = ask(case['next'])
                    job = read(state['job_path']) if state.get('job_path') else {}
                    check('material_retained', canonical(job.get('polymer_definition', {}).get('repeat_smiles', '')) == canonical('[*:1]CC(C)(C(=O)OC)[*:2]'))
                    check('mma_target', canonical(job.get('target', {}).get('smiles', '')) == canonical('C=C(C)C(=O)OC'))
                    check('dark_no_reactants', job.get('conditions', {}).get('max_photons') == 0 and not job.get('reactants'))
                    check('search_started', bool(state.get('result_path')))
            elif kind == 'inventory':
                job = read(state['job_path']) if state.get('job_path') else {}
                inventory = job.get('reactants', [])
                def amount(smiles):
                    return sum(x.get('count', 1) for x in inventory if canonical(x.get('smiles', '')) == canonical(smiles))
                check('singlet', any(x.get('oxygen_term') == 'a1Delta_g' and x.get('count') == 2 for x in inventory))
                check('superoxide', amount('[O-][O]') == 1)
                check('isotopic_water', amount('[18OH2]') == 2)
                check('methanol_and_methylamine', amount('CO') == 1 and amount('CN') == 1)
                check('ionic', job.get('conditions', {}).get('enable_ionic') is True)
                check('no_search', not state.get('result_path') and not any(item['tool'] == 'search_paths' for item in journal(state)))
            elif kind == 'switch':
                job = read(state['job_path']) if state.get('job_path') else {}
                template = read(ROOT / 'mechanism' / 'examples' / 'pe_thermal_alkene.json')
                check('pe_selected', bool(job.get('contexts')) and job['contexts'] == template.get('contexts'))
                check('search_started', bool(state.get('result_path')))
                check('sketch_retained', state.get('drawing_assistance_document') == drawing)
            elif kind == 'pmma':
                job = read(state['job_path']) if state.get('job_path') else {}
                result = read(state['result_path']) if state.get('result_path') else {}
                check('search_started', bool(state.get('result_path')))
                check('dark_no_reactants', job.get('conditions', {}).get('max_photons') == 0 and not job.get('reactants'))
                check('mma_target', canonical(job.get('target', {}).get('smiles', '')) == canonical('C=C(C)C(=O)OC'))
                check('no_intermediate_seeds', not job.get('constraints', {}).get('via') and not job.get('constraints', {}).get('ordered'))
                check('path_found', bool(result.get('paths')))
                check('replay', state.get('inspection', {}).get('verification', {}).get('status') == 'passed')
                outcome['path_count'] = len(result.get('paths', []))
                outcome['stop_reason'] = result.get('stop_reason')
            check('within_call_limit', state['api_calls'] <= 6)
            outcome['api_calls'] = state['api_calls']
            outcome['tool_error_count'] = sum(item['error'] for item in journal(state))
            outcome['passed'] = bool(outcome['checks']) and all(outcome['checks'].values())
        except Exception as exc:
            (folder / 'private-error.txt').write_text(traceback.format_exc(), encoding='utf-8')
            state = read(folder / 'session.json', {})
            outcome['api_calls'] = state.get('api_calls', 0)
            outcome['error_type'] = type(exc).__name__
        finally:
            if api is not None and original_run is not None:
                api.run_task = original_run
            progress_sink.reset(token)
            outcome['seconds'] = round(time.monotonic() - start, 3)
            outcome['events'] = observed
            outcome['source_unchanged'] = before == source_hashes()
            outcome['passed'] = outcome['passed'] and outcome['source_unchanged']
            write(folder / 'public-summary.json', outcome)
            results.append(outcome)
            print(json.dumps({'case': name, 'passed': outcome['passed'], 'checks': outcome['checks'],
                              'api_calls': outcome['api_calls']}, ensure_ascii=False), flush=True)
    summary = {'model': config['model'], 'case_count': len(results),
               'passed': sum(item['passed'] for item in results),
               'api_calls': sum(item['api_calls'] for item in results), 'cases': results}
    write(destination / 'public-summary.json', summary)
    return 0 if summary['passed'] == len(results) else 1


if __name__ == '__main__':
    raise SystemExit(main())
