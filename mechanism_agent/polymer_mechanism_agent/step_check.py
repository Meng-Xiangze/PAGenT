"""Check one proposed step against the engine's own event list.

The model names the bonds or the product. This module does not invent a
second rule set: a step is legal only when the search enumeration returns it.
"""
from collections import Counter, OrderedDict
from copy import deepcopy
import json
import math
import sys
from pathlib import Path

from rdkit import Chem
from disk_backend.src.oxygen_reservoir import KIND as OXYGEN_SUPPLY, supply_edge

_kernel = Path(__file__).resolve().parents[2] / 'mechanism'
if (_kernel / 'disk_backend').is_dir() and str(_kernel) not in sys.path:
    sys.path.insert(0, str(_kernel))

from disk_backend.src.mechanism_search import (
    Selector, _digest, _initial_session, _make_network, _mol, _step_consumes_dioxygen,
    enumerate_legal_events, event_signature, follow_edge, normalize_job, publish_chain)


def _bond_key(edge):
    maps = edge.get('source_atom_maps') or []
    bonds = []
    for edit in edge.get('physical_edits') or []:
        pair = tuple(sorted(maps[index] for index in edit.get('atoms') or [] if isinstance(index, int) and index < len(maps)))
        bonds.append((pair, edit.get('before'), edit.get('after')))
    return tuple(sorted(bonds, key=str))


def _proposal_key(changes):
    bonds = []
    for edit in changes or []:
        pair = tuple(sorted(int(number) for number in edit['atom_maps']))
        bonds.append((pair, edit['before'], edit['after']))
    return tuple(sorted(bonds, key=str))


_DROPPED_EVENT_SKIP = {
    'enumeration_time_bound', 'window_insufficient', 'resonance_truncated',
    'local_proposal_limit', 'local_photo_proposal_limit', 'event_scope_pending',
    'oxygen_surface_pending',
}


def dropped_event_errors(network, wanted_bonds=None):
    """Exact errors for generated events a legality check did not keep."""
    rows = []
    for record in getattr(network, 'deferred', ()) or ():
        if record.get('status') in _DROPPED_EVENT_SKIP:
            continue
        items = record.get('dropped') or [record]
        for item in items:
            reason = item.get('reason')
            if not reason:
                continue
            changes = item.get('bond_changes') or []
            if wanted_bonds is not None and (not changes or _proposal_key(changes) != wanted_bonds):
                continue
            rows.append({'status': record.get('status'), 'reason': reason, 'bond_changes': changes})
    return rows


def _plain_smiles(mol):
    copy = Chem.Mol(mol)
    for atom in copy.GetAtoms():
        atom.SetAtomMapNum(0)
    return Chem.MolToSmiles(Chem.RemoveHs(copy))


def _product_key(network, edge):
    return tuple(sorted(_plain_smiles(_mol(network, token)) for token in edge.get('product_tokens') or []))


def describe_event(network, edge, identity=None):
    """Readable bond and site record for one legal event."""
    maps = edge.get('source_atom_maps') or []
    changes = []
    for edit in edge.get('physical_edits') or []:
        pair = [maps[index] for index in edit.get('atoms') or [] if isinstance(index, int) and index < len(maps)]
        changes.append({'atom_maps': pair, 'before': edit.get('before'), 'after': edit.get('after')})
    return {'event_id': identity or _digest(edge), 'family': edge.get('family'), 'rule_id': edge.get('rule_id'), 'event_kind': edge.get('event_kind'),
            'photons': int(edge.get('photons') or 0),
            'consumes_oxygen': bool(_step_consumes_dioxygen(edge, network)),
            'bond_changes': changes,
            'products': list(_product_key(network, edge))}


def _boundary_drawing(network, token, mol, cutoffs=()):
    from .cutoff_depiction import cutoff_cap_indices
    kinds = {index: 'finite' for index in cutoff_cap_indices(mol, cutoffs)}
    if token.startswith('C|'):
        from disk_backend.src.polymer_context import boundary_provenance, resolved_boundary_ports
        descriptor = network.descriptor(token)
        ports = (descriptor.get('snapshot') or {}).get('open_ports', [])
        kinds.update({idx: kind for idx, port in resolved_boundary_ports(mol, ports)
                      if (kind := boundary_provenance(descriptor, port)[0]) != 'unknown'})
    if not kinds:
        return None
    drawing = Chem.Mol(mol)
    for atom in drawing.GetAtoms():
        atom.SetAtomMapNum(0)
    flags = []
    for number, (index, kind) in enumerate(sorted(kinds.items()), 1):
        drawing.GetAtomWithIdx(index).SetAtomMapNum(number)
        flags.append([number, kind])
    return {'smiles': Chem.MolToSmiles(Chem.RemoveHs(drawing)), 'boundaries': flags}


def verified_reaction_view(network, edge, *, job=None, prior_edges=()):
    from .cutoff_depiction import resolved_cutoffs
    before_cutoffs = resolved_cutoffs(job or {}, prior_edges)
    after_cutoffs = resolved_cutoffs(job or {}, [*prior_edges, edge])
    def species(tokens, cutoffs, *, ordered=False):
        rows = []
        for token in tokens:
            mol = _mol(network, token)
            rows.append((_plain_smiles(mol), _boundary_drawing(network, token, mol, cutoffs)))
        return sorted(rows, key=lambda row: row[0]) if ordered else rows
    before = species(edge['reactant_tokens'], before_cutoffs)
    after = species(edge['product_tokens'], after_cutoffs, ordered=True)
    result = {'before': [row[0] for row in before], 'after': [row[0] for row in after]}
    for side, rows in (('before', before), ('after', after)):
        if any(row[1] for row in rows):
            result[side + '_depictions'] = [row[1] for row in rows]
    return result


def verified_mechanism(ledger):
    network = ledger['network']
    result = []
    prior = []
    for edge in ledger['edges']:
        if (edge.get('event_kind') not in (OXYGEN_SUPPLY, 'context_expansion')
                and (edge.get('physical_edits') or edge.get('event_kind') == 'chemical_reaction')):
            result.append({'event': describe_event(network, edge),
                           'reaction_view': verified_reaction_view(network, edge, job=ledger['job'], prior_edges=prior)})
        prior.append(edge)
    return result


def _overlap(proposal, edge):
    if not proposal:
        return 0, 0
    wanted = {bond[0] for bond in proposal}
    seen = {bond[0] for bond in _bond_key(edge)}
    wanted_sites = {site for pair in wanted for site in pair}
    seen_sites = {site for pair in seen for site in pair}
    return len(wanted & seen), len(wanted_sites & seen_sites)


_LEDGERS = OrderedDict()
_LEDGER_LIMIT = 8
_STATE_CACHE_LIMIT = 12
_CHOSEN_EDGES = OrderedDict()
_CHOSEN_LIMIT = 256


def _state_key(ledger):
    node = ledger['session']['nodes'][ledger['node_id']]
    return (tuple(node['tokens']), int(node.get('photons') or 0))


def _remember_replay_edge(ledger, signature, edge):
    """Keep the event verified at this state so a later replay does not rebuild it."""
    state = _state_key(ledger)
    bucket = ledger.setdefault('replay_index', {}).setdefault(state, {})
    bucket[signature] = edge
    try:
        decoded = json.loads(signature)
    except (TypeError, ValueError):
        decoded = None
    if isinstance(decoded, dict) and decoded.get('event_id'):
        bucket[decoded['event_id']] = edge
    stamp = _digest(ledger['job'])
    _CHOSEN_EDGES[(stamp, state, signature)] = edge
    _CHOSEN_EDGES.move_to_end((stamp, state, signature))
    while len(_CHOSEN_EDGES) > _CHOSEN_LIMIT:
        _CHOSEN_EDGES.popitem(last=False)


def _index_replay_events(ledger, events):
    state = _state_key(ledger)
    bucket = ledger.setdefault('replay_index', {}).setdefault(state, {})
    for identity, edge in events.items():
        bucket.setdefault(identity, edge)
        bucket.setdefault(json.dumps({'event_id': identity}), edge)


def _edge_on_network(network, edge):
    try:
        for token in tuple(edge.get('reactant_tokens') or ()) + tuple(edge.get('product_tokens') or ()):
            network.descriptor(token)
    except (ValueError, KeyError, TypeError):
        return False
    return True


def _cached_replay_edge(ledger, signature):
    state = _state_key(ledger)
    bucket = (ledger.get('replay_index') or {}).get(state) or {}
    edge = bucket.get(signature)
    if edge is None:
        try:
            decoded = json.loads(signature)
        except (TypeError, ValueError):
            decoded = None
        if isinstance(decoded, dict):
            edge = bucket.get(decoded.get('event_id'))
    if edge is None:
        edge = _CHOSEN_EDGES.get((_digest(ledger['job']), state, signature))
    if edge is None or not _edge_on_network(ledger['network'], edge):
        return None
    return edge


def _model_stop_requested():
    from .provider import stop_check
    stop = stop_check.get()
    return bool(stop and stop())


class _EventSet(dict):
    def __init__(self):
        super().__init__()
        self.support_causes = {}
        self.window_failures = []
        self.rule_skips = []


def _cached_events_for(ledger, event_id):
    """An event list already stored for this mixture, preferring one that contains event_id."""
    node = ledger['session']['nodes'][ledger['node_id']]
    bare = (tuple(node['tokens']), node['photons'])
    cache = ledger.get('event_cache') or {}
    if bare in cache and (not event_id or event_id in cache[bare]):
        return cache[bare]
    if not event_id:
        return None
    for key, events in cache.items():
        if (isinstance(key, tuple) and len(key) >= 2 and key[0] == bare[0]
                and key[1] == bare[1] and event_id in events):
            return events
    return None


def _events_for(ledger, *, focus_atom_maps=None, family=None):
    """Share one bounded list for each exact mapped mixture/photon count.

    A site or family stores its own list. A later unfocused read still
    enumerates the whole mixture, and a cached full list is reused as-is.
    """
    from search_observer import cancelled
    from .provider import ModelStopped
    from disk_backend.src.site_focus import normalize_family, normalize_maps
    node = ledger['session']['nodes'][ledger['node_id']]
    if cancelled() or _model_stop_requested():
        raise ModelStopped('Stopped by user')
    cache = ledger['event_cache']
    focus = normalize_maps(focus_atom_maps)
    family = normalize_family(family)
    bare = (tuple(node['tokens']), node['photons'])
    key = bare if not focus and not family else (*bare, tuple(sorted(focus or ())), family or '')
    if key in cache:
        cache.move_to_end(key)
        return cache[key]
    if bare in cache and not getattr(cache[bare], 'enumeration_truncated', False):
        return cache[bare]
    from disk_backend.src.context_event_bridge import support_cause_sink, support_failure_sink
    from disk_backend.src.photochemical_event_rules import rule_skip_sink
    causes_by_object = {}
    window_failures = {}
    skipped = {}
    def observe_window_failure(failure, spec):
        bonds = _bond_key(spec)
        if not bonds:
            return
        record = {'reason': failure['reason'], 'required_atom_maps': failure['required_maps'],
                  'family': spec['family'], 'rule_id': spec.get('rule_id'),
                  'photons': spec.get('photons', 0), 'consumes_oxygen': bool(spec.get('oxygen_required_term')),
                  'bond_changes': [{'atom_maps': list(pair), 'before': before, 'after': after}
                                   for pair, before, after in bonds]}
        window_failures.setdefault(_digest(record), record)
    def observe_skip(row):
        skipped.setdefault(_digest(row), row)
    def observe(edge, spec):
        bonds = _bond_key(spec)
        if bonds and spec.get('event_kind') == 'chemical_reaction' and not spec.get('photons'):
            causes_by_object.setdefault(id(edge), set()).add((bonds, spec['family'], spec.get('rule_id')))
    observer = support_cause_sink.set(observe)
    window_observer = support_failure_sink.set(observe_window_failure)
    skip_observer = rule_skip_sink.set(observe_skip)
    try:
        raw = enumerate_legal_events(ledger['network'], ledger['job'], node['tokens'], node['photons'],
                                     focus_atom_maps=focus, family=family)
    finally:
        rule_skip_sink.reset(skip_observer)
        support_cause_sink.reset(observer)
        support_failure_sink.reset(window_observer)
    if cancelled() or _model_stop_requested():
        raise ModelStopped('Stopped by user')
    # This is exact identity, not the older family/bonds-only replay signature.
    events = _EventSet()
    events.rule_skips = list(skipped.values())
    events.window_failures = list(window_failures.values())
    for edge in raw:
        identity = _digest(edge)
        events.setdefault(identity, edge)
        if id(edge) in causes_by_object:
            for cause in causes_by_object[id(edge)]:
                events.support_causes.setdefault(cause, set()).add(identity)
    truncated = bool(getattr(ledger['network'], 'enumeration_truncated', False))
    events.enumeration_truncated = truncated
    _index_replay_events(ledger, events)
    if not truncated:
        cache[key] = events
        if len(cache) > _STATE_CACHE_LIMIT:
            cache.popitem(last=False)
    return events


def _merge_event_sets(parts):
    """Union site-focused event lists without dropping truncation or support notes."""
    merged = _EventSet()
    truncated = False
    windows = {}
    skips = {}
    for events in parts:
        if events is None:
            continue
        truncated = truncated or bool(getattr(events, 'enumeration_truncated', False))
        for identity, edge in events.items():
            merged.setdefault(identity, edge)
        for cause, identities in getattr(events, 'support_causes', {}).items():
            merged.support_causes.setdefault(cause, set()).update(identities)
        for row in getattr(events, 'window_failures', ()) or ():
            windows.setdefault(_digest(row), row)
        for row in getattr(events, 'rule_skips', ()) or ():
            skips.setdefault(_digest(row), row)
    merged.window_failures = list(windows.values())
    merged.rule_skips = list(skips.values())
    merged.enumeration_truncated = truncated
    return merged


