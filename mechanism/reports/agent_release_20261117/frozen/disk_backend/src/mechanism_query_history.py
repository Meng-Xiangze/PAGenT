"""Formation-order semantics for mapped intermediate queries.

The event which makes a species *available* to a selector can be later than
the bond/electron event which formed it: correlated fragments are released
and assigned electronic states separately.  This module records both times.
It does not remove, reorder or otherwise alter any event in a replayed path.
An event index is an ordering label, not a physical time or a PES result.
"""
from collections import Counter, defaultdict
import json

from rdkit import Chem

from .chemical_state import canonical_key
from .mechanism_dependency import (_initial_features, _matched_details, _mol,
                                  _query, query_pending_reasons)


_REPRESENTATION_EVENTS = frozenset((
    'photon_absorption', 'electronic_transition', 'energy_transfer',
    'fragment_separation', 'context_expansion',
))


def _spec_key(spec):
    return json.dumps(spec, sort_keys=True, separators=(',', ':'), ensure_ascii=True)


def _new_tokens(edge, spec):
    """Tokens eligible for availability; an O2 term has its own state birth."""
    kind = edge.get('event_kind')
    if edge.get('physical_event') is False or kind == 'context_expansion':
        return []
    if kind in ('photon_absorption', 'electronic_transition', 'energy_transfer'):
        if edge.get('family') != 'product electronic relaxation' and not spec.get('term'):
            return []
    return list((Counter(edge.get('product_tokens', ())) -
                 Counter(edge.get('reactant_tokens', ()))).elements())


