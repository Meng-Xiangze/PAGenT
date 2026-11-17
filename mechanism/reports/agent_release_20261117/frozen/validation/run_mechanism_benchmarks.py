"""Run the immutable independent-reference polymer mechanism benchmarks.

The expected families are checked only after each unconstrained search slice;
they are never supplied to the engine as target intermediates or reaction seeds.
Each case uses the frozen depth/width/budget, with checkpointed increments.
Failed, unsupported and interrupted cases remain visible in the report.
"""
import argparse
from collections import Counter
from copy import deepcopy
import gzip
import hashlib
import io
import json
from pathlib import Path
import tempfile
import traceback

import networkx as nx
from rdkit import Chem, rdBase

from chemical_state import parse_molecule, validate_context_molecule
from polymer_context import PolymerContext, StaticBlockProvider, graph_to_mol
from mechanism_search import normalize_job, resume_job, run_job, source_manifest
from mechanism_io import verify_result, _network
from mechanism_dependency import _matched_details, analyze_target_dependencies, query_pending_reasons
from mechanism_query_history import _Tracer
from mechanism_storage import pack_checkpoint, unpack_checkpoint
from mechanism_conditions import summarize_participation, assess_condition_participation


HERE = Path(__file__).resolve().parent
MANIFEST = HERE/'mechanism_benchmarks.json'
FROZEN_SHA256 = 'c9c9289ca1fc90aded0600674d4f68d7cfa0d40f7f3e4b47759e737c1cc59a0f'
FIRST_TARGET_LIGHT_POLICY = 'same_mapped_target_first_physical_birth_v1'


def _canonical_bytes(value):
    return json.dumps(value, sort_keys=True, ensure_ascii=False, separators=(',', ':')).encode('utf-8')


def benchmark_source_manifest():
    """Version both the search engine and the independent acceptance code."""
    value = source_manifest()
    for path in (Path(__file__).resolve(), HERE/'mechanism_io.py', HERE/'mechanism_storage.py'):
        value[path.name] = hashlib.sha256(path.read_bytes()).hexdigest()
    return dict(sorted(value.items()))


def load_manifest():
    raw = MANIFEST.read_bytes()
    if hashlib.sha256(raw).hexdigest() != FROZEN_SHA256:
        raise ValueError('Frozen benchmark manifest differs; create a new version instead of rewriting it')
    data = json.loads(raw.decode('utf-8'))
    if data['version'] != 'polymer_mechanism_benchmark_freeze_v1':
        raise ValueError('Unknown benchmark version')
    ids = [c['id'] for c in data['cases']]
    if len(set(ids)) != len(ids):
        raise ValueError('Duplicate benchmark ID')
    for case in data['cases']:
        if (case['acceptance'].get('intermediates_seeded') or
                not case['acceptance'].get('families_are_evaluation_only')):
            raise ValueError('Reference expectations cannot be seeds or search constraints')
    return data


def case_to_job(case):
    model = case['substrate']
    if model['kind'] != 'periodic_repeat':
        raise ValueError('Only periodic chemical cases are converted to a path job')
    repeat = model['repeat_smiles']
    polymer = {'id': 'substrate', 'minimum_repeats': model['minimum_materialized_repeats'],
               'atom_budget': case['search']['atom_limit']}
    if isinstance(repeat, list):
        names = ['R'+str(i) for i in range(len(repeat))]
        polymer.update(templates=dict(zip(names, repeat)), sequence=names)
    else:
        polymer['repeat_smiles'] = repeat
    feed = deepcopy(case['feed'])
    condition = case['conditions']
    for i in range(condition.get('oxygen_molecules', 0)):
        feed.append({'id': 'oxygen_'+str(i), 'smiles': 'O=O', 'count': 1,
                     'role': 'oxygen', 'oxygen_term': condition['oxygen_feed_term']})
    # Reference families and real-feed participation are checked only after
    # generation.  Continue expanding even after a target first appears so a
    # graph-only hit cannot hide later condition-qualified candidates.
    return {'schema_version': 'mechanism-job-v1', 'mode': 'network', 'polymer': polymer,
            'reactants': feed, 'target': deepcopy(case['target']),
            'constraints': {'via': [], 'ordered': [], 'scope': 'target_dependency'},
            'conditions': {'allow_thermal': condition['allow_thermal'],
                           'max_photons': condition['max_photons'],
                           'enable_ionic': True, 'policy': 'restricted_ions'},
            'search': deepcopy(case['search'])}