def _events_touching_any(ledger, focus_maps):
    """Events that touch any focused atom, still under the shared time budget.

    One focused enumeration per atom. This does not walk reactant pairs that
    miss every requested atom.
    """
    from search_observer import enumeration_expired
    sites = []
    for site in focus_maps:
        if type(site) is bool or type(site) is not int or site <= 0 or site in sites:
            continue
        sites.append(site)
    parts = []
    truncated = False
    for site in sites:
        if enumeration_expired():
            truncated = True
            break
        batch = _events_for(ledger, focus_atom_maps=[site])
        parts.append(batch)
        if getattr(batch, 'enumeration_truncated', False):
            truncated = True
            break
    merged = _merge_event_sets(parts)
    if truncated:
        merged.enumeration_truncated = True
    return merged


def _focused_events_miss_proposal(events, proposal, wanted_bonds):
    """True when this site list has neither the requested family nor these edits."""
    family = proposal.get('family')
    if any((not family or family in (edge.get('family'), edge.get('rule_id'))) for edge in events.values()):
        return False
    if wanted_bonds is None:
        return True
    return not any(edge.get('event_kind') != 'context_expansion' and _bond_key(edge) == wanted_bonds
                   for edge in events.values())


def _truncation_receipt(*event_sets):
    """Tell the model when rejection suggestions stopped on the shared time budget."""
    if not any(getattr(events, 'enumeration_truncated', False) for events in event_sets):
        return {}
    from search_observer import truncation_note
    return {'truncated': True, 'truncation_note': truncation_note()}


def rewind_ledger(ledger):
    """Start a clean path while preserving legal-event/descriptor caches."""
    ledger['session'] = deepcopy(ledger['initial_session'])
    ledger['node_id'] = ledger['session']['root_id']
    ledger['edges'] = []
    ledger['saved_signatures'] = []


def ledger_for(directory, job, signatures, *, start=False):
    """Reuse exact known job state or rebuild the selected chain from disk."""
    prepared = normalize_job(job)
    stamp = _digest(prepared)
    live = _LEDGERS.get(directory)
    if live and live['stamp'] == stamp:
        ledger = live['ledger']
        _LEDGERS.move_to_end(directory)
        ledger['replay_truncated'] = False
        if start or list(signatures or ()) != ledger['saved_signatures']:
            rewind_ledger(ledger)
            if not start:
                replay(ledger, signatures or [])
        return ledger
    ledger = open_ledger(prepared)
    ledger['replay_truncated'] = False
    if not start:
        replay(ledger, signatures or [])
    return cache_ledger(directory, ledger)


def cache_ledger(directory, ledger):
    if directory is not None:
        _LEDGERS[directory] = {'stamp': _digest(ledger['job']), 'ledger': ledger}
        _LEDGERS.move_to_end(directory)
        if len(_LEDGERS) > _LEDGER_LIMIT:
            _LEDGERS.popitem(last=False)
    return ledger


def open_ledger(job):
    """Start a chain at the task's initial mixture."""
    job = normalize_job(job)
    network = _make_network(job)
    session = _initial_session(job, network)
    return {'job': job, 'network': network, 'session': session,
            'initial_session': deepcopy(session), 'selector': Selector(network),
            'node_id': session['root_id'], 'edges': [], 'saved_signatures': [],
            'event_cache': OrderedDict()}


def redraw_species(rows, selector):
    """Show one resonance drawing. The stored state is unchanged."""
    if selector is None or not rows:
        return rows
    from rdkit import Chem
    from disk_backend.src.chemical_state import parse_molecule
    from disk_backend.src.resonance import drawing_for
    drawn = []
    for row in rows:
        mapped = row.get('mapped_smiles')
        if not isinstance(mapped, str) or not mapped:
            drawn.append(row)
            continue
        try:
            form = drawing_for(parse_molecule(mapped), selector)
        except (ValueError, RuntimeError):
            form = None
        if form is None:
            drawn.append({**row, 'resonance_form_applied': False})
            continue
        plain = Chem.Mol(form)
        for atom in plain.GetAtoms():
            atom.SetAtomMapNum(0)
        drawn.append({**row, 'smiles': Chem.MolToSmiles(plain),
                      'mapped_smiles': Chem.MolToSmiles(form),
                      'resonance_form': selector, 'resonance_form_applied': True})
    return drawn


def _open_ports(network, token):
    """Continuation marks stored on this token. A * is not an atom."""
    snapshot = (network.descriptor(token).get('snapshot') or {})
    marks = (snapshot.get('metadata') or {}).get('marks') or {}
    ports = []
    for port in snapshot.get('open_ports') or []:
        if port.get('status') not in (None, 'open'):
            continue
        row = {'written_star_map': marks.get(port.get('id')),
               'anchor_map': port.get('anchor_map'),
               'bond_order': port.get('bond_order')}
        ports.append(row)
    return ports


def _fragment_rows(network, token, mol):
    """One row per connected component. Identity is that component's atom maps."""
    frags = Chem.GetMolFrags(mol, asMols=True, sanitizeFrags=False)
    if not frags:
        frags = [mol]
    ports = _open_ports(network, token)
    by_anchor = {}
    for port in ports:
        by_anchor.setdefault(port['anchor_map'], []).append(port)
    oxygen_term = network.descriptor(token).get('term', 'unknown') if token.startswith('O|') else None
    rows = []
    for frag in frags:
        try:
            Chem.SanitizeMol(frag)
        except Exception:
            pass
        maps = sorted(atom.GetAtomMapNum() for atom in frag.GetAtoms()
                      if atom.GetAtomicNum() > 0 and atom.GetAtomMapNum())
        own_ports = []
        for number in maps:
            own_ports.extend(by_anchor.get(number) or [])
        if token.startswith('O|'):
            kind = 'oxygen'
        elif own_ports:
            kind = 'polymer_region'
        else:
            kind = 'complete_species'
        row = {'kind': kind, 'atom_maps': maps, 'mapped_smiles': Chem.MolToSmiles(frag)}
        if own_ports:
            row['open_ports'] = own_ports
        if oxygen_term is not None:
            row['oxygen_term'] = oxygen_term
        row['token_kind'] = token.split('|', 1)[0]
        row['smiles'] = _plain_smiles(frag)
        rows.append(row)
    return rows


def species_view(network, tokens):
    """Current mixture as connected instances, not as engine tokens.

    A token may hold several disconnected components, including two molecules
    of the same graph and two continuing chain fragments. Each component is
    one instance. Its identity is its atom_maps. Continuation is open_ports
    (the written * map and the real atom it is attached to), never a formula
    and never a name. A * drawn in mapped_smiles is that mark, not an atom.
    """
    rows = []
    for token in tokens:
        rows.extend(_fragment_rows(network, token, _mol(network, token)))
    return rows


def instance_for_map(instances, number):
    """Which current instance contains this atom map. Code lookup, not a name."""
    number = int(number)
    hits = [row for row in instances if number in row['atom_maps']]
    if len(hits) == 1:
        row = hits[0]
        info = {'atom_map': number, 'kind': row['kind'],
                'instance_atom_maps': row['atom_maps'],
                'mapped_smiles': row['mapped_smiles']}
        if row.get('open_ports'):
            info['open_ports'] = row['open_ports']
        if row.get('oxygen_term'):
            info['oxygen_term'] = row['oxygen_term']
        return info
    if not hits:
        return {'atom_map': number, 'instance_atom_maps': None,
                'not_in_current_state': True}
    return {'atom_map': number, 'instance_atom_maps': None,
            'in_several_instances': [row['atom_maps'] for row in hits]}


def annotate_bond_changes(changes, instances):
    if not changes:
        return changes
    out = []
    for edit in changes:
        item = dict(edit)
        maps = [int(n) for n in (edit.get('atom_maps') or []) if n is not None]
        item['atom_instances'] = [instance_for_map(instances, n) for n in maps]
        out.append(item)
    return out


def _annotate_event_bonds(obj, instances):
    if isinstance(obj, dict):
        new = {}
        for key, value in obj.items():
            if key == 'bond_changes' and isinstance(value, list) and value and isinstance(value[0], dict) and 'atom_maps' in value[0]:
                new[key] = annotate_bond_changes(value, instances)
            else:
                new[key] = _annotate_event_bonds(value, instances)
        return new
    if isinstance(obj, list):
        return [_annotate_event_bonds(item, instances) for item in obj]
    return obj


def checked_atom_instances(proposal, instances):
    seen = []
    for edit in proposal.get('bond_changes') or []:
        for number in edit.get('atom_maps') or []:
            if number is not None and int(number) not in seen:
                seen.append(int(number))
    for number in proposal.get('atom_maps') or []:
        if number is not None and int(number) not in seen:
            seen.append(int(number))
    return [instance_for_map(instances, number) for number in seen]


UNDER_CURRENT_EXPANSION = 'This is under the current expansion of the chain.'


def under_current_expansion(message):
    """Every chain-related error states that it is about the chain as now expanded."""
    text = (message or '').strip()
    if not text:
        return UNDER_CURRENT_EXPANSION
    if text.startswith(UNDER_CURRENT_EXPANSION):
        return text
    return UNDER_CURRENT_EXPANSION + ' ' + text


def emphasize_current_expansion(result):
    """Put the current-expansion sentence on an error receipt and every reason."""
    if not isinstance(result, dict):
        return result
    out = dict(result)
    out['under_current_expansion_of_the_chain'] = UNDER_CURRENT_EXPANSION
    for key in ('reason', 'message'):
        if out.get(key):
            out[key] = under_current_expansion(out[key])
    rows = out.get('reasons')
    if isinstance(rows, list):
        emphasized = []
        for row in rows:
            if isinstance(row, dict):
                item = dict(row)
                if item.get('message'):
                    item['message'] = under_current_expansion(item['message'])
                elif item.get('reason'):
                    item['reason'] = under_current_expansion(item['reason'])
                emphasized.append(item)
            else:
                emphasized.append(row)
        out['reasons'] = emphasized
    return out


def receipt_with_instances(result, before, after=None, proposal=None):
    """Lead with the current instance list. Label every changed map by the
    instance it belonged to in the mixture the step was checked against.
    Accepted: state is the mixture after the step. Rejected: state is unchanged.
    Does not change whether the step is accepted.
    """
    if isinstance(result, dict) and result.get('status') != 'accepted':
        result = emphasize_current_expansion(result)
    state = after if after is not None else before
    annotated = _annotate_event_bonds(result, before)
    checked = checked_atom_instances(proposal or {}, before)
    if not checked:
        event = annotated.get('event') if isinstance(annotated.get('event'), dict) else {}
        checked = checked_atom_instances(event, before)
    ordered = {'state': state, 'checked_atom_instances': checked}
    for key, value in annotated.items():
        if key != 'state':
            ordered[key] = value
    return ordered




def _proposal_atom_maps(proposal):
    maps = set()
    for edit in proposal.get('bond_changes') or []:
        maps.update(int(n) for n in (edit.get('atom_maps') or []) if n is not None)
    maps.update(int(n) for n in (proposal.get('atom_maps') or []) if n is not None)
    return maps


_O2_TERM_HOW = (
    'Triplet O2 steps require oxygen_term X3Sigma_g- on the written O2. '
    'Singlet O2 steps require a1Delta_g or b1Sigma_g+. '
    'The drawing does not choose the term.')


def recorded_oxygen_ozone_notes(ledger, proposal):
    """Why an O2 or ozone step does not appear, from the recorded species, not from a guessed family."""
    from .structure_definition import OXYGEN_HOW, OZONE_LEWIS_HOW, OZONE_NOT_LEWIS_HOW, _is_ozone_lewis, _three_oxygen_only
    network = ledger['network']
    node = ledger['session']['nodes'][ledger['node_id']]
    used = _proposal_atom_maps(proposal)
    consumes = proposal.get('consumes_oxygen')
    reservoir = (ledger['job'].get('conditions') or {}).get('oxygen_reservoir')
    notes = []
    unknown = []
    written = []
    for token in node['tokens']:
        if str(token).startswith('C|'):
            continue
        mol = _mol(network, token)
        if mol is None:
            continue
        maps = {atom.GetAtomMapNum() for atom in mol.GetAtoms() if atom.GetAtomMapNum()}
        kind = network.descriptor(token).get('kind')
        if kind == 'oxygen_electronic_state':
            term = network.descriptor(token).get('term')
            written.append({'atom_maps': sorted(maps), 'oxygen_term': term,
                            'smiles': Chem.MolToSmiles(mol)})
            if term == 'unknown':
                unknown.append(sorted(maps))
            if used & maps and term == 'unknown':
                why = ('This step uses written O2 that has no electronic term, so triplet and '
                       'singlet O2 steps do not appear. ') + _O2_TERM_HOW + ' ' + OXYGEN_HOW
                notes.append({'reason_code': 'oxygen_term_unassigned', 'reason': why, 'message': why,
                              'detail': {'written_oxygen': [row for row in written if set(row['atom_maps']) & used]}})
        elif used & maps and _three_oxygen_only(mol):
            if _is_ozone_lewis(mol):
                why = OZONE_LEWIS_HOW
                code = 'ozone_lewis_recorded'
            else:
                why = OZONE_NOT_LEWIS_HOW
                code = 'ozone_not_lewis'
            notes.append({'reason_code': code, 'reason': why, 'message': why,
                          'detail': {'atom_maps': sorted(maps),
                                     'smiles': Chem.MolToSmiles(mol)}})
    if consumes:
        if not reservoir:
            why = ('consumes_oxygen takes O2 from oxygen_reservoir, and there is no open oxygen supply. '
                   'Written O2 is a finite molecule and is not that supply. '
                   'To use an open air supply, omit the drawn O2 and set oxygen_reservoir to X3Sigma_g-. '
                   'To use the written O2, do not set consumes_oxygen; set oxygen_term on that O2 and cite its atom maps.')
            notes.append({'reason_code': 'oxygen_supply_missing', 'reason': why, 'message': why,
                          'detail': {'written_oxygen': written, 'oxygen_reservoir': None}})
        else:
            pending = supply_edge(ledger['job'], network, node['tokens'])
            if pending is not None:
                why = ('consumes_oxygen takes O2 from the open supply, but that O2 is not yet a molecule in this mixture, '
                       'so triplet and singlet O2 steps on it do not appear. '
                       'This is not a chemical step. Call supplement_pool to add one molecule of the recorded open oxygen '
                       'supply to the pool. n does not change. Then write the chemical step on that molecule’s atom maps. '
                       'Do not submit the supply as a step, and do not set consumes_oxygen on the supplement.')
                notes.append({'reason_code': 'oxygen_supply_not_in_mixture', 'reason': why, 'message': why,
                              'detail': {'available_oxygen_supply': {k: v for k, v in pending['reservoir'].items()},
                                         'oxygen_reservoir': reservoir}})
        if unknown and not reservoir:
            why = ('Written O2 has no electronic term, so triplet and singlet O2 steps on that molecule do not appear. '
                   ) + OXYGEN_HOW
            if not any(n['reason_code'] == 'oxygen_term_unassigned' for n in notes):
                notes.append({'reason_code': 'oxygen_term_unassigned', 'reason': why, 'message': why,
                              'detail': {'written_oxygen': written}})
    # Keep one note per code, first occurrence.
    seen = set()
    out = []
    for note in notes:
        if note['reason_code'] in seen:
            continue
        seen.add(note['reason_code'])
        out.append(note)
    return out


