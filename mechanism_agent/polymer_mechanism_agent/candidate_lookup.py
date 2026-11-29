"""Read the current engine's bounded candidate evidence without advancing the ledger."""
from .step_check import _bond_key, _events_for, _mol, describe_event

_TRIPLET_FAMILIES = {
    'triplet O2 radical capture', 'radical.triplet_O2_radical_capture',
    'triplet O2 H abstraction', 'radical.triplet_O2_H_abstraction',
}


def _maps(edge):
    changed = {map_id for pair, _, _ in _bond_key(edge) for map_id in pair}
    for field in ('radical_edits', 'charge_edits'):
        changed.update(edit.get('map') for edit in edge.get(field) or ())
    indexes = edge.get('source_atom_maps') or []
    for edit in edge.get('electronic_representation_edits') or ():
        changed.update(indexes[i] for i in edit.get('atoms') or () if 0 <= i < len(indexes))
    for field in ('site_maps', 'excitation_bond_maps'):
        changed.update(edge.get(field) or ())
    if not changed:  # E.g. notation-only event with no touched physical bond.
        changed.update(indexes)
    return changed


def _matches_family(family, real_family, rule_id):
    return not family or family in (real_family, rule_id)


def _short_set(values, limit=6):
    return list(values[:limit])


def inspect_candidates(ledger, *, atom_maps=(), family=None, limit=4):
    """Return real IDs at requested sites, plus positively identified deferrals."""
    if not (atom_maps or family):
        return {}
    node = ledger['session']['nodes'][ledger['node_id']]
    network = ledger['network']
    wanted = set(atom_maps)
    actual_maps = set()
    oxygen = []
    for token in node['tokens']:
        mapped = {atom.GetAtomMapNum() for atom in _mol(network, token).GetAtoms()
                  if atom.GetAtomicNum()}
        actual_maps.update(mapped)
        if token.startswith('O|'):
            descriptor = network.descriptor(token)
            if descriptor.get('term') in ('unknown', 'b1Sigma_g+') and (
                (wanted and bool(wanted & mapped) and (not family or family in _TRIPLET_FAMILIES))
                or (not wanted and family in _TRIPLET_FAMILIES)
            ):
                oxygen.append({'reason': 'oxygen_surface_pending',
                               'atom_maps': sorted(mapped), 'oxygen_term': descriptor['term']})
    base = {'candidate_focus': {'atom_maps': sorted(wanted), 'family': family},
            'legal_candidates': [], 'matched_candidate_count': 0, 'deferred_candidates': [], 'policy_rejections': []}
    if wanted - actual_maps:
        return {**base, 'unknown_atom_maps': sorted(wanted - actual_maps),
                'candidate_status': 'unknown_atom_maps'}
    events = _events_for(ledger, focus_atom_maps=atom_maps, family=family)
    policy = [row for row in getattr(events, 'policy_rejections', ())
              if _matches_family(family, row.get('family'), row.get('rule_id'))
              and wanted <= {site for edit in row.get('bond_changes') or ()
                             for site in edit.get('atom_maps') or ()}]
    blocked = [row for row in getattr(events, 'window_failures', ())
               if _matches_family(family, row['family'], row['rule_id'])
               and wanted <= {site for edit in row['bond_changes'] for site in edit['atom_maps']}]
    candidates = []
    support_causes = getattr(events, 'support_causes', {})
    for identity, edge in events.items():
        if edge.get('event_kind') == 'context_expansion' and family not in (edge.get('family'), edge.get('rule_id')):
            continue  # A generic expansion is not an exact chemical match.
        if _matches_family(family, edge.get('family'), edge.get('rule_id')) and wanted <= _maps(edge):
            candidates.append((identity, edge))
        elif edge.get('event_kind') == 'context_expansion' and _matches_family(family, edge.get('family'), edge.get('rule_id')):
            support = set(edge.get('required_maps') or ()) | set(edge.get('activated_atom_maps') or ())
            if wanted <= support:
                candidates.append((identity, edge))
    pending = []
    for (bonds, real_family, rule_id), ids in support_causes.items():
        if not (_matches_family(family, real_family, rule_id) and
                wanted <= {site for pair, _, _ in bonds for site in pair} and len(ids) == 1):
            continue
        identity, = ids
        expansion = events[identity]
        pending.append({'reason': 'exact_edit_needs_window_support',
                        'matching_family': real_family, 'matching_rule_id': rule_id,
                        'proposed_bond_changes': [{'atom_maps': list(pair), 'before': before, 'after': after}
                                                  for pair, before, after in bonds],
                        'continuation_event_id': identity, 'required_atom_maps': expansion.get('required_maps', []),
                        'activated_atom_maps': expansion.get('activated_atom_maps', []),
                        'materialized_atom_maps': sorted(item['map'] for item in expansion.get('expansion_delta', []))})
    rows = []
    for identity, edge in candidates[:limit]:
        item = describe_event(network, edge, identity)
        if edge.get('event_kind') == 'context_expansion':
            item['required_atom_maps'] = edge.get('required_maps', [])
            item['activated_atom_maps'] = edge.get('activated_atom_maps', [])
        products = item['products']
        item['products'] = _short_set([smiles for smiles in products if len(smiles) <= 350])
        if len(item['products']) != len(products):
            item['product_count'] = len(products)
        rows.append(item)
    note = {}
    if getattr(events, 'enumeration_truncated', False):
        from search_observer import truncation_note
        note = {'truncated': True, 'truncation_note': truncation_note()}
    return {**base, **note, 'candidate_status': ('matched' if rows else 'deferred' if pending or oxygen or blocked else 'rejected_by_policy' if policy else 'no_enumerated_match'),
            'legal_candidates': rows, 'matched_candidate_count': len(candidates),
            'policy_rejections': _short_set(policy, limit),
            'deferred_candidates': _short_set(oxygen + pending, limit),
            'window_failures': _short_set(blocked, limit),
            'candidate_next_action': ('Select a returned event_id in verify_step; reading candidates did not advance the mixture.'
                                      if rows else 'For a listed continuation_event_id, verify only that expansion, then recheck chemistry.'
                                      if pending and not oxygen else 'Check deferred evidence before proposing a different mapped event.'
                                      if oxygen or pending else 'A proposal matched this focus but was rejected by the product electronic-state policy. Report the limit and actual component counts; do not treat it as a missing reaction rule.'
                                      if policy else 'Matching edits were blocked by window reconstruction. See window_failures.'
                                      if blocked else 'No event matched this focus in the current enumeration.')}