def _graph(spec):
    result = nx.Graph()
    for item in spec['nodes']:
        result.add_node(item['id'], element=item['element'], formal_charge=0,
                        radical_electrons=0)
    for a, b, order in spec['bonds']:
        result.add_edge(a, b, order=order)
    return result


def topology_case(case):
    spec = case['substrate']
    blocks = {name: {'graph': _graph(block), 'connections': block['connections']}
              for name, block in spec['external_blocks'].items()}
    provider = StaticBlockProvider(blocks, identifier='benchmark-shared-ring')
    original = _graph(spec)
    ports = spec['open_ports']
    context = PolymerContext(original, {ports[0]['anchor_map']}, open_ports=ports,
                             provider=provider, atom_budget=case['search']['atom_limit'])
    before = context.snapshot()
    expanded = context.materialize({ports[0]['anchor_map']})
    if expanded['status'] != 'ready':
        raise AssertionError(expanded)
    assert context.snapshot() == before
    grown = expanded['context']
    assert len(expanded['expansion_ledger']) == case['target']['shared_external_block_instances']
    assert len(expanded['expansion_ledger'][0]['attachments']) == len(ports)
    assert len(grown.graph) == len(spec['nodes']) + len(spec['external_blocks']['ring_exterior']['nodes'])
    assert len(grown.instances) == 1 and not grown.open_ports
    broken = grown.apply([{'a':1, 'b':2, 'before':1, 'after':0}],
        attrs={1:{'radical_electrons':1}, 2:{'radical_electrons':1}})
    assert broken['status'] == 'ready'
    actual = nx.number_connected_components(broken['context'].graph)
    assert actual == case['target']['one_ring_bond_broken_components']
    mol = graph_to_mol(broken['context'])
    validate_context_molecule(mol, [], policy='restricted_ions')
    return {'status':'passed', 'expanded':1, 'paths':0,
            'checks':{'external_instances':len(grown.instances),
                      'attachments':len(expanded['expansion_ledger'][0]['attachments']),
                      'components_after_single_break':actual,
                      'dummy_atoms_in_material':sum(a.GetAtomicNum()==0 for a in mol.GetAtoms())},
            'interpretation':'finite graph topology invariant, not a chemical rate/TS validation'}


def _triplet_o2_h_abstraction(edge, species):
    """Check the physical graph behind the state-specific HAT subfamily.

    The same mapped H/D nucleus must lose one bond and form one bond to an
    atom of an explicitly supplied triplet O2.  This is an acceptance-family
    relationship only; it never invents an O2 reagent or a reaction template.
    """
    elements, oxygen_maps = {}, set()
    for token in edge.get('reactant_tokens', ()):
        descriptor = species.get(token, {})
        if token.startswith('C|'):
            snapshot = descriptor.get('snapshot', descriptor.get('context', {}))
            for item in snapshot.get('nodes', ()):
                elements[item['map']] = item['attrs'].get('element')
            continue
        if token.startswith('O|'):
            if (descriptor.get('kind') != 'oxygen_electronic_state' or
                    descriptor.get('term') != 'X3Sigma_g-'):
                return False
            graph = descriptor.get('graph')
        elif token.startswith('G|'):
            graph = token[2:]
        else:
            return False
        if not graph:
            return False
        try:
            mol = parse_molecule(graph)
        except (ValueError, RuntimeError):
            return False
        for atom in mol.GetAtoms():
            if atom.GetAtomMapNum():
                elements[atom.GetAtomMapNum()] = atom.GetSymbol()
        if token.startswith('O|'):
            if (mol.GetNumAtoms() != 2 or mol.GetNumBonds() != 1 or
                    any(a.GetSymbol() != 'O' or not a.GetAtomMapNum() for a in mol.GetAtoms())):
                return False
            oxygen_maps.update(a.GetAtomMapNum() for a in mol.GetAtoms())
    if not oxygen_maps:
        return False
    maps = edge.get('source_atom_maps', ())
    broken, formed = [], []
    for edit in edge.get('physical_edits', ()):
        try:
            a, b = (maps[i] for i in edit['atoms'])
            symbols = (elements[a], elements[b])
        except (KeyError, IndexError, TypeError, ValueError):
            return False
        if symbols.count('H') == 0:
            continue
        if symbols.count('H') != 1:
            return False
        h, other = (a, b) if symbols[0] == 'H' else (b, a)
        pair = (h, other)
        if edit['before'] == 1 and edit['after'] == 0:
            broken.append(pair)
        elif edit['before'] == 0 and edit['after'] == 1:
            formed.append(pair)
        else:
            return False
    return (len(broken) == len(formed) == 1 and broken[0][0] == formed[0][0]
            and broken[0][1] not in oxygen_maps and formed[0][1] in oxygen_maps)