def available_oxygen_supply(ledger):
    node = ledger['session']['nodes'][ledger['node_id']]
    edge = supply_edge(ledger['job'], ledger['network'], node['tokens'])
    if edge is None:
        return None
    return {'event_id': _digest(edge), **edge['reservoir']}


def signature_text(edge):
    """Legacy portable signature used to map gap search steps."""
    return json.dumps(event_signature(edge))


def _exact_signature(edge, identity=None):
    return json.dumps({'event_id': identity or _digest(edge)})


def _find_signature(ledger, signature):
    cached = _cached_replay_edge(ledger, signature)
    if cached is not None:
        return cached
    from search_observer import enumeration_expired
    if enumeration_expired():
        ledger['replay_truncated'] = True
        return None
    events = _events_for(ledger)
    try:
        decoded = json.loads(signature)
    except (TypeError, ValueError):
        decoded = None
    if isinstance(decoded, dict):
        edge = events.get(decoded.get('event_id'))
    else:
        candidates = [item for item in events.values() if signature_text(item) == signature]
        # A less-detailed legacy signature cannot choose between distinct events.
        edge = candidates[0] if len(candidates) == 1 else None
    if edge is None and (getattr(events, 'enumeration_truncated', False) or enumeration_expired()):
        ledger['replay_truncated'] = True
        return None
    if edge is not None:
        _remember_replay_edge(ledger, signature, edge)
    return edge


POOL_ADDITION = 'reactant_pool_addition'


def pool_addition_signature(added_smiles):
    return json.dumps({'event_kind': POOL_ADDITION, 'added_smiles': list(added_smiles)}, sort_keys=True)


def pool_addition_from_signature(signature):
    try:
        decoded = json.loads(signature)
    except (TypeError, ValueError):
        return None
    if not isinstance(decoded, dict) or decoded.get('event_kind') != POOL_ADDITION:
        return None
    added = decoded.get('added_smiles')
    if not isinstance(added, list) or not added or any(not isinstance(item, str) or not item.strip() for item in added):
        return None
    return added


def _mixture_atom_maps(ledger):
    node = ledger['session']['nodes'][ledger['node_id']]
    occupied = set()
    for token in node['tokens']:
        try:
            mol = _mol(ledger['network'], token)
        except (KeyError, ValueError, TypeError):
            continue
        occupied.update(atom.GetAtomMapNum() for atom in mol.GetAtoms() if atom.GetAtomMapNum())
    return occupied


def _job_oxygen_term(job):
    """Term already recorded for written O2; None means a later written O2 is unknown."""
    for item in job.get('reactants') or []:
        if isinstance(item, dict) and item.get('oxygen_term'):
            return item['oxygen_term']
    return None


def pool_addition_problems(ledger, added_smiles, *, source_id='pool_addition'):
    """Every reason these components cannot be added to the current mixture."""
    from .structure_definition import written_pool_inputs, _problem
    written = '.'.join(added_smiles)
    reserved = _mixture_atom_maps(ledger)
    job = ledger['session']['job']
    try:
        built = written_pool_inputs(source_id, written, reserved_maps=reserved,
                                    oxygen_term=_job_oxygen_term(job),
                                    separate_unmarked=True)
    except ValueError as exc:
        return [_problem('added_smiles_invalid', 'mapped_smiles', written,
                         'a SMILES that parses', str(exc))], None
    clash = sorted(set(built['maps']) & reserved)
    if clash:
        shown = ', '.join(str(n) for n in clash)
        return [_problem('added_map_reused', 'mapped_smiles', clash,
                         'map numbers not already used in the current mixture',
                         'These map numbers are already in the current mixture: '+shown+'. Give the new species unused map numbers.')], None
    if (job.get('conditions') or {}).get('oxygen_reservoir') and any(
            row.get('kind') == 'oxygen' for row in built['species']):
        return [_problem('oxygen_supplied_twice', 'mapped_smiles', written,
                         'either written O2 or oxygen_reservoir, not both',
                         'An open oxygen supply is already recorded. Do not also add a drawn O2. '
                         'Clear oxygen_reservoir, or omit the drawn O2.')], None
    return [], built


def build_pool_addition_edge(ledger, added_smiles, *, source_id='pool_addition'):
    """An event that introduces already-written species into the current mixture.

    A component that carries a continuation mark becomes a polymer context.
    Every other added component is an ordinary reactant. Written O2 keeps the
    recorded term, or unknown; it is never given the triplet by default.
    Ozone is not O2.
    """
    from disk_backend.src.polymer_context import PolymerContext
    from disk_backend.src.context_event_bridge import provider_from_spec
    problems, built = pool_addition_problems(ledger, added_smiles, source_id=source_id)
    if problems:
        raise ValueError(problems[0]['message'])
    network = ledger['network']
    provenance = ledger['session'].setdefault('atom_provenance', {})
    tokens, products, maps = [], [], []

    def remember(numbers, role):
        maps.extend(numbers)
        for number in numbers:
            key = str(number)
            if key not in provenance:
                provenance[key] = {'source_id': source_id, 'role': role}

    for item in built['inputs'].get('reactants') or []:
        if 'oxygen_term' in item:
            token = network.initial(item['smiles'], oxygen_term=item['oxygen_term'])
            role = 'oxygen'
        else:
            token = network.ordinary(item['smiles'])
            role = 'reactant'
        tokens.append(token)
        products.append(item['smiles'])
        mol = _mol(network, token)
        remember(sorted(atom.GetAtomMapNum() for atom in mol.GetAtoms() if atom.GetAtomMapNum()), role)
    for item in built['inputs'].get('contexts') or []:
        context = PolymerContext.from_snapshot(item['snapshot'], provider=provider_from_spec(item.get('provider')))
        token = network.initial(context)
        tokens.append(token)
        products.append(item['snapshot'].get('metadata', {}).get('written_smiles') or item['id'])
        remember(sorted(node['map'] for node in item['snapshot']['nodes']), 'polymer')
    return {'rule_id': 'environment.reactant_pool_addition', 'rule_version': 1,
            'event_kind': POOL_ADDITION, 'family': 'reactant pool addition', 'physical_event': False,
            'photons': 0, 'reactant_tokens': [], 'product_tokens': tokens,
            'reactants': [], 'products': products, 'source_atom_maps': [],
            'physical_edits': [], 'radical_edits': [], 'charge_edits': [],
            'pool_addition': {'source_id': source_id, 'atom_maps': sorted(set(maps)),
                              'added_smiles': list(added_smiles),
                              'species': built['species']}}


def apply_pool_addition(ledger, added_smiles, *, source_id='pool_addition'):
    """Add the new written components to the current mixture and record the step."""
    edge = build_pool_addition_edge(ledger, added_smiles, source_id=source_id)
    signature = pool_addition_signature(added_smiles)
    ledger['node_id'] = follow_edge(ledger['session'], ledger['network'], ledger['selector'], ledger['node_id'], edge)
    ledger['edges'].append(edge)
    ledger['saved_signatures'].append(signature)
    return signature, edge


CHAIN_SEGMENT = 'chain_segment_expansion'


def chain_segment_signature(at, segment_smiles):
    return json.dumps({'event_kind': CHAIN_SEGMENT, 'at': int(at), 'segment_smiles': segment_smiles}, sort_keys=True)


def chain_segment_from_signature(signature):
    try:
        decoded = json.loads(signature)
    except (TypeError, ValueError):
        return None
    if not isinstance(decoded, dict) or decoded.get('event_kind') != CHAIN_SEGMENT:
        return None
    at, segment = decoded.get('at'), decoded.get('segment_smiles')
    if type(at) is not int or not isinstance(segment, str) or not segment.strip():
        return None
    return {'at': at, 'segment_smiles': segment}


def oxygen_supply_from_signature(signature):
    try:
        decoded = json.loads(signature)
    except (TypeError, ValueError):
        return None
    if not isinstance(decoded, dict) or decoded.get('event_kind') != OXYGEN_SUPPLY:
        return None
    term, occurrence = decoded.get('oxygen_term'), decoded.get('occurrence')
    if term not in ('X3Sigma_g-', 'a1Delta_g') or type(occurrence) is not int or occurrence < 1:
        return None
    return {'oxygen_term': term, 'occurrence': occurrence}


def oxygen_supply_signature(edge):
    source = edge['reservoir']
    return json.dumps({'event_kind': OXYGEN_SUPPLY, 'occurrence': source['occurrence'],
                       'oxygen_term': source['oxygen_term']}, sort_keys=True)


def _emphasize_problems(problems):
    return [{**row, 'message': under_current_expansion(row.get('message') or row.get('code'))}
            if isinstance(row, dict) else row for row in (problems or [])]


def restore_prefix(ledger, signatures):
    """Put the ledger back to exactly these saved signatures. Used when a supplement fails."""
    rewind_ledger(ledger)
    replay(ledger, signatures or [])


def current_pool(ledger):
    """Every connected instance of the current mixture. Not paged."""
    node = ledger['session']['nodes'][ledger['node_id']]
    return {
        'state': species_view(ledger['network'], node['tokens']),
        'n': node['depth'] + 1,
        'available_oxygen_supply': available_oxygen_supply(ledger),
    }


def _open_star_maps(ledger):
    rows = []
    node = ledger['session']['nodes'][ledger['node_id']]
    for token in node['tokens']:
        if not str(token).startswith('C|'):
            continue
        for port in _open_ports(ledger['network'], token):
            rows.append({'token': token, **port})
    return rows


def _live_polymer_mol(ledger, token):
    """Current polymer with * still present, each * carrying its written map number."""
    from disk_backend.src.polymer_context import graph_to_mol
    ctx = ledger['network'].context(token)
    mol = graph_to_mol(ctx, include_boundary_stubs=True)
    marks = (ctx.metadata or {}).get('marks') or {}
    for atom in mol.GetAtoms():
        if atom.GetAtomicNum() == 0 and atom.HasProp('_PolymerBoundaryPort'):
            written = marks.get(atom.GetProp('_PolymerBoundaryPort'))
            if written:
                atom.SetAtomMapNum(int(written))
    return mol, ctx



def _ordinary_maps(used):
    from disk_backend.src.oxygen_reservoir import MAP_FLOOR
    return [int(n) for n in used if n and int(n) < MAP_FLOOR]


def _next_ordinary_map(used):
    from disk_backend.src.oxygen_reservoir import MAP_FLOOR
    n = max(_ordinary_maps(used), default=0) + 1
    if n >= MAP_FLOOR:
        raise ValueError('Ordinary atom-map numbers are exhausted below the oxygen supply namespace')
    return n


