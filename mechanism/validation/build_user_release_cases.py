"""Create the six prespecified paired cases before a user-release run."""
import copy
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DEST = ROOT / 'examples/user_release_20261118'


def read(path):
    return json.loads((ROOT / path).read_text(encoding='utf-8'))


def write(path, value):
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')


def provider_hash(content):
    data = json.dumps(content, ensure_ascii=True, sort_keys=True, separators=(',', ':'), allow_nan=False)
    return hashlib.sha256(data.encode('ascii')).hexdigest()


def graph_node(atom_id, element):
    return {'id': atom_id, 'attrs': {'element': element, 'formal_charge': 0, 'radical_electrons': 0}}


def bond(a, b):
    return {'a': a, 'b': b, 'attrs': {'order': 1}}


def create():
    DEST.mkdir(parents=True, exist_ok=False)
    cases = []
    alkene = read('examples/ros_academic/pb_singlet_ene.job.json')
    alkene['polymer']['repeat_smiles'] = '[*:1]CC=CC(C)C[*:2]'
    for name, term in [('new_ene_singlet', 'a1Delta_g'), ('new_ene_triplet', 'X3Sigma_g-')]:
        job = copy.deepcopy(alkene)
        job['id'] = name
        job['reactants'][0]['oxygen_term'] = term
        cases.append((name, job, 'oxygen_state', 'singlet_ene' if term == 'a1Delta_g' else 'no_singlet_rule',
                      'https://doi.org/10.1021/ja027225p'))
    ester = read('examples/current_typical_sweep/pla_acid_lactic_acid.job.json')
    ester['polymer']['repeat_smiles'] = '[*:1]OC(CC)C(=O)[*:2]'
    for name, water in [('new_ester_water_16', 'O'), ('new_ester_water_18', '[18OH2]')]:
        job = copy.deepcopy(ester)
        job['id'] = name
        job['reactants'][1]['smiles'] = water
        cases.append((name, job, 'water_isotope', 'net_hydrolysis_and_water_source',
                      'https://www.nature.com/articles/144248a0'))
    original = read('examples/current_typical_sweep/holdout_shared_crosslink_cycle.job.json')
    for name, shared in [('new_exterior_shared', True), ('new_exterior_split', False)]:
        job = copy.deepcopy(original)
        job['id'] = name
        context = job['contexts'][0]
        content = context['provider']['content']
        content['identifier'] = 'user-release-' + name
        if shared:
            block = content['blocks'][0]
            graph = block['graph']
            graph['nodes'].extend([graph_node(19, 'C'), graph_node(20, 'H'), graph_node(21, 'H')])
            graph['bonds'] = [b for b in graph['bonds'] if set((b['a'], b['b'])) != {5, 6}]
            graph['bonds'].extend([bond(5, 19), bond(19, 6), bond(19, 20), bond(19, 21)])
        else:
            content['blocks'] = [
                {'external_id': 'left_exterior', 'graph': {'nodes': [graph_node(5, 'C'), graph_node(15, 'H'), graph_node(16, 'H'), graph_node(22, 'H')],
                  'bonds': [bond(5, 15), bond(5, 16), bond(5, 22)], 'attrs': {}},
                 'connections': [{'port_id': 'cycle_right', 'local_id': 5}]},
                {'external_id': 'right_exterior', 'graph': {'nodes': [graph_node(6, 'C'), graph_node(17, 'H'), graph_node(18, 'H'), graph_node(19, 'C'), graph_node(20, 'H'), graph_node(21, 'H'), graph_node(23, 'H')],
                  'bonds': [bond(6, 17), bond(6, 18), bond(6, 19), bond(19, 20), bond(19, 21), bond(19, 23)], 'attrs': {}},
                 'connections': [{'port_id': 'cycle_left', 'local_id': 6}]},
            ]
            for port in context['snapshot']['open_ports']:
                port['external_id'] = 'left_exterior' if port['id'] == 'cycle_right' else 'right_exterior'
        sha = provider_hash(content)
        context['provider']['sha256'] = sha
        context['snapshot']['provider_sha256'] = sha
        context['snapshot']['provider_id'] = content['identifier']
        cases.append((name, job, 'exterior_connection', 'replay_and_preserve_external_identity',
                      'https://doi.org/10.1021/ma000682a'))
    entries = []
    for name, job, pair, expected, reference in cases:
        path = DEST / (name + '.job.json')
        write(path, job)
        entries.append({'id': name, 'path': str(path.relative_to(ROOT)).replace('\\', '/'),
                        'sha256': hashlib.sha256(path.read_bytes()).hexdigest(), 'pair': pair,
                        'expected': expected, 'reference': reference})
    write(DEST / 'frozen_cases.json', {'cases': entries,
        'note': 'Freeze before generation. No reference intermediate is supplied to the search. '
                'The network pair tests graph representation; its reference describes PE C-C scission, not the specific topology.'})


if __name__ == '__main__':
    create()