def _matches_family(edge, required, species):
    family = edge['family']
    if family == required:
        return True
    # Legacy CHOCl oxygen capture calls the same physical O2 addition a pi
    # radical addition. Require an actual explicitly triplet O2 reactant;
    # the alias is evaluation-only and never changes generator rules.
    if required == 'triplet O2 radical capture' and family == 'radical addition to pi bond':
        return any(species.get(t, {}).get('kind') == 'oxygen_electronic_state'
                   and species[t].get('term') == 'X3Sigma_g-'
                   for t in edge.get('reactant_tokens', ()))
    if required == 'H atom abstraction' and family == 'triplet O2 H abstraction':
        return _triplet_o2_h_abstraction(edge, species)
    return False


def first_target_light_assessment(path, result, *, minimum_photons=1, network=None,
                                  match_cache=None):
    """Check light in the recorded dependency of the same target's first birth.

    This is an evaluation-only graph/state test, not a reaction seed or proof
    of an excited-state PES.  Product electronic assignments can occur
    later than the physical event which made a fragment; _Tracer follows its
    actual mapped ancestry across those representation changes.  Each final
    target's atom maps are assessed separately.  A target that existed in the
    initial material, or first formed before absorption, cannot establish a
    light-dependent *first formation* by absorbing later as a product.
    """
    outcome = {'policy': FIRST_TARGET_LIGHT_POLICY, 'status': 'pending',
        'minimum_photons_before_first_birth': minimum_photons,
        'first_availability_step_index': None, 'first_physical_birth_step_index': None,
        'qualifying_photon_indices_by_match': [],
        'scope': 'exact final atom-map set, first ordinary target match and its prefix dependency; not PES causality'}
    if not isinstance(minimum_photons, int) or isinstance(minimum_photons, bool) or minimum_photons < 1:
        raise ValueError('minimum_photons must be a positive integer')
    spec = result.get('job', {}).get('target')
    maps = path.get('target_dependency', {}).get('target_atom_maps')
    steps = path.get('steps')
    if not isinstance(spec, dict) or not isinstance(maps, list) or not maps or not isinstance(steps, list):
        return {**outcome, 'reason': 'Target specification, mapped identity or executable path is missing'}
    pending = query_pending_reasons(spec)
    if pending:
        return {**outcome, 'reason': 'First-target dependency query is not fully modeled',
                'pending_reasons': pending}
    if not isinstance(result.get('initial_tokens'), list):
        return {**outcome, 'reason': 'Initial material is unavailable for first-target chronology'}
    wanted = tuple(sorted(maps))
    try:
        network = _network(result) if network is None else network
        match_cache = {} if match_cache is None else match_cache
        def details_for(token):
            key = (token, json.dumps(spec, sort_keys=True, separators=(',', ':')))
            if key not in match_cache:
                match_cache[key] = _matched_details(network, token, spec)
            return match_cache[key]
        for token in result['initial_tokens']:
            details, truncated = details_for(token)
            if truncated:
                return {**outcome, 'reason': 'Initial target match enumeration was truncated'}
            if any(tuple(sorted(match)) == wanted for match, _ in details):
                return {**outcome, 'status': 'not_satisfied',
                        'reason': 'The same mapped target already exists in the initial material'}
        first = None
        for index, edge in enumerate(steps):
            fresh = Counter(edge['product_tokens']) - Counter(edge['reactant_tokens'])
            for token in fresh.elements():
                details, truncated = details_for(token)
                if truncated:
                    return {**outcome, 'reason': 'Target match enumeration was truncated'}
                if any(tuple(sorted(match)) == wanted for match, _ in details):
                    first = (index, token)
                    break
            if first is not None:
                break
        if first is None:
            return {**outcome, 'reason': 'No ordinary occurrence of the same mapped target was observed'}
        index, token = first
        outcome['first_availability_step_index'] = index
        birth, status, reasons = _Tracer(network, steps).birth(token, spec, maps, index)
        if status != 'formed' or birth is None or reasons:
            return {**outcome, 'reason': 'First target physical birth cannot be established',
                    'pending_reasons': reasons, 'birth_trace_status': status}
        outcome['first_physical_birth_step_index'] = birth
        prefix = analyze_target_dependencies(network, steps[:index+1], token, spec)
        prefix = [item for item in prefix if tuple(sorted(item['target_atom_maps'])) == wanted]
        if not prefix or any(item.get('status') != 'complete' or item.get('pending_reasons')
                             for item in prefix):
            return {**outcome, 'reason': 'First target dependency is unavailable or pending',
                    'pending_reasons': [reason for item in prefix for reason in item.get('pending_reasons', [])]}
        qualifying = [[i for i in item['event_indices'] if i < birth and
                       steps[i].get('event_kind') == 'photon_absorption' and steps[i].get('photons', 0) > 0]
                      for item in prefix]
        outcome['qualifying_photon_indices_by_match'] = qualifying
        if all(sum(steps[i].get('photons', 0) for i in indices) >= minimum_photons
               for indices in qualifying):
            return {**outcome, 'status': 'satisfied',
                    'reason': 'Recorded dependency includes enough absorption before first physical formation'}
        return {**outcome, 'status': 'not_satisfied',
                'reason': 'Insufficient target-dependent absorption before first physical formation'}
    except (ValueError, RuntimeError, KeyError, IndexError, TypeError) as exc:
        return {**outcome, 'reason': 'First target chronology could not be reconstructed',
                'pending_reasons': [type(exc).__name__+': '+str(exc)]}