def _attach_segment_to_live_mol(mol, at, segment_smiles, reserved_maps):
    """Replace one [*:at] of the live polymer. Existing atom maps, including H, stay."""
    from .structure_definition import _problem
    problems = []
    field = f'attach.at={at}'
    rw = Chem.RWMol(mol)
    marks = {}
    for atom in rw.GetAtoms():
        if atom.GetAtomicNum() == 0 and atom.GetAtomMapNum():
            marks.setdefault(atom.GetAtomMapNum(), []).append(atom.GetIdx())
    if at not in marks:
        problems.append(_problem('attach_mark_not_found', field, at, sorted(marks),
                                 'at must be the map number N of a [*:N] that is still open in the current pool.'))
        return None, problems
    if len(marks[at]) != 1:
        problems.append(_problem('attach_mark_ambiguous', field, at, 'one [*:N] with this N',
                                 'Several * in the current pool carry this map number.'))
        return None, problems
    written = Chem.MolFromSmiles(segment_smiles) if isinstance(segment_smiles, str) and segment_smiles.strip() else None
    if written is None:
        problems.append(_problem('segment_smiles_invalid', 'attach.segment_smiles', segment_smiles, 'a valid SMILES',
                                 'The segment SMILES does not parse.'))
        return None, problems
    if written.GetAtomWithIdx(0).GetAtomicNum() == 0:
        problems.append(_problem('segment_starts_with_mark', 'attach.segment_smiles', segment_smiles,
                                 'a real atom written first',
                                 'The first written atom bonds in place of the *; it must be a real atom.'))
        return None, problems
    from disk_backend.src.oxygen_reservoir import MAP_FLOOR
    used = {atom.GetAtomMapNum() for atom in rw.GetAtoms() if atom.GetAtomMapNum()} | set(reserved_maps)
    numbered = [atom.GetAtomMapNum() for atom in written.GetAtoms() if atom.GetAtomMapNum()]
    oxygen_ns = sorted({n for n in numbered if n >= MAP_FLOOR})
    if oxygen_ns:
        problems.append(_problem('segment_map_in_oxygen_namespace', 'attach.segment_smiles', oxygen_ns,
                                 f'map numbers below {MAP_FLOOR}',
                                 'These map numbers belong to the recorded open oxygen supply namespace. '
                                 'A chain segment cannot use them.'))
        return None, problems
    clashes = sorted({n for n in numbered if n in used})
    if clashes:
        problems.append(_problem('segment_map_reused', 'attach.segment_smiles', clashes,
                                 'map numbers not already used in the current pool',
                                 'A segment atom reuses a map number already in the current pool.'))
        return None, problems
    repeated = sorted({n for n in numbered if numbered.count(n) > 1})
    if repeated:
        problems.append(_problem('atom_map_repeated', 'attach.segment_smiles', repeated,
                                 'each map number used once',
                                 'The segment uses the same map number more than once.'))
        return None, problems
    star = marks[at][0]
    star_atom = rw.GetAtomWithIdx(star)
    bond = star_atom.GetBonds()[0] if star_atom.GetDegree() else None
    if bond is None:
        problems.append(_problem('attach_mark_not_found', field, at, sorted(marks),
                                 'The * is not bonded to a real atom.'))
        return None, problems
    anchor = bond.GetOtherAtomIdx(star)
    order = bond.GetBondType()
    part = Chem.MolFromSmiles('[*:999]' + segment_smiles) or written
    offset = rw.GetNumAtoms()
    for atom in part.GetAtoms():
        rw.AddAtom(atom)
    for item in part.GetBonds():
        rw.AddBond(item.GetBeginAtomIdx() + offset, item.GetEndAtomIdx() + offset, item.GetBondType())
    join = offset
    dummy = None
    for atom in part.GetAtoms():
        if atom.GetAtomicNum() == 0 and atom.GetAtomMapNum() == 999:
            dummy = atom.GetIdx() + offset
            join = atom.GetNeighbors()[0].GetIdx() + offset
            break
    rw.AddBond(anchor, join, order)
    if dummy is not None:
        rw.RemoveAtom(dummy)
        if dummy < star:
            star -= 1
    rw.RemoveAtom(star)
    out = rw.GetMol()
    out = Chem.AddHs(out)
    next_map = _next_ordinary_map(used)
    for atom in out.GetAtoms():
        atom.SetNoImplicit(True)
        if atom.GetAtomicNum() and not atom.GetAtomMapNum():
            atom.SetAtomMapNum(next_map)
            next_map += 1
    try:
        Chem.SanitizeMol(out)
    except Exception as exc:
        return None, [_problem('attached_structure_invalid', 'attach', str(exc), 'a valence-valid structure',
                               'The structure after attaching the segment is not chemically valid.')]
    return out, []


def _context_from_live_mol(name, mol, source_id, map_namespace=None):
    from .structure_definition import pool_from_real_mol
    from disk_backend.src.polymer_context import PolymerContext, StaticBlockProvider
    ports = []
    for atom in mol.GetAtoms():
        if atom.GetAtomicNum():
            continue
        bond = atom.GetBonds()[0]
        neighbor = bond.GetOtherAtom(atom)
        ident = f'mark{len(ports) + 1}'
        ports.append({'id': ident, 'anchor_map': neighbor.GetAtomMapNum(), 'external_id': ident,
                      'bond_order': bond.GetBondTypeAsDouble(), 'written_map': atom.GetAtomMapNum() or None})
    stereo = {}
    for atom in mol.GetAtoms():
        if atom.GetAtomicNum() and str(atom.GetChiralTag()) != 'CHI_UNSPECIFIED':
            stereo[atom.GetAtomMapNum()] = [n.GetAtomMapNum() for n in atom.GetNeighbors()]
    rw = Chem.RWMol(mol)
    for index in sorted((atom.GetIdx() for atom in rw.GetAtoms() if not atom.GetAtomicNum()), reverse=True):
        rw.RemoveAtom(index)
    written = Chem.MolToSmiles(mol)
    inputs, species, provider, polymer_maps = pool_from_real_mol(
        name, written, rw.GetMol(), ports, stereo)
    if not inputs.get('contexts'):
        from .structure_definition import _problem
        return None, [_problem('attached_structure_invalid', 'attach', written,
                               'a chain that still has its continuation marks as open ports, or a connected chain',
                               'Attaching the segment did not leave a polymer chain in the pool.')]
    snap = inputs['contexts'][0]['snapshot']
    snap.setdefault('metadata', {})
    snap['metadata']['model'] = 'explicit_finite_context'
    snap['metadata']['source_id'] = source_id
    if map_namespace:
        snap['metadata']['map_namespace'] = map_namespace
    context = PolymerContext.from_snapshot(snap, provider=StaticBlockProvider({}))
    return context, []


def apply_chain_segment(ledger, at, segment_smiles, *, source_id=None):
    """Expand the current chain: put a written segment in place of one open *.

    This is chain expansion, not a supplement of material. It may be done at any
    time. It is not a chemical step. n does not change.
    """
    from .structure_definition import _problem
    node = ledger['session']['nodes'][ledger['node_id']]
    holders = [row for row in _open_star_maps(ledger) if row.get('written_star_map') == at]
    if not holders:
        available = sorted({row['written_star_map'] for row in _open_star_maps(ledger) if row.get('written_star_map')})
        return _emphasize_problems([_problem('attach_mark_not_found', 'attach.at', at, available,
                         'at must be the map number N of a [*:N] that is still open in the current pool. '
                         'Open * map numbers now: ' + (', '.join(str(n) for n in available) or 'none') + '.')]), None
    if len(holders) != 1:
        return _emphasize_problems([_problem('attach_mark_ambiguous', 'attach.at', at, 'one open [*:N] with this N',
                         'Several open * in the current pool carry this map number.')]), None
    token = holders[0]['token']
    mol, ctx = _live_polymer_mol(ledger, token)
    name = source_id or ((ctx.metadata or {}).get('source_id')
                         or (ledger['job'].get('contexts') or [{}])[0].get('id') or 'polymer')
    attached, problems = _attach_segment_to_live_mol(mol, at, segment_smiles, _mixture_atom_maps(ledger))
    if problems:
        return _emphasize_problems(problems), None
    context, problems = _context_from_live_mol(
        name, attached, name, map_namespace=(ctx.metadata or {}).get('map_namespace'))
    if problems:
        return _emphasize_problems(problems), None
    before_maps = set(ctx.graph)
    try:
        new_token = ledger['network'].initial(context)
    except Exception as exc:
        return _emphasize_problems([_problem('attached_structure_invalid', 'attach', str(exc), 'a chain the engine can record',
                         'The engine could not record the chain after attaching the segment: ' + str(exc))]), None
    gained = sorted(set(context.graph) - before_maps)
    provenance = ledger['session'].setdefault('atom_provenance', {})
    previous_provenance = deepcopy(provenance)
    for number in gained:
        key = str(number)
        if key not in provenance:
            provenance[key] = {'source_id': name, 'role': 'polymer'}
    edge = {'rule_id': 'environment.chain_segment_expansion', 'rule_version': 1,
            'event_kind': CHAIN_SEGMENT, 'family': 'chain segment expansion',
            'physical_event': False, 'photons': 0,
            'reactant_tokens': [token], 'product_tokens': [new_token],
            'reactants': [], 'products': [Chem.MolToSmiles(attached)],
            'source_atom_maps': [], 'physical_edits': [], 'radical_edits': [], 'charge_edits': [],
            'chain_segment_expansion': {'at': at, 'segment_smiles': segment_smiles,
                                         'added_atom_maps': gained,
                                         'source_id': name}}
    signature = chain_segment_signature(at, segment_smiles)
    try:
        ledger['node_id'] = follow_edge(ledger['session'], ledger['network'], ledger['selector'],
                                        ledger['node_id'], edge)
    except Exception as exc:
        ledger['session']['atom_provenance'] = previous_provenance
        return _emphasize_problems([_problem('attached_structure_invalid', 'attach', str(exc),
                         'the current chain with this segment in place of that *',
                         'The engine could not put the segment into the current pool: ' + str(exc))]), None
    ledger['edges'].append(edge)
    ledger['saved_signatures'].append(signature)
    return [], {'signature': signature, 'edge': edge}


def apply_recorded_oxygen_supply(ledger):
    """Supplement: put one more molecule of the recorded open oxygen supply into the pool.

    This is not chain expansion and not a chemical step. n does not change.
    Another molecule may be added even if a free molecule of that term is already
    in the pool. Search still adds oxygen only when none is free.
    """
    from .structure_definition import _problem
    node = ledger['session']['nodes'][ledger['node_id']]
    job = ledger['job']
    config = (job.get('conditions') or {}).get('oxygen_reservoir')
    if not config:
        return _emphasize_problems([_problem('oxygen_supply_not_recorded', 'oxygen_supply', True,
                         'an open oxygen supply recorded when the pool was established',
                         'No open oxygen supply was recorded when the pool was established. '
                         'Another oxygen molecule cannot be added. Conditions cannot be changed now.')]), None
    edge = supply_edge(job, ledger['network'], node['tokens'], only_if_none_free=False)
    if edge is None:
        return _emphasize_problems([_problem('oxygen_supply_unavailable', 'oxygen_supply', True,
                         'one more molecule of the recorded open oxygen supply',
                         'The recorded open oxygen supply could not add another molecule to the current pool.')]), None
    signature = oxygen_supply_signature(edge)
    try:
        ledger['node_id'] = follow_edge(ledger['session'], ledger['network'], ledger['selector'],
                                        ledger['node_id'], edge)
    except Exception as exc:
        return _emphasize_problems([_problem('oxygen_supply_failed', 'oxygen_supply', True,
                         'one more molecule of the recorded open oxygen supply added to the pool',
                         'The engine could not add the recorded open oxygen supply to the pool: ' + str(exc))]), None
    ledger['edges'].append(edge)
    ledger['saved_signatures'].append(signature)
    return [], {'signature': signature, 'edge': edge}


def _written_mol(smiles):
    from rdkit import Chem
    parser = Chem.SmilesParserParams()
    parser.removeHs = False
    return Chem.MolFromSmiles(smiles, parser) if smiles else None


def _is_polymer_smiles(smiles):
    mol = _written_mol(smiles)
    return mol is not None and any(atom.GetAtomicNum() == 0 for atom in mol.GetAtoms())


def _written_map_numbers(smiles):
    mol = _written_mol(smiles)
    if mol is None:
        return None
    return sorted({atom.GetAtomMapNum() for atom in mol.GetAtoms() if atom.GetAtomMapNum()})


def _looks_like_o2(smiles):
    mol = _written_mol(smiles)
    if mol is None:
        return False
    atoms = [atom for atom in mol.GetAtoms() if atom.GetAtomicNum() != 1]
    return len(atoms) == 2 and all(atom.GetAtomicNum() == 8 for atom in atoms)


