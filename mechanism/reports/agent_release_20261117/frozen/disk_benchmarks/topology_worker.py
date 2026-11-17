"""Independent finite-graph crosslink benchmark, not a chemical pathway."""
import networkx as nx
from disk_backend.src.chemical_state import validate_context_molecule
from disk_backend.src.polymer_context import PolymerContext, StaticBlockProvider, graph_to_mol

from .frozen_jobs import FROZEN_SHA256, load_manifest
from .worker_common import runtime_fingerprint


def _graph(spec):
    result = nx.Graph()
    for item in spec['nodes']:
        result.add_node(item['id'], element=item['element'], formal_charge=0, radical_electrons=0)
    for a, b, order in spec['bonds']:
        result.add_edge(a, b, order=order)
    return result


def topology_case(case):
    spec = case['substrate']
    blocks = {name: {'graph': _graph(block), 'connections': block['connections']}
              for name, block in spec['external_blocks'].items()}
    provider = StaticBlockProvider(blocks, identifier='benchmark-shared-ring')
    ports = spec['open_ports']
    context = PolymerContext(_graph(spec), {ports[0]['anchor_map']}, open_ports=ports,
                             provider=provider, atom_budget=case['search']['atom_limit'])
    before = context.snapshot()
    expanded = context.materialize({ports[0]['anchor_map']})
    if expanded['status'] != 'ready' or context.snapshot() != before:
        raise ValueError('Materialization failed or modified the source context')
    grown = expanded['context']
    attachments = len(expanded['expansion_ledger'][0]['attachments'])
    if (len(expanded['expansion_ledger']) != case['target']['shared_external_block_instances'] or
            attachments != len(ports) or len(grown.instances) != 1 or grown.open_ports or
            len(grown.graph) != len(spec['nodes']) + len(spec['external_blocks']['ring_exterior']['nodes'])):
        raise ValueError('Shared network fragment was not expanded exactly once')
    broken = grown.apply([{'a': 1, 'b': 2, 'before': 1, 'after': 0}],
                         attrs={1: {'radical_electrons': 1}, 2: {'radical_electrons': 1}})
    if broken['status'] != 'ready':
        raise ValueError('Recorded single-bond graph edit was rejected')
    components = nx.number_connected_components(broken['context'].graph)
    if components != case['target']['one_ring_bond_broken_components']:
        raise ValueError('Ring topology after the single bond edit differs')
    mol = graph_to_mol(broken['context'])
    validate_context_molecule(mol, [], policy='restricted_ions')
    return {'status': 'passed', 'expanded': 1, 'paths': 0,
            'checks': {'external_instances': len(grown.instances), 'attachments': attachments,
                       'components_after_single_break': components,
                       'dummy_atoms_in_material': sum(a.GetAtomicNum() == 0 for a in mol.GetAtoms())},
            'interpretation': 'finite graph topology invariant, not a chemical rate/TS validation'}


def run_disk_job(job, db_path, *, cache_bytes, stop_after=None, stop_after_combinations=None):
    if job != {'case_id': 'holdout_shared_crosslink_cycle', 'manifest_sha256': FROZEN_SHA256}:
        raise ValueError('Unknown topology task or changed frozen manifest')
    case = next(c for c in load_manifest()['cases'] if c['id'] == job['case_id'])
    return {'operation': 'topology', 'topology': topology_case(case),
            'runtime': runtime_fingerprint(db_path)}


def resume_disk_job(db_path, *, expected_job, cache_bytes=None,
                    stop_after=None, stop_after_combinations=None):
    return run_disk_job(expected_job, db_path, cache_bytes=cache_bytes)