class _LightEvaluation:
    """Per-result, read-only cache; never persists or modifies the network."""

    def __init__(self, result):
        self.result = result
        self.network = None
        self.network_error = None
        self.network_attempted = False
        self.assessments = {}
        self.match_cache = {}

    def assess(self, path, minimum):
        key = (id(path), minimum)
        if key not in self.assessments:
            if not self.network_attempted:
                self.network_attempted = True
                try:
                    self.network = _network(self.result)
                except (ValueError, RuntimeError, KeyError, IndexError, TypeError) as exc:
                    self.network_error = type(exc).__name__ + ': ' + str(exc)
            if self.network_error is not None:
                self.assessments[key] = {
                    'policy': FIRST_TARGET_LIGHT_POLICY, 'status': 'pending',
                    'minimum_photons_before_first_birth': minimum,
                    'reason': 'First target chronology could not be reconstructed',
                    'pending_reasons': [self.network_error]}
            else:
                self.assessments[key] = first_target_light_assessment(
                    path, self.result, minimum_photons=minimum, network=self.network,
                    match_cache=self.match_cache)
        return self.assessments[key]


def graph_matched_paths(case, result, *, evaluation=None):
    """Candidates satisfying the frozen target, family and light/O2 checks."""
    expected = case['acceptance']
    species = result['network']['species']
    selected = []
    evaluation = evaluation or _LightEvaluation(result)
    for path in result.get('paths', []):
        edges = path.get('steps', [])
        dependency = path.get('target_dependency')
        if not edges or not isinstance(dependency, dict):
            continue
        indices = dependency.get('event_indices')
        side = dependency.get('side_branch_event_indices')
        target_maps = dependency.get('target_atom_maps')
        photons = dependency.get('photons')
        # The shared dependency contract is explicitly complete/pending.
        # Unknown future states cannot silently become benchmark passes.
        if dependency.get('status') != 'complete' or dependency.get('pending_reasons') != []:
            continue
        if (not isinstance(indices, list) or not isinstance(side, list) or
                not isinstance(target_maps, list) or not target_maps or
                isinstance(photons, bool) or not isinstance(photons, int) or photons < 0 or
                any(isinstance(i, bool) or not isinstance(i, int) or i < 0 or i >= len(edges)
                    for i in indices + side) or len(indices) != len(set(indices)) or
                len(side) != len(set(side)) or set(indices) & set(side) or
                set(indices) | set(side) != set(range(len(edges))) or
                any(isinstance(m, bool) or not isinstance(m, int) or m < 1 for m in target_maps) or
                photons != sum(edges[i].get('photons', 0) for i in indices)):
            continue
        if photons < expected.get('minimum_actual_photons', 0):
            continue
        if (case['conditions'].get('oxygen_molecules', 0) and
                path.get('dependency_oxygen_involved') is not True):
            continue
        families = expected.get('expected_event_families_any', [])
        if families and not any(_matches_family(edge, family, species)
                                for edge in (edges[i] for i in indices) for family in families):
            continue
        minimum_photons = expected.get('minimum_actual_photons', 0)
        if minimum_photons:
            assessment = evaluation.assess(path, minimum_photons)
            if assessment['status'] != 'satisfied':
                continue
        selected.append(path)
    return selected