def apply_supplement(ledger, *, kind, mapped_smiles=None, species=None):
    """Put another polymer chain, or another molecule of an allowed recorded supply, into the pool.

    This is 补充, not 链段展开. It is not a chemical step. n does not change.
    Failure restores the complete pool from before this call and returns every reason.
    """
    from .structure_definition import _problem
    prefix = list(ledger['saved_signatures'])
    previous_provenance = deepcopy(ledger['session'].get('atom_provenance') or {})

    def fail(problems):
        ledger['session']['atom_provenance'] = previous_provenance
        restore_prefix(ledger, prefix)
        return _emphasize_problems(problems), None, current_pool(ledger)

    problems = []
    if kind not in ('another_chain', 'another_allowed_molecule'):
        problems.append(_problem(
            'supplement_kind_invalid', 'kind', kind,
            'another_chain or another_allowed_molecule',
            'kind must be another_chain (one more polymer chain) or another_allowed_molecule '
            '(one more molecule of a supply recorded when the pool was established). '
            'This is not chain expansion. To lengthen the current chain at an open *, call expand_chain.'))
    if kind == 'another_chain' and species not in (None, ''):
        problems.append(_problem(
            'species_not_for_chain', 'species', species, None,
            'another_chain takes mapped_smiles of the additional polymer chain. Do not also set species.'))
    if kind == 'another_allowed_molecule':
        if species not in (None, '', 'oxygen') and not mapped_smiles:
            problems.append(_problem(
                'supplement_species_unknown', 'species', species, 'oxygen, or mapped_smiles of a recorded allowed supply',
                'another_allowed_molecule is one more molecule of a supply recorded when the pool was established. '
                'For the recorded open oxygen supply, set species to oxygen. '
                'A species that was not recorded as an allowed supply cannot be added.'))
        if not species and not mapped_smiles:
            problems.append(_problem(
                'supplement_molecule_missing', 'species', None, 'oxygen, or mapped_smiles of a recorded allowed supply',
                'Say which allowed-supply molecule to add. For the recorded open oxygen supply, set species to oxygen. '
                'Otherwise give mapped_smiles of that recorded allowed-supply molecule, with unused map numbers.'))
        if species and species != 'oxygen':
            problems.append(_problem(
                'supplement_species_unknown', 'species', species, 'oxygen',
                'The only named allowed-supply species this tool accepts is oxygen, and only when an open oxygen supply '
                'was recorded when the pool was established. Any other named species is not a recorded allowed supply.'))
        if mapped_smiles and species == 'oxygen':
            problems.append(_problem(
                'oxygen_must_not_be_drawn', 'mapped_smiles', mapped_smiles, None,
                'Do not draw the extra oxygen molecule. Set species to oxygen to add one more molecule of the recorded open oxygen supply.'))
        if mapped_smiles and species not in (None, ''):
            pass
    if problems:
        return fail(problems)

    if kind == 'another_chain':
        if not isinstance(mapped_smiles, str) or not mapped_smiles.strip():
            return fail([_problem(
                'chain_smiles_missing', 'mapped_smiles', mapped_smiles,
                'the mapped SMILES of one additional polymer chain, with unused map numbers',
                'Give mapped_smiles of the additional polymer chain. It must contain at least one *, '
                'and every map number must be unused in the current pool.')])
        if '.' in mapped_smiles:
            return fail([_problem(
                'chain_not_one_component', 'mapped_smiles', mapped_smiles, 'one connected polymer chain',
                'Another chain is one connected polymer, not several components.')])
        mol = _written_mol(mapped_smiles)
        if mol is None:
            return fail([_problem(
                'chain_smiles_invalid', 'mapped_smiles', mapped_smiles, 'a SMILES that parses',
                'mapped_smiles did not parse as a molecule.')])
        if not _is_polymer_smiles(mapped_smiles):
            return fail([_problem(
                'not_a_polymer_chain', 'mapped_smiles', mapped_smiles,
                'a polymer chain that contains at least one *',
                'Another chain must be a polymer with at least one *. '
                'Lengthening the current chain at an open * is expand_chain, not a supplement. '
                'Another molecule of an allowed supply is another_allowed_molecule.')])
        from disk_backend.src.oxygen_reservoir import MAP_FLOOR
        written_maps = _written_map_numbers(mapped_smiles) or []
        oxygen_ns = sorted({n for n in written_maps if n >= MAP_FLOOR})
        if oxygen_ns:
            return fail([_problem(
                'chain_map_in_oxygen_namespace', 'mapped_smiles', oxygen_ns,
                f'map numbers below {MAP_FLOOR}',
                'These map numbers belong to the recorded open oxygen supply namespace. A chain cannot use them.')])
        occupied = set(_mixture_atom_maps(ledger))
        occupied.update(row['written_star_map'] for row in _open_star_maps(ledger) if row.get('written_star_map'))
        clash = sorted(set(written_maps) & occupied)
        if clash:
            return fail([_problem(
                'added_map_reused', 'mapped_smiles', clash,
                'map numbers not already used in the current pool',
                'These map numbers are already in the current pool: ' + ', '.join(str(n) for n in clash)
                + '. Give the new chain unused map numbers, including the * numbers.')])
        add_problems, built = pool_addition_problems(ledger, [mapped_smiles.strip()], source_id=_supplement_source(ledger))
        if add_problems:
            return fail(add_problems)
        try:
            signature, edge = apply_pool_addition(ledger, [mapped_smiles.strip()], source_id=_supplement_source(ledger))
        except Exception as exc:
            return fail([_problem(
                'chain_supplement_failed', 'mapped_smiles', mapped_smiles,
                'the additional polymer chain added to the current pool',
                'The engine could not add this chain to the current pool: ' + str(exc))])
        return [], {'signature': signature, 'edge': edge}, current_pool(ledger)

    # another_allowed_molecule
    if species == 'oxygen' or (not mapped_smiles and species in (None, '')):
        if species != 'oxygen':
            return fail(problems or [_problem(
                'supplement_molecule_missing', 'species', None, 'oxygen',
                'Say which allowed-supply molecule to add.')])
        o2_problems, applied = apply_recorded_oxygen_supply(ledger)
        if o2_problems:
            return fail(o2_problems)
        return [], applied, current_pool(ledger)

    written = mapped_smiles.strip() if isinstance(mapped_smiles, str) else mapped_smiles
    if not isinstance(written, str) or not written:
        return fail([_problem(
            'supplement_molecule_missing', 'mapped_smiles', mapped_smiles,
            'mapped SMILES of a recorded allowed-supply molecule, with unused map numbers',
            'Give mapped_smiles of the additional allowed-supply molecule.')])
    reasons = []
    if _is_polymer_smiles(written):
        reasons.append(_problem(
            'chain_is_another_chain', 'mapped_smiles', written, 'another_chain',
            'A polymer chain is another_chain, not another_allowed_molecule. '
            'Lengthening the current chain at an open * is expand_chain.'))
    if _looks_like_o2(written):
        reasons.append(_problem(
            'oxygen_must_not_be_drawn', 'mapped_smiles', written, 'species=oxygen',
            'Do not draw the extra oxygen molecule. Set kind to another_allowed_molecule and species to oxygen '
            'to add one more molecule of the recorded open oxygen supply.'))
    reasons.append(_problem(
        'species_not_recorded_allowed_supply', 'mapped_smiles', written,
        'a molecule of a supply recorded as allowed when the pool was established',
        'This species was not recorded as an allowed supply when the pool was established. '
        'Only another polymer chain, or another molecule of a supply that was already recorded as allowed, can be added. '
        'Conditions cannot be changed now. The pool is unchanged.'))
    return fail(reasons)


def _supplement_source(ledger):
    return ((ledger['job'].get('contexts') or [{}])[0].get('id')
            or (ledger['session']['job'].get('contexts') or [{}])[0].get('id')
            or 'polymer')


def replay(ledger, signatures):
    ledger['replay_truncated'] = False
    from search_observer import enumeration_expired
    for signature in signatures:
        added = pool_addition_from_signature(signature)
        if added is not None:
            apply_pool_addition(ledger, added,
                                source_id=(ledger['session']['job'].get('contexts') or [{}])[0].get('id') or 'pool_addition')
            continue
        segment = chain_segment_from_signature(signature)
        if segment is not None:
            problems, _ = apply_chain_segment(ledger, segment['at'], segment['segment_smiles'])
            if problems:
                raise ValueError(problems[0]['message'])
            continue
        supplied = oxygen_supply_from_signature(signature)
        if supplied is not None:
            problems, applied = apply_recorded_oxygen_supply(ledger)
            if problems:
                raise ValueError(problems[0]['message'])
            if applied['edge']['reservoir']['occurrence'] != supplied['occurrence'] or (
                    applied['edge']['reservoir']['oxygen_term'] != supplied['oxygen_term']):
                raise ValueError('A saved open-oxygen supplement does not match the recorded supply.')
            continue
        if enumeration_expired() and _cached_replay_edge(ledger, signature) is None:
            ledger['replay_truncated'] = True
            break
        edge = _find_signature(ledger, signature)
        if edge is None:
            if ledger.get('replay_truncated'):
                break
            raise ValueError('A saved step is no longer a uniquely identifiable legal event')
        _remember_replay_edge(ledger, signature, edge)
        ledger['node_id'] = follow_edge(ledger['session'], ledger['network'], ledger['selector'], ledger['node_id'], edge)
        ledger['edges'].append(edge)
        ledger['saved_signatures'].append(signature)


def mixture_job(base, network, tokens, target_smiles, depth, budget):
    """A small search whose starting mixture is this state, not the original polymer."""
    from copy import deepcopy
    job = {'schema_version': 'mechanism-job-v1', 'mode': 'paths', 'reactants': [], 'contexts': [],
           'target': {'smiles': target_smiles, 'scope': (base.get('target') or {}).get('scope', 'molecule')},
           'constraints': {'via': [], 'ordered': [], 'scope': 'target_dependency'},
           'conditions': deepcopy(base['conditions']),
           'search': {**base['search'], 'depth': depth, 'budget': budget, 'stop_after_paths': 1,
                      'time_budget_seconds': None, 'strategy': 'adaptive'}}
    if base.get('focus'):
        job['focus'] = deepcopy(base['focus'])
    for token in tokens:
        descriptor = network.descriptor(token)
        if token.startswith('C|'):
            job['contexts'].append({'id': 'window', 'snapshot': descriptor['snapshot'],
                                    'provider': descriptor.get('provider')})
            continue
        item = {'smiles': Chem.MolToSmiles(_mol(network, token)), 'count': 1, 'role': 'reactant'}
        if descriptor.get('term'):
            item['oxygen_term'] = descriptor['term']
            item['role'] = 'oxygen'
        job['reactants'].append(item)
    return job


def _edit_shape_issues(changes):
    issues = []
    seen = set()
    for i, edit in enumerate(changes or [], 1):
        pair = edit.get('atom_maps', [])
        if (not isinstance(pair, (list, tuple)) or len(pair) != 2 or
                any(type(site) is not int or site <= 0 for site in pair) or len(set(pair)) != 2):
            issues.append({'code': 'invalid_atom_pair', 'edit_number': i, 'atom_maps': pair})
            continue
        key = tuple(sorted(pair))
        if key in seen:
            issues.append({'code': 'duplicate_atom_pair', 'edit_number': i, 'atom_maps': list(key)})
        seen.add(key)
        before, after = edit.get('before'), edit.get('after')
        if any(type(order) not in (int, float) or not math.isfinite(order) or order < 0
               for order in (before, after)):
            issues.append({'code': 'invalid_bond_order', 'edit_number': i, 'atom_maps': list(key)})
        elif before == after:
            issues.append({'code': 'unchanged_bond_order', 'edit_number': i, 'atom_maps': list(key)})
    return issues


def _mapped_state_issues(network, tokens, wanted):
    """Read the actual visible graph; never infer valence or outside connectivity."""
    sites = {site for pair, _, _ in wanted for site in pair}
    found = set()
    orders = {}
    for token in tokens:
        mol = _mol(network, token)
        found.update(atom.GetAtomMapNum() for atom in mol.GetAtoms() if atom.GetAtomicNum())
        for bond in mol.GetBonds():
            a, b = bond.GetBeginAtom(), bond.GetEndAtom()
            pair = tuple(sorted((a.GetAtomMapNum(), b.GetAtomMapNum())))
            if a.GetAtomicNum() and b.GetAtomicNum() and all(site in sites for site in pair):
                orders[pair] = bond.GetBondTypeAsDouble()
    return [
        ({'code': 'atom_maps_not_in_current_state', 'atom_maps': list(pair), 'unavailable_atom_maps': missing}
         if (missing := [site for site in pair if site not in found])
         else {'code': 'before_order_mismatch', 'atom_maps': list(pair),
               'submitted_before': before, 'actual_before': orders.get(pair, 0.0)})
        for pair, before, _ in wanted if not set(pair) <= found or orders.get(pair, 0.0) != before
    ]


def proposal_reaction_view(network, tokens, proposal):
    """Use the submitted bond sites to identify the reactants, without inventing products."""
    sites = {site for edit in proposal.get('bond_changes') or []
             if isinstance(edit.get('atom_maps'), (list, tuple)) for site in edit['atom_maps']
             if type(site) is int and site > 0}
    before = []
    if sites:
        for token in tokens:
            mol = _mol(network, token)
            if any(atom.GetAtomMapNum() in sites for atom in mol.GetAtoms()):
                before.append(_plain_smiles(mol))
    return {'before': before, 'after': list(proposal.get('products') or [])}


def _continuation_option(identity, edge):
    return {'event_id': identity,
            'required_atom_maps': edge.get('required_maps') or [],
            'materialized_atom_maps': sorted(row['map'] for row in edge.get('expansion_delta') or []),
            'activated_atom_maps': edge.get('activated_atom_maps') or []}


def _continuation_feedback(events, proposal_bonds, proposal):
    """List only legal preparatory transitions when the window cannot react yet."""
    expansions = [(identity, edge) for identity, edge in events.items()
                  if edge.get('event_kind') == 'context_expansion']
    if not expansions:
        return {}
    family = proposal.get('family')
    exact_ids = set()
    if (proposal_bonds and not proposal.get('event_id') and
            proposal.get('photons') in (None, 0) and proposal.get('consumes_oxygen') in (None, False)):
        for (bonds, cause_family, rule_id), identities in getattr(events, 'support_causes', {}).items():
            if bonds == proposal_bonds and (not family or family in (cause_family, rule_id)):
                exact_ids.update(identities)
    targeted = len(exact_ids) == 1
    if targeted:
        expansions = [(identity, edge) for identity, edge in expansions if identity in exact_ids]
    elif len(expansions) != len(events):
        return {}
    # An activation that adds no atoms does not change the structure and is
    # not a continuation option. Only an expansion that materializes atoms is.
    structural = [(identity, edge) for identity, edge in expansions if edge.get('expansion_delta')]
    if not structural:
        return {}
    expansions = structural
    return {'continuation_required': True,
            'continuation_reason': ('exact_edit_needs_window_support' if targeted else 'only_expansion_events'),
            'continuation_options': [
                _continuation_option(identity, edge)
                for identity, edge in sorted(expansions, key=lambda item: item[0])],
            'next_action': ('The edit is not verified. continuation_options lists each event_id and the atom maps it materializes. '
                            + ('The proposed edit has not passed.'
                               if targeted else 'The chemical step has not been checked.'))}


def _bond_edit_feedback(wanted, related):
    if not wanted:
        return {}
    scores = []
    proposed = Counter(wanted)
    for identity, edge in related:
        if edge.get('event_kind') == 'context_expansion':
            continue
        pairs, sites = _overlap(wanted, edge)
        if not sites:
            continue
        actual = Counter(_bond_key(edge))
        missing, extra = actual - proposed, proposed - actual
        scores.append(((pairs, sites, sum((actual & proposed).values()),
                        -sum(missing.values())-sum(extra.values())), identity, missing, extra))
    scores.sort(key=lambda item: item[0], reverse=True)
    if not scores:
        return {}
    best = scores[0][0]
    tied = [item for item in scores if item[0] == best]
    def describe(changes):
        return [{'atom_maps': list(pair), 'before': before, 'after': after}
                for pair, before, after in sorted(changes.elements(), key=str)]
    rows = [{'event_id': identity, 'missing_bond_changes': describe(missing),
             'extra_bond_changes': describe(extra)}
            for _, identity, missing, extra in tied if missing or extra]
    if not rows:
        return {}
    if len(tied) == 1:
        row = rows[0]
        return {'bond_edit_feedback': {'event_id': row['event_id'],
                                       'missing_bond_changes': row['missing_bond_changes'],
                                       'extra_bond_changes': row['extra_bond_changes']}}
    return {'bond_edit_feedback': {
        'tied_event_ids': [row['event_id'] for row in rows],
        'missing_bond_changes': rows[0]['missing_bond_changes'],
        'extra_bond_changes': rows[0]['extra_bond_changes'],
        'events': rows}}


