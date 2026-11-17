"""Strict, versioned graph-based assessment of first photoproduct formation.

This is an independent post-processor; it does not alter the frozen search,
benchmark runner, chemistry rules, ordered-query semantics or checkpoints.
The recorded target must be a free molecule satisfying the actual query.
For molecular SMILES, its identity consists of the mapped heavy atoms and
their isotopes; the molecular query itself controls isotope and structural
matching, including equivalent isotope positions. Ordinary H atom-map
exchange does not make an existing molecule a new product. Each earlier
matching occurrence is traced using *its own* maps.

SMARTS, local/polymer-fragment and hydrogen-only targets have no fully
specified identity in this version and return pending.  Unsupported
query predicates, truncated matches, incomplete ancestry and unreplayable
events also return pending.  A completed assessment is graph/state evidence,
not proof of an excited-state PES, elementary rate or unique mechanism.

Only a bounded, token-lineage cycle is discounted: deleting its events must
leave an independently validated replay from the actual feed to the exact
same final typed mixture and target. Other interleaved events are kept. This
does not establish a globally minimal number of photons or physical causality.
"""
from collections import Counter
import hashlib
from pathlib import Path

from chemical_state import parse_molecule
from mechanism_dependency import _matched_details, _mol, analyze_target_dependencies, query_pending_reasons
from mechanism_io import _network
from mechanism_query_history import _Tracer
from mechanism_search import _inventory
import run_mechanism_benchmarks as benchmark


ASSESSMENT_VERSION = 'mechanism-photogeneration-heavy-identity-cycle-v2'
SUPERSEDES_EVALUATOR_SHA256 = '549206440dfbf1a6c909d471225f0413f159c8b132b7a8f24822ce189223d1cd'
SUPERSEDES_EVALUATOR_VERSION = 'mechanism-photogeneration-heavy-identity-v1'
_MAX_CYCLE_STEPS = 256
_MAX_PROOF_ATTEMPTS = 64