def condition_assessment(path, result):
    """Evaluate actual target-dependent reagent chemistry, not inventory."""
    condition = path.get('condition_participation')
    records = condition.get('target_dependency') if isinstance(condition, dict) else None
    ledger = result.get('input_ledger')
    if not isinstance(records, list) or not isinstance(ledger, list):
        return {'status':'pending', 'reason':'Missing target-dependent condition or input ledger'}
    expected = [item for item in ledger if str(item.get('role') or '').strip().lower() != 'polymer']
    if len(records) != len(expected):
        return {'status':'pending', 'reason':'Feed participation records do not cover the input ledger'}
    for record, item in zip(records, expected):
        if (not isinstance(record, dict) or record.get('input_token') != item.get('token') or
                record.get('input_atom_maps') != sorted(item.get('atom_maps', [])) or
                record.get('source_id') != item.get('source_id') or
                record.get('occurrence') != item.get('occurrence') or
                record.get('role') != item.get('role')):
            return {'status':'pending', 'reason':'Feed participation identity differs from the input ledger'}
    return assess_condition_participation(records)


def accepted_paths(case, result, *, evaluation=None):
    """Graph/family matches that also satisfy real explicit-feed conditions."""
    return [path for path in graph_matched_paths(case, result, evaluation=evaluation)
            if condition_assessment(path, result)['status'] in ('satisfied', 'not_required')]


def first_target_light_report(case, result, *, evaluation=None):
    """Expose evaluation-only light-gate outcomes without removing paths."""
    minimum = case.get('acceptance', {}).get('minimum_actual_photons', 0)
    report = {'policy': FIRST_TARGET_LIGHT_POLICY, 'applies': bool(minimum),
              'minimum_actual_photons': minimum, 'status_counts': {}, 'samples': []}
    if not minimum:
        return report
    evaluation = evaluation or _LightEvaluation(result)
    counts = Counter()
    samples_by_status = Counter()
    for path in result.get('paths', []):
        if path.get('photons', 0) < minimum:
            continue
        item = evaluation.assess(path, minimum)
        counts[item['status']] += 1
        if samples_by_status[item['status']] < 3:
            report['samples'].append({'node_id': path.get('node_id'),
                'target_atom_maps': path.get('target_dependency', {}).get('target_atom_maps'), **item})
            samples_by_status[item['status']] += 1
    report['status_counts'] = dict(counts)
    return report


def feed_participation(path, result):
    """Compatibility wrapper over the shared chemical/photophysical service."""
    if 'job' in result:
        from mechanism_io import _network
        network = _network(result)
    else:
        # Lightweight compatibility for direct small-species report fixtures.
        species = result.get('network', {}).get('species', {})
        class Network:
            def descriptor(self, token):
                return species.get(token, {})
            def graph(self, token):
                return token[2:] if token.startswith('G|') else self.descriptor(token)['graph']
        network = Network()
    return summarize_participation(network, path.get('steps', ()),
                                   result.get('input_ledger', ()), path.get('final_tokens', ()))


def _save(path, value):
    """Stream deterministic JSON to a same-directory atomic replacement."""
    path = Path(path)
    tmp = None
    try:
        with tempfile.NamedTemporaryFile(mode='wb', prefix='.'+path.name+'.', suffix='.tmp',
                                         dir=path.parent, delete=False) as raw:
            tmp = Path(raw.name)
            if path.suffix == '.gz':
                # Blank filename and zero mtime make the gzip bytes independent
                # of temp path and wall clock. Text and compressor buffers
                # stream chunks instead of materializing JSON plus compressed
                # copies of the complete reaction network.
                with gzip.GzipFile(filename='', mode='wb', fileobj=raw, mtime=0) as compressed:
                    with io.TextIOWrapper(compressed, encoding='utf-8', newline='') as stream:
                        json.dump(value, stream, sort_keys=True, ensure_ascii=False,
                                  separators=(',', ':'))
            else:
                with io.TextIOWrapper(raw, encoding='utf-8', newline='') as stream:
                    json.dump(value, stream, sort_keys=True, ensure_ascii=False,
                              separators=(',', ':'))
        tmp.replace(path)
    except Exception:
        if tmp is not None:
            tmp.unlink(missing_ok=True)
        raise