def _matching_rule_skips(events, proposal, wanted_bonds):
    """Rule skips recorded while enumerating, when they apply to this proposal."""
    sites = {site for pair, _, _ in (wanted_bonds or ()) for site in pair}
    family = proposal.get('family') or ''
    photons = proposal.get('photons')
    photo_request = photons not in (None, 0) or 'photo' in family.lower() or 'absorption' in family.lower()
    matched = []
    for row in getattr(events, 'rule_skips', ()) or ():
        row_sites = {site for site in row.get('atom_maps') or [] if site}
        if sites and row_sites and sites.isdisjoint(row_sites):
            continue
        if family and family not in (row.get('family'), row.get('rule_id'), row.get('code')):
            if not (photo_request and str(row.get('code') or '').startswith('photo_')):
                continue
        if not sites and not photo_request:
            continue
        if photons is not None and row.get('photons') is not None and int(photons) != int(row['photons']):
            if not (photo_request and str(row.get('code') or '').startswith('photo_')):
                continue
        matched.append(row)
    return matched


def _window_continuation_ids(events, wanted_bonds, proposal, continuation):
    """Continuation events when this window cannot host the proposed edit yet."""
    if continuation.get('continuation_reason') == 'only_expansion_events':
        return [identity for identity, edge in events.items()
                if edge.get('event_kind') == 'context_expansion' and edge.get('expansion_delta')]
    if proposal.get('photons') not in (None, 0) or proposal.get('consumes_oxygen') not in (None, False):
        return []
    if not wanted_bonds:
        return []
    family = proposal.get('family')
    identities = []
    for (bonds, cause_family, rule_id), found in getattr(events, 'support_causes', {}).items():
        if bonds != wanted_bonds or (family and family not in (cause_family, rule_id)):
            continue
        for identity in found:
            if identity not in identities:
                identities.append(identity)
    # A single exact continuation is already reported as continuation_required.
    if len(identities) < 2:
        return []
    return identities


_AUTO_CAP = 4


def _polymer_view(ledger):
    network = ledger['network']
    node = ledger['session']['nodes'][ledger['node_id']]
    if not hasattr(network, 'context'):
        return None, None
    for token in node['tokens']:
        if str(token).startswith('C|'):
            return token, network.context(token)
    return None, None


def _required_sites(proposal):
    sites = []
    for edit in proposal.get('bond_changes') or []:
        for site in edit.get('atom_maps') or []:
            if type(site) is int and site > 0 and site not in sites:
                sites.append(site)
    for site in proposal.get('atom_maps') or []:
        if type(site) is int and site > 0 and site not in sites:
            sites.append(site)
    return sites


def _explicit_finite(ctx):
    return bool(ctx is not None and (ctx.metadata or {}).get('model') == 'explicit_finite_context')


def _link_neighbors(neighbors, left, right):
    if type(left) is not int or type(right) is not int or left <= 0 or right <= 0 or left == right:
        return
    neighbors.setdefault(left, set()).add(right)
    neighbors.setdefault(right, set()).add(left)


def _same_explicit_atom(ctx, local):
    """True when this explicit-finite local id is still that atom, not a reused map."""
    if local not in ctx.graph:
        return True
    origin = ctx.graph.nodes[local].get('polymer_origin') or {}
    return not origin or origin.get('local_id') == local


def _neighbor_index(ctx):
    neighbors = {}
    for left, right in ctx.graph.edges():
        _link_neighbors(neighbors, left, right)
    if not _explicit_finite(ctx) or ctx.provider is None:
        return neighbors
    seen = set()
    for port in ctx.open_ports.values():
        external = port['external_id']
        if external in seen:
            continue
        seen.add(external)
        spec = ctx.provider.resolve(external)
        if not spec:
            continue
        local = spec['connections'].get(port['id'])
        if _same_explicit_atom(ctx, local):
            _link_neighbors(neighbors, port['anchor_map'], local)
        for left, right in spec['graph'].edges():
            if _same_explicit_atom(ctx, left) and _same_explicit_atom(ctx, right):
                _link_neighbors(neighbors, left, right)
    return neighbors


def _covered_maps(ctx):
    found = set(ctx.graph)
    for mapping in ctx.instances.values():
        for local in mapping:
            if type(local) is int and local > 0:
                found.add(local)
    return found


def _local_to_global(ctx):
    table = {}
    for mapping in ctx.instances.values():
        for local, global_map in mapping.items():
            if type(local) is int and local > 0:
                table[local] = global_map
    return table


def _graph_sites(ctx, proposal):
    table = _local_to_global(ctx)
    present = set(ctx.graph)
    sites = []
    for site in _required_sites(proposal):
        mapped = site if site in present else table.get(site)
        if mapped in present and mapped not in sites:
            sites.append(mapped)
    return sites


def _missing_maps(ctx, proposal, ledger=None):
    required = _required_sites(proposal)
    if not required or ctx is None:
        return set()
    needed = set(required)
    neighbors = _neighbor_index(ctx)
    for site in required:
        needed.update(neighbors.get(site, ()))
    covered = _covered_maps(ctx)
    if ledger is not None:
        covered |= _mixture_atom_maps(ledger)
    return {site for site in needed if site not in covered}


def _shell_anchors(ctx, proposal):
    present = set(ctx.graph)
    shell = set(_graph_sites(ctx, proposal))
    for site in list(shell):
        shell.update(nbr for nbr in ctx.graph.neighbors(site) if nbr in present)
    return shell


def _window_ready(ctx, proposal, ledger=None):
    """Required atoms and their first shell are in the window, with no open port on that shell."""
    if ctx is None:
        return True
    if _missing_maps(ctx, proposal, ledger):
        return False
    shell = _shell_anchors(ctx, proposal)
    return not any(port['anchor_map'] in shell for port in ctx.open_ports.values())


def _ports_touching_step(ctx, proposal):
    """Open ports whose anchor is a required atom, or a neighbor of one."""
    if ctx is None:
        return []
    sites = set(_required_sites(proposal))
    found = []
    for port in ctx.open_ports.values():
        anchor = port['anchor_map']
        if anchor in sites or any(neighbor in sites for neighbor in ctx.graph.neighbors(anchor)):
            found.append(port)
    return found


def _cut_at_port_anchor(ctx, proposal, ledger=None):
    """The shell stops on a port beside this step. An edited port atom stays on the exact-edit path."""
    if ctx is None or _window_ready(ctx, proposal, ledger):
        return False
    sites = set(_required_sites(proposal))
    return any(port['anchor_map'] not in sites for port in _ports_touching_step(ctx, proposal))


def _best_port(ctx, proposal, ledger=None):
    """The continuation whose exterior holds the missing maps, when exactly one does."""
    missing = _missing_maps(ctx, proposal, ledger)
    holders = []
    for port in ctx.open_ports.values():
        spec = ctx.provider.resolve(port['external_id']) if ctx.provider else None
        contained = set(spec['graph'].nodes()) & missing if spec else set()
        if contained:
            holders.append(port)
    if len(holders) == 1:
        return holders[0]
    return None


def _make_port_expansion(ledger, token, port):
    """Materialize one port, one shell. This does not enumerate reactions."""
    edge = ledger['network'].expansion(token, required={port['anchor_map']}, radius=1,
                                      only_external_ids=[port['external_id']])
    if not edge or edge.get('event_kind') != 'context_expansion' or not edge.get('expansion_delta'):
        return None, None
    identity = _digest(edge)
    ledger.setdefault('prepared_continuations', {})[identity] = edge
    return identity, edge


def _commit_expansion(ledger, identity, edge):
    network, session = ledger['network'], ledger['session']
    network.validate_event(edge)
    signature = _exact_signature(edge, identity)
    _remember_replay_edge(ledger, signature, edge)
    ledger['node_id'] = follow_edge(session, network, ledger['selector'], ledger['node_id'], edge)
    ledger['edges'].append(edge)
    ledger['saved_signatures'].append(signature)
    return True


def _port_options(ledger, proposal):
    """Each open port that can be materialized, with the atom maps that expansion adds."""
    token, ctx = _polymer_view(ledger)
    if token is None:
        return []
    options = []
    for port in sorted(ctx.open_ports.values(), key=lambda item: item['id']):
        identity, edge = _make_port_expansion(ledger, token, port)
        if identity:
            options.append(_continuation_option(identity, edge))
    return options


def _with_port_options(ledger, proposal, continuation):
    options = list(continuation.get('continuation_options') or [])
    if options:
        return continuation
    token, ctx = _polymer_view(ledger)
    if token is None or not _missing_maps(ctx, proposal, ledger):
        return continuation
    extra = _port_options(ledger, proposal)
    if not extra:
        return continuation
    return {**continuation, 'continuation_options': extra}


def _translate_proposal(ledger, proposal):
    """Use the map a continuation actually assigned when the proposal still names the original local id."""
    _token, ctx = _polymer_view(ledger)
    if ctx is None:
        return proposal
    present = set(ctx.graph)
    table = _local_to_global(ctx)
    changes = proposal.get('bond_changes')
    if not changes or not table:
        return proposal
    rewritten, changed = [], False
    for edit in changes:
        pair = []
        for site in edit.get('atom_maps') or []:
            if site not in present and site in table:
                pair.append(table[site])
                changed = True
            else:
                pair.append(site)
        rewritten.append({**edit, 'atom_maps': pair})
    if not changed:
        return proposal
    return {**proposal, 'bond_changes': rewritten}


def _count_note(legal, filtered, matched):
    answer = 'yes' if matched else 'no'
    return (f'legal_event_count is {legal}, the number of legal events at this state. '
            f'filtered_event_count is {filtered}, how many remain after the submitted family, photon and oxygen filters. '
            f'A filtered event matches the requested step: {answer}.')


def _insufficient_diagnosis(ledger, proposal, *, searched):
    _token, ctx = _polymer_view(ledger)
    missing = sorted(_missing_maps(ctx, proposal, ledger)) if ctx is not None else []
    blocks = getattr(getattr(ctx, 'provider', None), 'blocks', None)
    present = _mixture_atom_maps(ledger)
    absent = [site for site in _required_sites(proposal) if site not in present] if blocks == {} or ctx is None else []
    if absent:
        # Nothing is held outside a written structure, so an unknown map is simply absent.
        return {'reason_code': 'atom_map_absent', 'validated': False,
                'reason': 'These atom-map numbers are not atoms of the current mixture: ' + ', '.join(map(str, absent)) + '.',
                'message': 'These atom-map numbers are not atoms of the current mixture: ' + ', '.join(map(str, absent)) + '.',
                'absent_atom_maps': absent}
    payload = {'reason_code': 'window_insufficient', 'validated': False, 'continuation_required': False,
               'reason': 'The materialized window does not yet contain every atom this step needs and its first-shell neighbors.',
               'message': 'Required atom maps outside the window: ' + (', '.join(str(site) for site in missing) or '(none listed)') + '.',
               'missing_atom_maps': missing,
               'open_star_maps': sorted({row['written_star_map'] for row in _open_star_maps(ledger)
                                        if row.get('written_star_map')}),
               'detail': {'missing_atom_maps': missing},
               'next_action': ('missing_atom_maps lists atom maps that are not in the current pool. '
                               'If the written chain is too short, call expand_chain and attach a segment at an open *. '
                               'That may be done at any time. It is not a supplement of material. '
                               'Do not submit an event_id. n does not change.')}
    if ctx is not None and ctx.open_ports:
        sites = set(_required_sites(proposal))
        near = set(sites)
        for site in sites:
            if site in ctx.graph:
                near.update(ctx.graph.neighbors(site))
        marks = (ctx.metadata or {}).get('marks') or {}
        beyond = [{'written_map': marks.get(port['id']), 'on_atom_map': port['anchor_map']}
                  for port in ctx.open_ports.values() if port['anchor_map'] in near]
        if beyond:
            payload.update(
                reason='This step needs atoms beyond a * of the written structure. Nothing is written beyond a *.',
                message=('The step needs atoms beyond the * on atom ' + ', '.join(str(row['on_atom_map']) for row in beyond)
                         + '. The open * map numbers next to this step are '
                         + ', '.join(str(row['written_map']) for row in beyond if row.get('written_map'))
                         + '. This is not a chemical step, and it is not a supplement of material. '
                         'Call expand_chain and attach a chain segment at that * '
                         '(at = the written map number of the *). That may be done at any time. n does not change. '
                         'Then write the chemical step again.'),
                marks_next_to_step=beyond,
                next_action=('Call expand_chain to attach a chain segment at the listed *, or write a step that does not need '
                             'atoms beyond a *. Do not submit an event_id. n does not change.'))
            payload['detail']['marks_next_to_step'] = beyond
    if not searched:
        payload.update({'legal_event_count': 0, 'filtered_event_count': 0,
                        'filtered_event_matches_requested_step': False,
                        'event_count_note': ('legal_event_count is 0 and filtered_event_count is 0 because the continuation cap was hit '
                                             'before any rule search. A filtered event matches the requested step: no.')})
    return payload


def _auto_materialize(ledger, proposal):
    """Expand only toward the missing atoms and their first shell. No reaction search."""
    token, ctx = _polymer_view(ledger)
    if token is None or _window_ready(ctx, proposal, ledger):
        return None
    for _step in range(_AUTO_CAP):
        token, ctx = _polymer_view(ledger)
        if ctx is None or _window_ready(ctx, proposal, ledger):
            return None
        port = _best_port(ctx, proposal, ledger)
        if port is None:
            break
        identity, edge = _make_port_expansion(ledger, token, port)
        if edge is None:
            break
        _commit_expansion(ledger, identity, edge)
    token, ctx = _polymer_view(ledger)
    if ctx is not None and _window_ready(ctx, proposal, ledger):
        return None
    return _insufficient_diagnosis(ledger, proposal, searched=False)