def evaluator_metadata():
    """Identify the exact independent evaluator used for a stored verdict."""
    return {'version':ASSESSMENT_VERSION,
            'sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest()}


def _replay(network, result, path, *, return_state=False):
    if not isinstance(result.get('initial_tokens'),list) or not isinstance(path.get('steps'),list):
        raise ValueError('Initial material or executable steps are unavailable')
    state = Counter(result['initial_tokens'])
    for index,edge in enumerate(path['steps']):
        consumed = Counter(edge['reactant_tokens'])
        if consumed-state:
            raise ValueError('Step '+str(index)+' consumes material absent from the mixture')
        before = _inventory(network, tuple(state.elements()))
        check = network.validate_event(edge)
        if not check.get('valid'):
            raise ValueError('Step '+str(index)+' failed event validation')
        expansion = edge.get('event_kind') == 'context_expansion'
        if expansion:
            if not check.get('provider_replay'):
                raise ValueError('Step '+str(index)+' failed real provider replay')
        elif not check.get('mapped_replay'):
            raise ValueError('Step '+str(index)+' failed mapped event replay')
        state.subtract(consumed);state.update(edge['product_tokens']);state += Counter()
        if not expansion and before != _inventory(network, tuple(state.elements())):
            raise ValueError('Step '+str(index)+' changed atom/isotope/map inventory')
    if path.get('target_token') not in state:
        raise ValueError('Target token is absent from the final mixture')
    if 'final_tokens' in path and Counter(path['final_tokens']) != state:
        raise ValueError('Recorded final mixture differs from replayed material')
    summary = {'status':'passed','events_verified':len(path['steps']),
               'scope':'event and full-mixture graph/state/inventory replay; not PES'}
    return (summary,state) if return_state else summary


def _prove_removable_photo_cycles(network,result,path,full_state,protected_birth):
    """Prove a bounded subset of redundant photon histories by exact replay.

    A lineage consists only of actual tokens produced by a photon and later
    events that consume tokens in that lineage. Additional real reactants are
    included in its starting multiset. Unrelated interleaved events remain.
    Matching start/end multisets is only a candidate: replay of *every* other
    event from the original feed and exact final typed mixture are mandatory.
    We do not erase an event at which the target first physically appears.
    """
    original = path['steps']
    evidence = {'method':'bounded actual-token lineage and full counterfactual replay',
        'supersedes_evaluator_sha256':SUPERSEDES_EVALUATOR_SHA256,
        'actual_recorded_photons':sum(e.get('photons',0) for e in original),
        'removed_event_indices':[], 'proven_cycles':[], 'unresolved':[],
        'scope':'recorded events only; not global photon minimization or PES causality'}
    if len(original)>_MAX_CYCLE_STEPS:
        evidence['unresolved'].append('Path exceeds the bounded photo-cycle scan')
        return list(range(len(original))),evidence
    indexed = list(enumerate(original))
    attempts = 0
    while True:
        removed = None
        unresolved = []
        for position,(photo_index,photo) in enumerate(indexed):
            if (photo_index>=protected_birth or photo.get('event_kind')!='photon_absorption'
                    or photo.get('photons',0)<=0):
                continue
            active = Counter(photo['product_tokens'])
            origin = Counter(photo['reactant_tokens'])
            selected = [photo_index]
            for event_index,edge in indexed[position+1:]:
                consumed = Counter(edge['reactant_tokens'])
                overlap = consumed & active
                if not overlap:
                    continue
                origin.update(consumed-active)
                active.subtract(overlap);active += Counter()
                active.update(edge['product_tokens'])
                selected.append(event_index)
                if active!=origin:
                    continue
                attempts += 1
                if attempts>_MAX_PROOF_ATTEMPTS:
                    evidence['unresolved'].append('Bounded counterfactual replay attempts exhausted')
                    return [i for i,_ in indexed],evidence
                if protected_birth in selected:
                    unresolved.append({'photon_index':photo_index,'candidate_event_indices':list(selected),
                        'reason':'Cycle touches the first physical target birth'})
                    continue
                selected_set = set(selected)
                candidate = dict(path)
                candidate['steps'] = [e for i,e in indexed if i not in selected_set]
                try:
                    check,final = _replay(network,result,candidate,return_state=True)
                    if final!=full_state:
                        raise ValueError('Final typed mixture differs after cycle deletion')
                except (ValueError,RuntimeError,KeyError,IndexError,TypeError) as exc:
                    unresolved.append({'photon_index':photo_index,'candidate_event_indices':list(selected),
                        'reason':'Counterfactual replay did not prove identical final material',
                        'detail':type(exc).__name__+': '+str(exc)})
                    continue
                removed = selected_set
                evidence['proven_cycles'].append({'photon_index':photo_index,
                    'removed_event_indices':list(selected),
                    'removed_photon_count':sum(original[i].get('photons',0) for i in selected),
                    'retained_interleaved_event_indices':[i for i,_ in indexed
                        if photo_index<i<event_index and i not in selected_set],
                    'full_initial_inventory_replayed':True,'same_final_typed_mixture':True,
                    'same_final_target_token':path['target_token'] in final,
                    'counterfactual_replay':check})
                break
            if removed is not None:
                break
        if removed is None:
            evidence['unresolved'].extend(unresolved)
            break
        indexed = [(i,e) for i,e in indexed if i not in removed]
        evidence['removed_event_indices'].extend(sorted(removed))
    evidence['removed_event_indices'].sort()
    return [i for i,_ in indexed],evidence


def _match(network, token, spec, cache):
    if token not in cache:
        details, truncated = _matched_details(network,token,spec)
        if truncated:
            raise ValueError('Target match enumeration was truncated')
        if not details:
            cache[token] = None
        else:
            mol = _mol(network,token)
            real = [a for a in mol.GetAtoms() if a.GetAtomicNum()]
            atom_maps = [a.GetAtomMapNum() for a in real]
            if not all(atom_maps) or len(atom_maps) != len(set(atom_maps)):
                raise ValueError('A target occurrence lacks unique positive atom maps')
            heavy = tuple(sorted((a.GetAtomMapNum(),a.GetAtomicNum(),a.GetIsotope())
                                 for a in real if a.GetAtomicNum()!=1))
            if not heavy:
                raise ValueError('Hydrogen-only target identity is not defined by the heavy-atom policy')
            isotope_h = []
            for atom in real:
                if atom.GetAtomicNum()!=1 or not atom.GetIsotope():
                    continue
                neighbors = [a.GetAtomMapNum() for a in atom.GetNeighbors() if a.GetAtomicNum()>1]
                if len(neighbors)!=1 or not neighbors[0]:
                    raise ValueError('A labelled hydrogen has ambiguous mapped heavy-atom attachment')
                isotope_h.append((neighbors[0],atom.GetIsotope()))
            # Molecular SMILES matching above handles structure, formal charge,
            # term and isotope placement; these keys preserve atom identity.
            actual = tuple(sorted(atom_maps))
            if not any(tuple(sorted(maps))==actual for maps,_ in details):
                raise ValueError('Molecular query did not match the complete free mapped component')
            # Labelled H positions are exposed as observations.  They are
            # intentionally not part of the identity key: the same molecular
            # isotope query can match two symmetry-equivalent labelled sites.
            cache[token] = {'identity':heavy, 'atom_maps':list(actual),
                            'labelled_hydrogen_positions':[list(x) for x in sorted(isotope_h)]}
    return cache[token]


def assess_path(path, result, *, minimum_photons=1, network=None):
    """Assess one replayable path against first free mapped-molecule birth.

    Returns ``satisfied``, ``not_satisfied`` or ``pending`` with the earliest
    actual matching token/maps, physical birth, prefix dependencies and
    qualifying absorption indices. Indices are zero-based. A query matching
    an initial free molecule with the same mapped-heavy-atom identity is
    explicitly not first formed by the subsequent light history.
    A term-specific electronic-state query may instead be born at an
    explicitly recorded state/energy-transfer event; its event kind is kept.
    The original first-birth/dependency fields and actual photon count are
    never rewritten. ``photo_cycle_analysis`` records any counterfactual
    replay proof; ``effective_*`` and qualifying photon indices use original
    step numbers after the proven cycle events are excluded for evaluation.
    "Satisfied" means the bounded recorded-graph check passed, not that all
    possible alternative mechanisms or globally minimal photon counts were
    established.
    """
    if not isinstance(minimum_photons,int) or isinstance(minimum_photons,bool) or minimum_photons<1:
        raise ValueError('minimum_photons must be a positive integer')
    answer = {'evaluator':evaluator_metadata(),'status':'pending',
        'supersedes_evaluator_sha256':SUPERSEDES_EVALUATOR_SHA256,
        'minimum_photons_before_first_birth':minimum_photons,
        'scope':'free molecular SMILES; mapped heavy atoms; query enforces isotope structure; ordinary H maps interchangeable',
        'initial_matching_target':False, 'first_match_token':None, 'first_match_atom_maps':None,
        'first_availability_step_index':None,'first_physical_birth_step_index':None,
        'first_birth_event_kind':None,'first_birth_dependency_indices':[],
        'qualifying_photon_indices_by_match':[]}
    spec = result.get('job',{}).get('target')
    if not isinstance(spec,dict):
        return {**answer,'reason':'Target specification is unavailable'}
    if spec.get('scope','fragment' if 'smarts' in spec else 'molecule')!='molecule':
        return {**answer,'reason':'Local or polymer-fragment target identity is not defined by this version'}
    if 'smarts' in spec or not spec.get('smiles'):
        return {**answer,'reason':'SMARTS target identity is not defined by this version'}
    reasons = query_pending_reasons(spec)
    if reasons:
        return {**answer,'reason':'Target predicates exceed the dependency model','pending_reasons':reasons}
    steps = path.get('steps')
    final_maps = path.get('target_dependency',{}).get('target_atom_maps')
    if not isinstance(steps,list) or not isinstance(final_maps,list) or not final_maps:
        return {**answer,'reason':'Target maps or executable path are unavailable'}
    try:
        network = _network(result) if network is None else network
        answer['replay'],full_state = _replay(network,result,path,return_state=True)
        answer['actual_recorded_photons'] = sum(e.get('photons',0) for e in steps)
        cache = {}
        final_match = _match(network,path['target_token'],spec,cache)
        if final_match is None or final_match['atom_maps']!=sorted(final_maps):
            return {**answer,'reason':'Final target maps do not describe a matching free molecule'}
        identity = final_match['identity']
        answer['mapped_heavy_atoms'] = [list(x) for x in identity]
        answer['labelled_hydrogen_positions'] = final_match['labelled_hydrogen_positions']
        for token in result['initial_tokens']:
            candidate = _match(network,token,spec,cache)
            if candidate is not None and candidate['identity']==identity:
                return {**answer,'status':'not_satisfied','initial_matching_target':True,
                    'first_match_token':token,'first_match_atom_maps':candidate['atom_maps'],
                    'reason':'A free molecule satisfying the target query with the same mapped heavy atoms already exists in the initial material'}
        first = None
        for index,edge in enumerate(steps):
            fresh = Counter(edge['product_tokens'])-Counter(edge['reactant_tokens'])
            for token in fresh.elements():
                candidate = _match(network,token,spec,cache)
                if candidate is not None and candidate['identity']==identity:
                    first=(index,token,candidate['atom_maps']);break
            if first is not None:
                break
        if first is None:
            return {**answer,'reason':'No ordinary free occurrence of the mapped target identity was observed'}
        index,token,maps = first
        answer.update(first_match_token=token,first_match_atom_maps=maps,
                      first_availability_step_index=index)
        birth,status,pending = _Tracer(network,steps).birth(token,spec,maps,index)
        if status!='formed' or birth is None or pending:
            return {**answer,'reason':'The first matching occurrence has no established physical birth',
                    'birth_trace_status':status,'pending_reasons':pending}
        answer['first_physical_birth_step_index'] = birth
        answer['first_birth_event_kind'] = steps[birth].get('event_kind')
        analyses = [x for x in analyze_target_dependencies(network,steps[:index+1],token,spec)
                    if x.get('target_atom_maps')==maps]
        if not analyses or any(x.get('status')!='complete' or x.get('pending_reasons') for x in analyses):
            return {**answer,'reason':'The first physical formation dependency is unavailable or pending',
                    'pending_reasons':[r for x in analyses for r in x.get('pending_reasons',[])]}
        answer['first_birth_dependency_indices'] = [x['event_indices'] for x in analyses]
        survivors,cycle_evidence = _prove_removable_photo_cycles(network,result,path,full_state,birth)
        answer['photo_cycle_analysis'] = cycle_evidence
        answer['evaluation_only_excluded_photons'] = sum(
            cycle['removed_photon_count'] for cycle in cycle_evidence['proven_cycles'])
        if cycle_evidence['unresolved']:
            return {**answer,'reason':'A possible redundant light cycle could not be safely resolved',
                    'pending_reasons':cycle_evidence['unresolved']}
        effective_steps = [steps[i] for i in survivors]
        if index not in survivors:
            return {**answer,'reason':'The first target occurrence was removed by a cycle proof'}
        effective_index = survivors.index(index)
        if not cycle_evidence['proven_cycles']:
            # The graph is unchanged: re-use the already validated slice.
            effective_birth,effective_analyses = birth,analyses
        else:
            effective_birth,status,pending = _Tracer(network,effective_steps).birth(
                token,spec,maps,effective_index)
            if status!='formed' or effective_birth is None or pending:
                return {**answer,'reason':'Counterfactual first target birth is unavailable or pending',
                        'birth_trace_status':status,'pending_reasons':pending}
            effective_analyses = [x for x in analyze_target_dependencies(
                network,effective_steps[:effective_index+1],token,spec)
                if x.get('target_atom_maps')==maps]
            if (not effective_analyses or any(x.get('status')!='complete' or x.get('pending_reasons')
                                              for x in effective_analyses)):
                return {**answer,'reason':'Counterfactual first target dependencies are unavailable or pending',
                        'pending_reasons':[r for x in effective_analyses for r in x.get('pending_reasons',[])]}
        answer['effective_first_physical_birth_step_index'] = survivors[effective_birth]
        answer['effective_first_birth_dependency_indices'] = [
            [survivors[i] for i in x['event_indices']] for x in effective_analyses]
        groups = [[survivors[i] for i in x['event_indices'] if i<effective_birth and
                   effective_steps[i].get('event_kind')=='photon_absorption' and
                   effective_steps[i].get('photons',0)>0] for x in effective_analyses]
        answer['qualifying_photon_indices_by_match'] = groups
        if all(sum(steps[i]['photons'] for i in group)>=minimum_photons for group in groups):
            return {**answer,'status':'satisfied',
                    'reason':'Each first-formation dependency retains enough earlier absorption after bounded replay-proven cycle removal'}
        return {**answer,'status':'not_satisfied',
                'reason':'Insufficient dependent absorption before first formation after replay-proven cycle removal'}
    except (ValueError,RuntimeError,KeyError,IndexError,TypeError) as exc:
        return {**answer,'reason':'First molecular formation could not be safely assessed',
                'pending_reasons':[type(exc).__name__+': '+str(exc)]}


def evaluate_benchmark(case,result,*,network=None):
    """Return strict accepted paths and per-path rationale without mutating them.

    The frozen runner's target/family/O2 gate remains the first filter; this
    evaluator adds first-birth validation for cases requiring photons, then
    applies the runner's existing explicit-condition participation check.
    Non-light cases are unchanged. ``accepted_paths`` contains the original
    path dicts; ``assessments`` identifies every path by index and node_id.
    """
    minimum = case.get('acceptance',{}).get('minimum_actual_photons',0)
    baseline = benchmark._LightEvaluation(result)
    if network is not None:
        baseline.network,baseline.network_attempted=network,True
    graph_paths = benchmark.graph_matched_paths(case,result,evaluation=baseline)
    eligible = {id(p) for p in graph_paths}
    if minimum and graph_paths and network is None:
        network = baseline.network
    accepted, assessed = [],[]
    for index,path in enumerate(result.get('paths',[])):
        record = {'path_index':index,'node_id':path.get('node_id'),
                  'baseline_graph_matched':id(path) in eligible,'accepted':False}
        if id(path) not in eligible:
            record.update(status='not_evaluated',reason='Frozen target/family/O2/legacy-light graph filter did not match')
        else:
            photo = assess_path(path,result,minimum_photons=minimum,network=network) if minimum else {
                'evaluator':evaluator_metadata(),'status':'not_required','reason':'Case does not require absorption'}
            condition = benchmark.condition_assessment(path,result)
            record.update(status=photo['status'],reason=photo['reason'],
                          photo_assessment=photo,condition_status=condition['status'],
                          condition_assessment=condition)
            if photo['status'] in ('satisfied','not_required') and condition['status'] in ('satisfied','not_required'):
                accepted.append(path)
                record['accepted']=True
        assessed.append(record)
    return {'evaluator':evaluator_metadata(),'minimum_actual_photons':minimum,
            'accepted_paths':accepted,'assessments':assessed}