def _file_sha256(path):
    digest = hashlib.sha256()
    with Path(path).open('rb') as stream:
        for chunk in iter(lambda: stream.read(1024*1024), b''):
            digest.update(chunk)
    return digest.hexdigest()


def _report_sidecar(path):
    path = Path(path)
    return path.with_name(path.name+'.report.json')


def _save_result(path, report, result):
    """Save the complete verified network with shared content stored once."""
    # This is only an on-disk representation: exported or reloaded results
    # still contain every complete event, mixture and side branch.
    _save(path, {'benchmark':report, 'result':pack_checkpoint(result)})
    _save(_report_sidecar(path), {'schema_version':'benchmark-result-cache-v1',
                                 'result_sha256':_file_sha256(path), 'benchmark':report})


def _read_report_prefix(path):
    """Parse only the canonical first field of our gzip result document."""
    with gzip.open(path, mode='rt', encoding='utf-8') as stream:
        prefix = '{"benchmark":'
        if stream.read(len(prefix)) != prefix:
            raise ValueError('Cached result does not contain the expected report prefix')
        decoder, buffer = json.JSONDecoder(), ''
        while True:
            chunk = stream.read(64*1024)
            if not chunk:
                raise ValueError('Cached benchmark report is incomplete')
            buffer += chunk
            try:
                report, _ = decoder.raw_decode(buffer)
            except json.JSONDecodeError:
                continue
            if not isinstance(report, dict):
                raise ValueError('Cached benchmark report is not an object')
            return report


def _load_saved_benchmark(path):
    """Load a checksum-bound small report without parsing the large network.

    Compressed bytes are hashed incrementally. Old files lacking a sidecar
    remain compatible through json.load on a decompression stream; Python's
    stdlib decoder may still allocate the full decompressed JSON in that
    legacy fallback, so it is not described as a fully incremental parser.
    """
    sidecar = _report_sidecar(path)
    if sidecar.exists():
        with sidecar.open('rt', encoding='utf-8') as stream:
            cached = json.load(stream)
        if (cached.get('schema_version') != 'benchmark-result-cache-v1' or
                not isinstance(cached.get('benchmark'), dict) or
                cached.get('result_sha256') != _file_sha256(path) or
                cached['benchmark'] != _read_report_prefix(path)):
            raise ValueError('Cached benchmark result or checksum differs')
        return cached['benchmark']
    with gzip.open(path, mode='rt', encoding='utf-8') as stream:
        return json.load(stream)['benchmark']


def load_benchmark_result(path):
    """Read a complete result from the new compact or legacy inline format.

    If a cache sidecar exists, its checksum and embedded report are checked
    before the content-addressed envelope is decoded and verified.  A legacy
    result without a sidecar is still accepted, but has no external checksum.
    The returned ``result`` always uses the original, fully expanded schema.
    """
    path = Path(path)
    cached = _load_saved_benchmark(path) if _report_sidecar(path).exists() else None
    opener = gzip.open if path.suffix == '.gz' else open
    with opener(path, mode='rt', encoding='utf-8') as stream:
        document = json.load(stream)
    if (not isinstance(document, dict) or not isinstance(document.get('benchmark'), dict)
            or not isinstance(document.get('result'), dict)):
        raise ValueError('Invalid benchmark result document')
    if cached is not None and cached != document['benchmark']:
        raise ValueError('Cached benchmark report differs from result document')
    document['result'] = unpack_checkpoint(document['result'])
    recorded_source = document['benchmark'].get('generation_source_sha256')
    if recorded_source is not None and recorded_source != document['result'].get('source_sha256'):
        raise ValueError('Benchmark report and result generation sources differ')
    return document