def _reason_row(item):
    """One problem row: code, field, actual, expected, message, plus its evidence."""
    code = item.get('reason_code')
    field, actual, expected = 'steps[0]', None, None
    if code == 'mapped_state_mismatch':
        field, actual, expected = 'steps[0].bond_changes', item.get('mapped_edit_issues'), 'atom maps and before orders of the current mixture'
    elif code == 'matching_bond_edits_different_products':
        field, actual, expected = 'steps[0].products', item.get('matching_edit_conflicts'), 'the products of the matching event'
    elif code == 'matching_bond_edits_excluded_by_options':
        field, actual, expected = 'steps[0].family/photons/consumes_oxygen', item.get('matching_edit_conflicts'), 'options that admit the matching event'
    elif code == 'returned_event_does_not_match':
        field, expected = 'steps[0].event_id', 'an event_id from the latest receipt'
    elif code == 'atom_map_absent':
        field, actual, expected = 'steps[0].bond_changes', item.get('absent_atom_maps'), 'atom-map numbers of the current mixture'
    elif code == 'window_insufficient':
        field, actual, expected = 'steps[0].bond_changes', item.get('marks_next_to_step') or item.get('missing_atom_maps'), 'atoms present in the structure'
    elif code in ('continuation_required', 'window_too_small', 'window_support_failed', 'no_matching_rule', 'no_enumerated_event'):
        field = 'steps[0].bond_changes'
    evidence = {k: v for k, v in item.items() if k not in ('reason_code', 'reason', 'message', 'validated')}
    return {'code': code, 'field': field, 'actual': actual, 'expected': expected,
            'message': item.get('message') or item.get('reason') or code, **({'evidence': evidence} if evidence else {})}


def check_step(ledger, proposal):
    """Match one proposal to a legal event and advance the chain when it hits."""
    network, session, node_id = ledger['network'], ledger['session'], ledger['node_id']
    node = session['nodes'][node_id]
    before = species_view(network, node['tokens'])

    def finish(result, after=None):
        return receipt_with_instances(result, before, after, proposal)

    changes = proposal.get('bond_changes')
    products = proposal.get('products')
    facts = {}
    early = []
    bad = []
    if (issues := _edit_shape_issues(changes)):
        early.append({'code': 'invalid_mapped_edits', 'field': 'steps[0].bond_changes', 'actual': issues,
                      'expected': 'distinct mapped bonds whose order changes',
                      'message': 'The submitted edits contain an invalid, duplicate or unchanged mapped bond.'})
    if products:
        from rdkit import rdBase
        with rdBase.BlockLogs():
            parsed_products = [Chem.MolFromSmiles(text) if isinstance(text, str) and text.strip() else None
                               for text in products]
        bad = [i for i, mol in enumerate(parsed_products, 1) if mol is None or not mol.GetNumAtoms()]
        if bad:
            early.append({'code': 'invalid_product_smiles', 'field': 'steps[0].products', 'actual': [products[i - 1] for i in bad],
                          'expected': 'parsable SMILES', 'message': 'One or more submitted product SMILES cannot be parsed.'})
        else:
            from polymer_mechanism_agent.session import target_element_problem
            feed = mixture_job(ledger['job'], network, node['tokens'], products[0], 1, 1)
            problem = target_element_problem(feed, '.'.join(products), facts=facts)
            if problem:
                early.append({'code': 'submitted_products_inventory_mismatch', 'field': 'steps[0].products',
                              'actual': products, 'expected': 'products made only of atoms present in the mixture',
                              'message': problem})
    family = proposal.get('family') or ''
    photons = proposal.get('photons')
    photo_request = photons not in (None, 0) or 'photo' in family.lower() or 'absorption' in family.lower()
    if (ledger['job'].get('conditions') or {}).get('light') == 'dark' and photo_request:
        early.append({'code': 'light_forbidden',
                      'field': 'photons' if photons not in (None, 0) else 'steps[0].family',
                      'actual': {'photons': photons, 'family': family or None, 'light': 'dark'},
                      'expected': 'a thermal step, or a job whose recorded light condition is not dark',
                      'message': 'The recorded light condition is dark, so a photon-absorption or photo-family step is forbidden.'})
    if early:
        first = early[0]
        out = {**facts, 'status': 'rejected', 'validated': False, 'reason_code': first['code'], 'reason': first['message'],
               'reasons': early, 'reaction_view': proposal_reaction_view(network, node['tokens'], proposal)}
        if issues:
            out['mapped_edit_issues'] = issues
        if bad:
            out['invalid_product_indices'] = bad
        return finish(out)
    event_id = proposal.get('event_id')
    if event_id:
        early.append({'code': 'event_id_is_not_a_step', 'field': 'steps[0].event_id', 'actual': event_id,
                      'expected': 'omitted; write the chemical step itself',
                      'message': 'Do not submit an event_id. Write the chemical step yourself with bond_changes and the '
                                 'structures before and after. The verification diamond checks that writing. '
                                 'Lengthening the written chain at an open * is expand_chain. Adding another chain, or another '
                                 'molecule of an allowed supply, is supplement_pool. Neither is a chemical step.'})
    if proposal.get('auto_materialize'):
        early.append({'code': 'auto_materialize_is_not_used', 'field': 'steps[0].auto_materialize', 'actual': True,
                      'expected': 'omitted',
                      'message': 'Verification does not extend the chain and does not add material. If the written chain is too '
                                 'short, call expand_chain at any time. If another chain or another allowed-supply molecule is '
                                 'needed, call supplement_pool. Neither is a chemical step, and n does not change.'})
    if not changes and not products:
        early.append({'code': 'step_not_written', 'field': 'steps[0]', 'actual': proposal,
                      'expected': 'bond_changes and the structures before and after this chemical step',
                      'message': 'Write the chemical step yourself. Give bond_changes, and the structures before and after. '
                                 'Do not submit an event_id.'})
    if early:
        first = early[0]
        out = {**facts, 'status': 'rejected', 'validated': False, 'reason_code': first['code'], 'reason': first['message'],
               'reasons': early, 'reaction_view': proposal_reaction_view(network, node['tokens'], proposal)}
        if issues:
            out['mapped_edit_issues'] = issues
        if bad:
            out['invalid_product_indices'] = bad
        return finish(out)
    if changes:
        proposal = _translate_proposal(ledger, proposal)
        changes = proposal.get('bond_changes')
    supply = supply_edge(ledger['job'], network, node['tokens'])
    supply_id = _digest(supply) if supply else None
    focus_maps = []
    for edit in changes or []:
        focus_maps.extend(site for site in edit.get('atom_maps') or [] if type(site) is int and site > 0)
    for site in proposal.get('atom_maps') or []:
        if type(site) is int and site > 0:
            focus_maps.append(site)
    prepared = (ledger.get('prepared_continuations') or {}).get(event_id) if event_id and not changes and not products else None
    cached = _cached_events_for(ledger, event_id)
    if prepared is not None:
        events = {event_id: prepared}
    elif event_id and event_id == supply_id:
        events = {supply_id: supply}
    elif cached is not None and (event_id or not focus_maps):
        events = cached
    else:
        # Bond edits keep every family at that site so a wrong family and a
        # required continuation stay visible. atom_maps alone may also name a family.
        events = _events_for(ledger, focus_atom_maps=focus_maps or None,
                             family=None if changes else proposal.get('family'))
    wanted_bonds = _proposal_key(changes) if changes else None
    # A site list that contains neither this family nor these edits cannot
    # explain a rejection. Nearby suggestions then come from events that touch
    # any focused atom. An unfocused sweep of every other species is not used:
    # on a large mixture it spends the whole time budget and still returns nothing.
    if (focus_maps and _focused_events_miss_proposal(events, proposal, wanted_bonds)
            and not getattr(events, 'enumeration_truncated', False)):
        events = _merge_event_sets([events, _events_touching_any(ledger, focus_maps)])
    budget_note = _truncation_receipt(events)

    wanted_products = tuple(sorted(map(_plain_smiles, parsed_products))) if products else None
    family = proposal.get('family')
    photons = proposal.get('photons')
    oxygen = proposal.get('consumes_oxygen')

    def option_mismatches(edge):
        options = {}
        if family and family not in (edge.get('family'), edge.get('rule_id')):
            options['family'] = {'submitted': family, 'actual': edge.get('family'), 'rule_id': edge.get('rule_id')}
        if photons is not None and (actual := int(edge.get('photons') or 0)) != int(photons):
            options['photons'] = {'submitted': photons, 'actual': actual}
        if oxygen is not None and (actual := bool(_step_consumes_dioxygen(edge, network))) != bool(oxygen):
            options['consumes_oxygen'] = {'submitted': oxygen, 'actual': actual}
        return options

    def matches_products(edge):
        if wanted_products is None or wanted_products == _product_key(network, edge):
            return True
        after = Counter(node['tokens']) - Counter(edge['reactant_tokens'])
        after.update(edge['product_tokens'])
        mixture = tuple(sorted(_plain_smiles(_mol(network, token)) for token in after.elements()))
        return wanted_products == mixture

    def fits_filters(edge):
        return ((not family or family in (edge.get('family'), edge.get('rule_id'))) and
                (photons is None or int(edge.get('photons') or 0) == int(photons)) and
                (oxygen is None or bool(_step_consumes_dioxygen(edge, network)) == bool(oxygen)))

    filtered = [(identity, edge) for identity, edge in events.items() if fits_filters(edge)]
    matches = []
    for identity, edge in filtered:
        if edge.get('event_kind') in ('context_expansion', OXYGEN_SUPPLY, 'reactant_pool_addition', CHAIN_SEGMENT):
            continue  # Supply, a chain supplement, or a representation change is not a chemical step.
        if wanted_bonds is not None and _bond_key(edge) != wanted_bonds:
            continue
        if not matches_products(edge):
            continue
        matches.append((identity, edge))

    def order(item):
        identity, edge = item
        pair_overlap, atom_overlap = _overlap(wanted_bonds, edge)
        return -pair_overlap, -atom_overlap, edge.get('family') or '', identity

    # Two rules can record the same mapped bond changes and the same products.
    # That is one chemical step, not a choice the model has to make.
    same_net_families = []
    if len(matches) > 1:
        def net(edge):
            bonds = tuple((pair, float(before) if before is not None else None,
                           float(after) if after is not None else None)
                          for pair, before, after in _bond_key(edge))
            return bonds, tuple(edge.get('product_tokens') or ())
        if len({net(edge) for _, edge in matches}) == 1:
            same_net_families = sorted({edge.get('family') for _, edge in matches if edge.get('family')})
            matches = [sorted(matches, key=order)[0]]

    if len(matches) != 1:
        facts = {**facts, 'legal_event_count': len(events), 'filtered_event_count': len(filtered),
                 'families': dict(Counter(edge.get('family') for edge in events.values())),
                 'state_id': proposal.get('state_id') or 'current',
                 'reaction_view': proposal_reaction_view(network, node['tokens'], proposal)}
        bond_match = bool(wanted_bonds) and any(
            edge.get('event_kind') != 'context_expansion' and _bond_key(edge) == wanted_bonds
            for _, edge in filtered)
        facts['filtered_event_matches_requested_step'] = bond_match
        facts['event_count_note'] = _count_note(len(events), len(filtered), bond_match)
        if supply:
            facts['available_oxygen_supply']={'event_id':supply_id, **supply['reservoir']}
        if matches:
            return finish({**facts, 'status': 'ambiguous',
                    'reason': 'More than one legal event matches. Choose the mapped bond_changes or one returned event_id.',
                    'matching_event_count': len(matches),
                    'matching_legal_events': [describe_event(network, edge, identity)
                                              for identity, edge in sorted(matches, key=order)[:12]]})
        # No fallback to unrelated families, photon/O2 channels or sites.
        relevant = [(identity, edge) for identity, edge in filtered
                    if _overlap(wanted_bonds, edge)[1] or family or
                    (wanted_products and set(wanted_products) & set(_product_key(network, edge)))]
        continuation = {}
        mapped_issues = _mapped_state_issues(network, node['tokens'], wanted_bonds) if wanted_bonds else []
        # Every reason that applies is collected; the first one, in the order
        # below, is the primary reason_code.
        found = []
        def note(item):
            if item and all(item.get('reason_code') != seen.get('reason_code') for seen in found):
                found.append(item)
        if continuation.get('continuation_reason') == 'exact_edit_needs_window_support':
            _token, ctx = _polymer_view(ledger)
            if ctx is not None and _explicit_finite(ctx) and not _window_ready(ctx, proposal, ledger):
                note(_insufficient_diagnosis(ledger, proposal, searched=True))
            else:
                note({'reason_code': 'continuation_required',
                      'reason': 'These exact proposed edits require the listed real continuation before verification.'})
        else:
            # An exact bond-edit match under other options is usable evidence,
            # but is never permission to change the user's requested conditions.
            exact = [(identity, edge) for identity, edge in events.items()
                     if edge.get('event_kind') != 'context_expansion'
                     and (identity == event_id if event_id else wanted_bonds is not None)
                     and (wanted_bonds is None or _bond_key(edge) == wanted_bonds)]
            examples = []
            if exact:
                has_product_conflict = False
                for identity, edge in sorted(exact, key=order):
                    differences = option_mismatches(edge)
                    if not differences and not matches_products(edge):
                        has_product_conflict = True
                        differences['products'] = {'submitted': list(wanted_products),
                                                   'actual_event_products': list(_product_key(network, edge))}
                    if differences and len(examples) < 6:
                        examples.append({'event_id': identity, 'mismatches': differences})
                if examples:
                    note({'reason_code': ('matching_bond_edits_different_products' if has_product_conflict
                                          else 'matching_bond_edits_excluded_by_options'),
                          'reason': ('Enumerated events have those mapped edits, but the supplied products do not match.'
                                     if has_product_conflict else
                                     'Enumerated events have those mapped edits, but supplied options exclude them.'),
                          'matching_edit_count': len(exact), 'matching_edit_conflicts': examples})
            if mapped_issues:
                _token, ctx = _polymer_view(ledger)
                missing = _missing_maps(ctx, proposal, ledger) if ctx is not None else set()
                # A map that is simply wrong stays a mismatch. A map that still
                # lives in an unmaterialized explicit block is a short window.
                if missing and _explicit_finite(ctx):
                    note(_insufficient_diagnosis(ledger, proposal, searched=True))
                else:
                    if not found:
                        # Generic window expansions are not a remedy for an incorrect map or bond order.
                        continuation = {}
                    note({'reason_code': 'mapped_state_mismatch', 'validated': False,
                          'reason': 'The submitted atom maps or before bond order do not match the current mapped graph.',
                          'mapped_edit_issues': mapped_issues})
            if event_id and not examples:
                note({'reason_code': 'returned_event_does_not_match',
                      'reason': 'No current event matches the selected event identifier and supplied proposal.'})
        if wanted_bonds:
            blocked = [row for row in getattr(events, 'window_failures', ())
                       if _proposal_key(row['bond_changes']) == wanted_bonds
                       and (not family or family in (row['family'], row['rule_id']))
                       and (photons is None or row['photons'] == photons)
                       and (oxygen is None or row['consumes_oxygen'] == oxygen)]
            if blocked and not found:
                continuation = {}
                return finish({**facts, **budget_note, 'status': 'deferred', 'reason_code': 'window_support_failed',
                        'reason': 'The requested mapped edits were generated, but the engine could not reconstruct their polymer window.',
                        'window_failures': blocked[:4], 'nearby_legal_events': [],
                        'reasons': [_reason_row({'reason_code': 'window_support_failed',
                                                 'reason': 'The requested mapped edits were generated, but the engine could not reconstruct their polymer window.',
                                                 'window_failures': blocked[:4]})],
                        'next_action': 'Report the recorded reconstruction failure. Do not change these edits or repeat the same verification unchanged.'})
            if blocked:
                note({'reason_code': 'window_support_failed', 'window_failures': blocked[:4],
                      'reason': 'The requested mapped edits were generated, but the engine could not reconstruct their polymer window.'})
        skipped = _matching_rule_skips(events, proposal, wanted_bonds)
        for skip in skipped[:8]:
            note({'reason_code': skip['code'], 'reason': skip.get('message') or skip['code'],
                  'message': skip.get('message') or 'A reaction rule skipped this event.',
                  'detail': {'rule_skips': [s for s in skipped[:8] if s['code'] == skip['code']]}})
        continuation_ids = _window_continuation_ids(events, wanted_bonds, proposal, continuation)
        _token, ctx = _polymer_view(ledger)
        only_expansions = bool(events) and all(
            edge.get('event_kind') == 'context_expansion' for edge in events.values())
        # window_too_small was the receipt for this same short window, including
        # when every focused event was an activation that adds nothing.
        if (ctx is not None and _explicit_finite(ctx) and not _window_ready(ctx, proposal, ledger)
                and (continuation_ids or only_expansions)):
            note(_insufficient_diagnosis(ledger, proposal, searched=True))
        elif continuation_ids:
            note({'reason_code': 'window_too_small',
                  'reason': 'The current window cannot host this event yet.',
                  'message': 'The current window cannot host this event yet.',
                  'detail': {'continuation_event_ids': continuation_ids}})
        if wanted_bonds:
            drops = dropped_event_errors(ledger['network'], wanted_bonds)
            if drops:
                for drop in drops[:8]:
                    note({'reason_code': 'state_policy', 'reason': drop['reason'], 'message': drop['reason'],
                          'deferred_candidates': drops[:8], 'detail': {}})
            elif not found and ctx is not None and _explicit_finite(ctx) and _window_ready(ctx, proposal, ledger):
                note({'reason_code': 'no_matching_rule',
                      'reason': 'Every atom this step needs, and its first-shell neighbors, is present, and no built-in or added rule produces these bond changes.',
                      'message': 'No built-in or added rule produces these bond changes. Every atom the step needs is present.',
                      'detail': {}})
            elif _cut_at_port_anchor(ctx, proposal, ledger):
                note(_insufficient_diagnosis(ledger, proposal, searched=True))
            elif ctx is not None and _explicit_finite(ctx) and _missing_maps(ctx, proposal, ledger):
                note(_insufficient_diagnosis(ledger, proposal, searched=True))
        if not found:
            note({'reason_code': 'no_enumerated_event',
                  'reason': 'No enumerated event has those bond changes or products',
                  'message': 'No enumerated event has those bond changes or products.',
                  'detail': {}})
        recorded = recorded_oxygen_ozone_notes(ledger, proposal)
        lead = [item for item in recorded if item['reason_code'] in ('oxygen_term_unassigned', 'oxygen_supply_missing', 'oxygen_supply_not_in_mixture', 'ozone_not_lewis')]
        rest = [item for item in recorded if item not in lead]
        if lead:
            found[0:0] = lead
        found.extend(rest)
        diagnosis = {**found[0], 'reasons': [_reason_row(item) for item in found]}
        return finish({**facts, **budget_note, **continuation, **_bond_edit_feedback(wanted_bonds, relevant),
                **diagnosis, 'status': 'rejected',
                'nearby_legal_events': []})

    identity, edge = matches[0]
    if edge.get('event_kind') in ('context_expansion', OXYGEN_SUPPLY, 'reactant_pool_addition', CHAIN_SEGMENT):
        return finish({**facts, 'status': 'rejected', 'validated': False,
                       'reason_code': 'not_a_chemical_step',
                       'reason': 'This is not a chemical step. Lengthening the written chain at an open * is expand_chain and '
                                 'may be done at any time. Adding another chain or another allowed-supply molecule is '
                                 'supplement_pool. n does not change.',
                       'reasons': [{'code': 'not_a_chemical_step', 'field': 'steps[0]',
                                    'actual': edge.get('event_kind'),
                                    'expected': 'a chemical step written with bond_changes and the structures before and after',
                                    'message': 'Verification does not expand the chain, add material, or change the representation. '
                                               'Use expand_chain or supplement_pool. n does not change.'}]})
    # Validate the exact mapped atom and charge inventory, not the model's proposed products.
    ambient = edge.get('event_kind') == OXYGEN_SUPPLY
    if not ambient:
        network.validate_event(edge)
    signature = _exact_signature(edge, identity)
    _remember_replay_edge(ledger, signature, edge)
    child = follow_edge(session, network, ledger['selector'], node_id, edge)
    ledger['node_id'] = child
    ledger['edges'].append(edge)
    ledger['saved_signatures'].append(signature)
    representation = edge.get('event_kind') == 'context_expansion'
    chemical = not (representation or ambient) and (bool(edge.get('physical_edits'))
                                        or edge.get('event_kind') == 'chemical_reaction')
    # Accepting a step never records a pathway and never judges the task complete.
    # The model decides whether the original question is answered, then calls the
    # tool that outputs the verified stepwise figure.
    reaction_view = verified_reaction_view(network, edge, job=ledger['job'], prior_edges=ledger['edges'][:-1])
    record=describe_event(network, edge, identity)
    if ambient:
        record['reservoir']=edge['reservoir']
    if same_net_families:
        record = {**record, 'also_recorded_as': same_net_families}
    after = species_view(network, session['nodes'][child]['tokens'])
    return finish({**facts, 'status': 'accepted', 'event': record,
            'legal_event_count': len(events), 'filtered_event_count': len(filtered),
            'filtered_event_matches_requested_step': True,
            'event_count_note': _count_note(len(events), len(filtered), True),
            'available_oxygen_supply': available_oxygen_supply(ledger),
            'step_kind': 'supply' if ambient else 'representation' if representation else 'chemical' if chemical else 'electronic',
            'chemical_step': chemical, 'reaction_view': reaction_view,
            'signature': signature,
            'state': after,
            'photons': session['nodes'][child]['photons'],
            'steps': session['nodes'][child]['depth']}, after=after)