class _Tracer:
    def __init__(self, network, steps):
        self.network = network
        self.steps = steps
        self.producers = defaultdict(list)
        self.mols = {}
        self.maps = {}
        self.matches = {}
        self.features = {}
        self.writes = {}
        for index, edge in enumerate(steps):
            for token in set(edge.get('product_tokens', ())) - set(edge.get('reactant_tokens', ())):
                self.producers[token].append(index)

    def mol(self, token):
        if token not in self.mols:
            self.mols[token] = _mol(self.network, token)
        return self.mols[token]

    def atom_maps(self, token):
        if token not in self.maps:
            self.maps[token] = frozenset(a.GetAtomMapNum() for a in self.mol(token).GetAtoms()
                                         if a.GetAtomicNum() and a.GetAtomMapNum())
        return self.maps[token]

    def raw_match(self, token, spec, target_maps):
        """Match underlying mapped graphs, including not-yet-assigned E states.

        Correlated E graphs may contain several disconnected products.  An
        exact molecule query applies to the relevant component, not the whole
        correlated ensemble.  This only traces representation ancestry; it
        never makes that E token an available ordinary species.
        """
        key = (token, _spec_key(spec), tuple(sorted(target_maps)))
        if key in self.matches:
            return self.matches[key]
        mol = self.mol(token)
        scope = spec.get('scope', 'fragment' if 'smarts' in spec else 'molecule')
        wanted = frozenset(target_maps)
        result = False
        if 'smiles' in spec and scope == 'molecule':
            for frag in Chem.GetMolFrags(mol, asMols=True, sanitizeFrags=False):
                atoms = list(frag.GetAtoms())
                if any(not a.GetAtomicNum() for a in atoms):
                    continue
                if frozenset(a.GetAtomMapNum() for a in atoms) != wanted:
                    continue
                try:
                    result = canonical_key(frag)['key'] == canonical_key(spec['smiles'])['key']
                except (ValueError, RuntimeError):
                    result = False
                if result:
                    break
        else:
            query = _query(spec)
            for match in mol.GetSubstructMatches(query, uniquify=True, useChirality=True,
                                                 maxMatches=4096):
                if any(not mol.GetAtomWithIdx(i).GetAtomicNum() for i in match):
                    continue
                mapped = frozenset(mol.GetAtomWithIdx(i).GetAtomMapNum() for i in match)
                if scope == 'molecule':
                    parts = Chem.GetMolFrags(mol, asMols=False, sanitizeFrags=False)
                    part = next((set(p) for p in parts if set(match) <= set(p)), set())
                    if any(not mol.GetAtomWithIdx(i).GetAtomicNum() for i in part):
                        continue
                    if any(mol.GetAtomWithIdx(i).GetSymbol() != 'H' and i not in match for i in part):
                        continue
                    mapped = frozenset(mol.GetAtomWithIdx(i).GetAtomMapNum() for i in part)
                if mapped == wanted:
                    result = True
                    break
        self.matches[key] = result
        return result

    def query_features(self, token, spec, maps):
        key = (token, _spec_key(spec), tuple(sorted(maps)))
        if key not in self.features:
            details, truncated = _matched_details(self.network, token, spec)
            features, pending = set(), []
            for candidate, ordered in details:
                if frozenset(candidate) == frozenset(maps):
                    part, reasons = _initial_features(self.network, token, spec, candidate, ordered)
                    features.update(part)
                    pending.extend(reasons)
            if truncated:
                pending.append('query substructure enumeration reached its match limit')
            if not features:
                pending.append('query features for the mapped match are unavailable')
            self.features[key] = features, list(dict.fromkeys(pending))
        return self.features[key]

    def physical_writes(self, index):
        if index in self.writes:
            return self.writes[index]
        edge = self.steps[index]
        if edge.get('physical_event') is False or edge.get('event_kind') in _REPRESENTATION_EVENTS:
            self.writes[index] = set()
            return set()
        source_maps = edge.get('source_atom_maps', ())
        result = set()
        for edit in edge.get('physical_edits', ()):
            x, y = (source_maps[i] for i in edit['atoms'])
            if x and y:
                result.add(('bond', *sorted((x, y))))
                result.update((('adj', x), ('adj', y)))
        for field, name in (('charge_edits', 'charge'), ('radical_edits', 'radical')):
            if field == 'charge_edits' and edge.get('charge_edit_semantics') == 'neutral_CO_Lewis_reencoding':
                continue
            for edit in edge.get(field, ()):
                mapping = edit.get('map')
                index_value = edit.get('atom', edit.get('source_index'))
                if not mapping and index_value is not None:
                    mapping = source_maps[index_value]
                if mapping:
                    result.add((name, mapping))
        self.writes[index] = result
        return result

    def representation_ancestor_match(self, token, spec, maps, before):
        """See through an uninterrupted sequence of state-only redraws.

        In particular, excitation can draw an existing C=O as C--O.  When
        later cleavage restores the C=O drawing, a substructure which was
        already present before absorption did not thereby form again merely
        because the same carbon also lost a different bond.
        """
        wanted = frozenset(maps)
        current, cursor = token, before
        while True:
            if self.raw_match(current, spec, wanted):
                return current, cursor
            index = next((i for i in reversed(self.producers.get(current, ())) if i <= cursor), None)
            if index is None:
                return None
            edge = self.steps[index]
            if edge.get('physical_event') is not False and edge.get('event_kind') not in _REPRESENTATION_EVENTS:
                return None
            ancestors = [t for t in edge.get('reactant_tokens', ()) if wanted <= self.atom_maps(t)]
            if not ancestors:
                return None
            current, cursor = ancestors[0], index - 1

    def birth(self, token, spec, maps, before):
        """Return the last physical creation of this particular mapped match.

        The supplied match is known to be available at ``before``.  Follow
        graph identities through nonchemical events until a relevant physical
        edit creates the match or until the match is seen in the initial input.
        """
        wanted = frozenset(maps)
        features, pending = self.query_features(token, spec, maps)
        if not features:
            return None, 'pending', pending
        current, cursor = token, before
        while True:
            candidates = self.producers.get(current, ())
            index = next((i for i in reversed(candidates) if i <= cursor), None)
            if index is None:
                return None, 'initial', pending
            edge = self.steps[index]
            ancestors = [t for t in edge.get('reactant_tokens', ()) if wanted <= self.atom_maps(t)]
            if spec.get('term'):
                same_term = [t for t in ancestors if self.network.descriptor(t).get('term') == spec['term']]
                if same_term:
                    current, cursor = same_term[0], index - 1
                    continue
                descriptor = self.network.descriptor(current)
                if (descriptor.get('term') == spec['term'] and
                        (edge.get('event_kind') in ('energy_transfer', 'electronic_transition') or
                         bool(features & self.physical_writes(index)))):
                    return index, 'formed', pending
            else:
                raw = [t for t in ancestors if self.raw_match(t, spec, wanted)]
                if raw:
                    current, cursor = raw[0], index - 1
                    continue
                if features & self.physical_writes(index):
                    for ancestor in ancestors:
                        redraw = self.representation_ancestor_match(ancestor, spec, wanted, index - 1)
                        if redraw is not None:
                            current, cursor = redraw
                            break
                    else:
                        return index, 'formed', pending
                    continue
            # A representation-only step may temporarily redraw radicals or
            # reveal a context.  Neither is a new chemical formation.
            if ancestors:
                current, cursor = ancestors[0], index - 1
                continue
            return None, 'pending', list(dict.fromkeys(pending + [
                'mapped match has no traceable physical birth across a representation change']))