def _path_summary(path, result):
    value = path.get('condition_participation')
    condition = value if isinstance(value, dict) else {}
    dependency = path['target_dependency']
    return {'photons':path['photons'], 'oxygen_involved':path['oxygen_involved'],
            'families':[edge['family'] for edge in path['steps']],
            'target_token':path['target_token'], 'target_dependency':deepcopy(dependency),
            'dependency_oxygen_involved':path.get('dependency_oxygen_involved'),
            'dependency_families':[path['steps'][i]['family'] for i in dependency['event_indices']],
            'feed_participation':deepcopy(condition.get('full', [])),
            'dependency_feed_participation':deepcopy(condition.get('target_dependency', [])),
            'condition_assessment':condition_assessment(path, result)}


def execute_case(case, directory, *, slice_states=20, preflight=False, max_slices=None,
                 slice_combinations=None):
    if case['substrate']['kind'] == 'network_fixture':
        if preflight:
            return {'id':case['id'], 'partition':case['partition'], 'status':'preflight_ready'}
        return {'id':case['id'], 'partition':case['partition'], **topology_case(case)}
    job = case_to_job(case)
    try:
        normalized = normalize_job(job)
    except Exception as exc:
        return {'id':case['id'], 'partition':case['partition'], 'status':'input_error',
                'error_type':type(exc).__name__, 'error':str(exc)}
    if preflight:
        return {'id':case['id'], 'partition':case['partition'], 'status':'preflight_ready',
                'materialized_atoms':sum(len(c['snapshot']['nodes']) for c in normalized['contexts']),
                'feed_instances':sum(x.get('count',1) for x in normalized['reactants'])}
    checkpoint = directory/(case['id']+'.checkpoint.json.gz')
    path = directory/(case['id']+'.result.json.gz')
    if path.exists():
        try:
            return _load_saved_benchmark(path)
        except (ValueError, OSError, EOFError) as exc:
            return {'id':case['id'], 'partition':case['partition'], 'status':'cache_integrity_error',
                    'error_type':type(exc).__name__, 'error':str(exc), 'result_file':str(path)}
    try:
        result = (resume_job(checkpoint, checkpoint_path=checkpoint, stop_after=slice_states,
                             stop_after_combinations=slice_combinations)
                  if checkpoint.exists() else
                  run_job(job, checkpoint_path=checkpoint, stop_after=slice_states,
                          stop_after_combinations=slice_combinations))
        slices = 1
        evaluation = _LightEvaluation(result)
        while (not accepted_paths(case, result, evaluation=evaluation) and result['stop_reason'] in
               ('execution_slice', 'combination_slice')):
            if max_slices is not None and slices >= max_slices:
                graph_matches = graph_matched_paths(case, result, evaluation=evaluation)
                return {'id':case['id'], 'partition':case['partition'],
                        'status':'incomplete_slice', 'expanded':result['expanded'],
                        'stop_reason':result['stop_reason'],
                        'raw_paths':len(result['paths']), 'checkpoint':str(checkpoint),
                        'graph_matched_paths':len(graph_matches),
                        'first_target_light_assessment':first_target_light_report(case,result, evaluation=evaluation),
                        'condition_statuses':dict(Counter(condition_assessment(path, result)['status']
                                                          for path in graph_matches)),
                        'note':'Diagnostic stop only; frozen search budget is not exhausted.'}
            result = resume_job(checkpoint, checkpoint_path=checkpoint, stop_after=slice_states,
                                stop_after_combinations=slice_combinations)
            slices += 1
            evaluation = _LightEvaluation(result)
        matching = accepted_paths(case, result, evaluation=evaluation)
        graph_matches = graph_matched_paths(case, result, evaluation=evaluation)
        matching_ids = {id(path) for path in matching}
        condition_statuses = Counter(condition_assessment(path, result)['status'] for path in graph_matches)
        # Finding a graph is not enough: every stored event and mixture plus
        # every exhibited path must survive independent replay.  Preserve a
        # failing result for diagnosis rather than silently dropping it.
        try:
            verification = verify_result(result)
            if verification.get('status') != 'passed':
                raise NotImplementedError('Verifier did not report a completed pass')
        except NotImplementedError as exc:
            verification = {'schema_version':'mechanism-verification-v1', 'status':'pending',
                            'error_type':type(exc).__name__, 'reason':str(exc)}
        except Exception as exc:
            verification = {'schema_version':'mechanism-verification-v1', 'status':'failed',
                            'error_type':type(exc).__name__, 'reason':str(exc),
                            'traceback':traceback.format_exc(limit=8)}
        status = ('verification_'+verification['status'] if verification['status'] != 'passed'
                  else 'passed' if matching
                  else 'condition_pending' if condition_statuses.get('pending')
                  else 'condition_not_satisfied' if graph_matches else 'not_found')
        report = {'id':case['id'], 'partition':case['partition'],
                  'status':status, 'verification':verification,
                  'generation_source_sha256':result.get('source_sha256'),
                  'expanded':result['expanded'], 'stop_reason':result['stop_reason'],
                  'raw_paths':len(result['paths']), 'graph_matched_paths':len(graph_matches),
                  'first_target_light_assessment':first_target_light_report(case,result, evaluation=evaluation),
                  'condition_statuses':dict(condition_statuses), 'accepted_paths':len(matching),
                  'path_summaries':[_path_summary(path, result) for path in matching[:3]],
                  'graph_only_path_summaries':[_path_summary(path, result) for path in graph_matches
                                               if id(path) not in matching_ids][:3],
                  'reference_budget':case['search'],
                  'evidence':case['evidence'], 'notes':case['notes']}
        # Checkpoint is already written separately. This preserves every stored
        # mixture/event without duplicating the full checkpoint in the result.
        result.pop('checkpoint', None)
        _save_result(path, report, result)
        return report
    except Exception as exc:
        return {'id':case['id'], 'partition':case['partition'], 'status':'execution_error',
                'error_type':type(exc).__name__, 'error':str(exc),
                'traceback':traceback.format_exc(limit=8), 'checkpoint':str(checkpoint)}


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--case', action='append', default=[])
    parser.add_argument('--partition', choices=('all','development','holdout'), default='all')
    parser.add_argument('--slice', type=int, default=20, help='expanded states per saved continuation')
    parser.add_argument('--max-slices', type=int, help='diagnostic process stop; preserve checkpoint')
    parser.add_argument('--slice-combinations', type=int, help='also yield within a large mixture')
    parser.add_argument('--preflight', action='store_true')
    parser.add_argument('--out-dir', type=Path, default=HERE/'mechanism_benchmark_runs')
    args=parser.parse_args()
    if (args.slice < 1 or (args.max_slices is not None and args.max_slices < 1) or
            (args.slice_combinations is not None and args.slice_combinations < 1)):
        parser.error('Slice limits must be positive')
    manifest = load_manifest()
    cases = [x for x in manifest['cases'] if
             (args.partition == 'all' or x['partition'] == args.partition) and
             (not args.case or x['id'] in args.case)]
    if args.case and set(args.case) - {x['id'] for x in cases}:
        parser.error('Unknown benchmark case or partition mismatch')
    source = benchmark_source_manifest()
    run_id = hashlib.sha256(_canonical_bytes({'source':source,'manifest':FROZEN_SHA256})).hexdigest()[:16]
    directory = args.out_dir/run_id
    if not args.preflight:
        directory.mkdir(parents=True, exist_ok=True)
    reports=[]
    for case in cases:
        with rdBase.BlockLogs():
            report = execute_case(case, directory, slice_states=args.slice, preflight=args.preflight,
                                  max_slices=args.max_slices, slice_combinations=args.slice_combinations)
        reports.append(report)
        print(json.dumps({'id':report['id'],'status':report['status'],
                          'expanded':report.get('expanded'), 'stop_reason':report.get('stop_reason'),
                          'error':report.get('error') or report.get('verification',{}).get('reason')},
                         ensure_ascii=True), flush=True)
        if not args.preflight:
            # Keep each case's latest status independently.  The aggregate
            # summary is rewritten while a worker moves through its cases and
            # is therefore not an inventory of all completed work.
            _save(directory/(case['id']+'.progress.json'),
                  {'manifest_sha256':FROZEN_SHA256, 'source_sha256':source,
                   'report':report, 'no_DFT':True})
            _save(directory/'summary.json', {'manifest_sha256':FROZEN_SHA256,
                'source_sha256':source, 'selected_cases':[c['id'] for c in cases],
                'reports':reports,'no_DFT':True})
    counts = Counter(r['status'] for r in reports)
    print(json.dumps({'run_id':run_id, 'statuses':dict(counts), 'no_DFT':True}, ensure_ascii=True))
    if any(r['status'] not in ('passed','preflight_ready') for r in reports):
        raise SystemExit(1)


if __name__ == '__main__':
    main()