def run_gap(ledger, target_smiles, depth, budget):
    """Search only from the current mixture toward one target, then verify each step."""
    from mechanism_api import run_task
    from .provider import emit
    node = ledger['session']['nodes'][ledger['node_id']]
    if ledger['job']['conditions'].get('oxygen_reservoir'):
        return {'status': 'deferred', 'reason': 'gap_requires_open_source_replay',
                'state': species_view(ledger['network'], node['tokens']),
                'next_action': 'Use focused candidate inspection or verify_step on the current exact state. The gap projection cannot preserve an open oxygen source ledger.'}
    smiles = target_smiles or (ledger['job'].get('target') or {}).get('smiles')
    if not smiles:
        raise ValueError('A gap search needs target_smiles or a task target')
    depth = 4 if depth is None else int(depth)
    budget = 40 if budget is None else int(budget)
    if depth < 1 or budget < 1:
        raise ValueError('Gap depth and budget must be positive')
    gap = mixture_job(ledger['job'], ledger['network'], node['tokens'], smiles, depth, budget)
    from polymer_mechanism_agent.session import target_element_problem
    facts = {}
    problem = target_element_problem(gap, facts=facts)
    if problem:
        return {**facts, 'status': 'rejected', 'validated': False, 'reason': problem}
    def progress(info):
        emit('search_progress', **{key: info.get(key) for key in
             ('elapsed_seconds', 'expanded', 'candidate_paths', 'depth', 'stop_reason')})

    found = run_task(gap, progress_callback=progress, stop_requested=_model_stop_requested)
    if found.get('stop_reason') == 'user_stopped' or _model_stop_requested():
        return {**facts, 'status': 'interrupted', 'stop_reason': 'user_stopped',
                'expanded': found.get('expanded'), 'applied_steps': [], 'signatures': []}
    applied, pending = [], []
    path = (found.get('paths') or [None])[0]
    if path:
        for index, step in enumerate(path['steps']):
            signature = signature_text(step)
            edge = _find_signature(ledger, signature)
            if edge is None:
                if ledger.get('replay_truncated'):
                    from search_observer import truncation_note
                    facts['truncated'] = True
                    facts['truncation_note'] = truncation_note()
                pending.extend(remaining.get('family') for remaining in path['steps'][index:])
                break
            saved = _exact_signature(edge)
            _remember_replay_edge(ledger, saved, edge)
            ledger['node_id'] = follow_edge(ledger['session'], ledger['network'], ledger['selector'],
                                            ledger['node_id'], edge)
            ledger['edges'].append(edge)
            ledger['saved_signatures'].append(saved)
            applied.append({'signature': saved, **describe_event(ledger['network'], edge),
                            'chemical_step': edge.get('event_kind') not in (OXYGEN_SUPPLY, 'context_expansion')
                            and bool(edge.get('physical_edits') or edge.get('event_kind') == 'chemical_reaction'),
                            'reaction_view': verified_reaction_view(ledger['network'], edge, job=ledger['job'], prior_edges=ledger['edges'][:-1])})
    final_node = ledger['session']['nodes'][ledger['node_id']]
    gap_reached = bool(applied and not pending and
                       any(ledger['selector'].matches(token, gap['target']) for token in final_node['tokens']))
    reached = bool(applied and any(candidate.get('node_id') == ledger['node_id']
                                   for candidate in ledger['session']['paths']))
    result = publish_chain(ledger['network'], ledger['initial_session'], ledger['edges']) if reached else None
    status = 'hit' if gap_reached else 'partial' if applied else 'unreplayed' if path else 'no_hit'
    receipt = {**facts, 'status': status, 'stop_reason': found.get('stop_reason'),
               'expanded': found.get('expanded'), 'applied_steps': applied,
               'unapplied_families': pending, 'gap_target_reached': gap_reached,
               'target_reached': reached, 'result': result,
               'state': species_view(ledger['network'], final_node['tokens']),
               'signatures': [step['signature'] for step in applied]}
    from .mechanism_submission import unstored_search_note
    note = unstored_search_note(found.get('path_storage_trace'), stored=bool(found.get('paths')),
                                start_matches=found.get('target_already_present'))
    return {**receipt, **note} if note else receipt


_CONDITION_VARIANTS = (
    ('enable_ionic', 'enable_ionic', lambda c: not c.get('enable_ionic'), True),
    ('gas_phase_pyrolysis', 'gas_phase_pyrolysis', lambda c: c.get('gas_phase_pyrolysis') is not True, True),
)


def condition_reasons(job, signatures, proposal):
    """Which task condition, if changed, would let a rule produce exactly this step.

    The step is checked again on the same verified prefix under each changed
    condition. Nothing is changed in the task; the receipt only reports it.
    """
    from copy import deepcopy
    rows = []
    conditions = job.get('conditions') or {}
    for key, field, applies, value in _CONDITION_VARIANTS:
        if not applies(conditions):
            continue
        variant = deepcopy(job)
        variant.setdefault('conditions', {})[key] = value
        try:
            ledger = open_ledger(variant)
            replay(ledger, list(signatures or ()))
            if ledger.get('replay_truncated'):
                continue
            outcome = check_step(ledger, {k: v for k, v in proposal.items() if k not in ('resonance_form',)})
        except Exception:
            continue
        if outcome.get('status') == 'accepted':
            event = outcome.get('event') or {}
            family = event.get('family') or event.get('rule_id')
            rows.append({'code': 'excluded_by_task_conditions', 'field': 'conditions.' + field,
                         'actual': conditions.get(key, False if key == 'enable_ionic' else None), 'expected': value,
                         'message': (f'A rule{" (" + str(family) + ")" if family else ""} produces exactly these bond changes '
                                     f'when {field} is {str(value).lower()}; this task has {field}='
                                     f'{str(conditions.get(key, False if key == "enable_ionic" else None)).lower()}. '
                                     'The recorded conditions are unchanged. This receipt does not ask for a separate task.')})
    if conditions.get('light') == 'dark':
        variant = deepcopy(job)
        variant.setdefault('conditions', {}).pop('light', None)
        try:
            ledger = open_ledger(variant)
            replay(ledger, list(signatures or ()))
            if not ledger.get('replay_truncated'):
                outcome = check_step(ledger, {k: v for k, v in proposal.items() if k not in ('resonance_form',)})
                if outcome.get('status') == 'accepted':
                    event = outcome.get('event') or {}
                    family = event.get('family') or event.get('rule_id')
                    rows.append({'code': 'excluded_by_task_conditions', 'field': 'light',
                                 'actual': 'dark', 'expected': 'not dark',
                                 'message': (f'A rule{" (" + str(family) + ")" if family else ""} produces exactly these bond changes '
                                             'when the recorded light condition is not dark; this task has light=dark. '
                                             'The recorded conditions are unchanged. This receipt does not ask for a separate task.')})
        except Exception:
            pass
    return rows