def evaluate_constraint_history(network, steps, constraints, selector, *, analysis=None,
                                target_token=None, target_spec=None):
    """Evaluate distinct, strictly ordered physical formations of queries.

    Occurrences retain the event at which an ordinary token became available
    as well as the atom-mapped physical birth.  Without a target this evaluates
    the appearance prefix for scheduling; with a target all intermediate
    births must precede the selected target match's birth.  ``analysis`` uses
    the existing per-match mapped local target-dependency schema.  Pending
    dependency predicates are conservatively rejected.
    """
    via = constraints.get('via', ())
    ordered = constraints.get('ordered', ())
    if not via and not ordered:
        return {'progress': [0, 0], 'history': [], 'satisfied': True, 'pending_reasons': []}
    if (target_token is None) != (target_spec is None):
        raise ValueError('target_token and target_spec must be supplied together')
    dependency = (target_token is not None and constraints.get('scope', 'target_dependency') == 'target_dependency')
    tracer = _Tracer(network, steps)
    pending = []
    if dependency:
        if analysis is None:
            pending.append('target-dependency constraints require a per-match dependency analysis')
        elif analysis.get('status') != 'complete':
            pending.extend(analysis.get('pending_reasons') or ['target-dependency analysis is pending'])
        for spec in list(via) + list(ordered) + [target_spec]:
            pending.extend(query_pending_reasons(spec))
    relevant_events = set(analysis.get('event_indices', ())) if dependency and analysis else set()
    groups = {'via': [], 'ordered': []}
    for group_name, specs in (('via', via), ('ordered', ordered)):
        for spec_index, spec in enumerate(specs):
            occurrences, seen = [], set()
            for index, edge in enumerate(steps):
                if dependency and index not in relevant_events:
                    continue
                relevant = set(analysis.get('event_atom_maps', {}).get(str(index), ())) if dependency and analysis else set()
                for token in _new_tokens(edge, spec):
                    for maps in selector.new_match_sets(token, spec, edge):
                        if dependency and not (relevant & set(maps)):
                            continue
                        birth, status, reasons = tracer.birth(token, spec, maps, index)
                        item = {'availability_event': index, 'birth_event': birth,
                                'atom_maps': sorted(maps), 'status': status}
                        if reasons:
                            item['pending_reasons'] = reasons
                        key = (index, birth, tuple(sorted(maps)), status)
                        if key not in seen:
                            occurrences.append(item)
                            seen.add(key)
            groups[group_name].append({'spec_index': spec_index, 'occurrences': occurrences})

    targets = [(None, None, None)]
    if target_token is not None:
        details, truncated = _matched_details(network, target_token, target_spec)
        if truncated:
            pending.append('target substructure enumeration reached its match limit')
        if analysis and analysis.get('target_atom_maps') is not None:
            chosen = frozenset(analysis['target_atom_maps'])
            details = [(m, o) for m, o in details if frozenset(m) == chosen]
        targets = []
        for maps, _ in details:
            birth, status, reasons = tracer.birth(target_token, target_spec, maps, len(steps) - 1)
            targets.append((list(maps), birth, (status, reasons)))
        if not targets:
            pending.append('the selected target match is unavailable')
            targets = [(None, None, ('pending', []))]

    outcomes = []
    for target_maps, cutoff, target_status in targets:
        local_pending = list(pending)
        if target_status and target_status[0] == 'pending':
            local_pending.extend(target_status[1])
        usable_cutoff = cutoff if target_token is not None else len(steps) + 1
        eligible = usable_cutoff is not None
        mask = 0
        for group in groups['via']:
            if eligible and any(x['birth_event'] is not None and x['birth_event'] < usable_cutoff
                                for x in group['occurrences']):
                mask |= 1 << group['spec_index']
        prior, selected = -1, []
        for group in groups['ordered']:
            births = sorted({x['birth_event'] for x in group['occurrences']
                             if eligible and x['birth_event'] is not None and
                             prior < x['birth_event'] < usable_cutoff})
            if not births:
                break
            prior = births[0]
            selected.append(prior)
        progress = [mask, len(selected)]
        full = (mask == (1 << len(via)) - 1 and len(selected) == len(ordered))
        if not full:
            unfinished = ([g for g in groups['via'] if not mask & (1 << g['spec_index'])] +
                          groups['ordered'][len(selected):])
            for group in unfinished:
                for occurrence in group['occurrences']:
                    if occurrence['status'] == 'pending':
                        local_pending.extend(occurrence.get('pending_reasons', ()))
        if dependency and local_pending:
            full = False
        history = {'scope': 'target_dependency' if dependency else 'appearance',
                   'via': groups['via'], 'ordered': groups['ordered'],
                   'ordered_selected_births': selected,
                   'target': None if target_token is None else {
                       'atom_maps': target_maps, 'birth_event': cutoff,
                       'status': target_status[0]}}
        outcomes.append({'progress': progress, 'history': history, 'satisfied': full,
                         'pending_reasons': list(dict.fromkeys(local_pending))})
    return max(outcomes, key=lambda x: (x['satisfied'], x['progress'][0].bit_count(), x['progress'][1]))
