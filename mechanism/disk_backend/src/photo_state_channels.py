"""Photochemical state channels shared by polymer, small-molecule and legacy graphs.

Product construction stays with the network that owns the tokens. Aromatic and
Kekulé drawings stay equivalent in photochemical_event_rules.apply_spec.
"""

CHANNELS = {
    'fragment_release': ('fragment correlation release', 'fragment_separation'),
    'relax': ('product electronic relaxation', 'electronic_transition'),
    'internal_conversion': ('conditional internal conversion', 'electronic_transition'),
    'intersystem_crossing': ('conditional intersystem crossing', 'electronic_transition'),
    'deactivation': ('conditional electronic deactivation', 'electronic_transition'),
    'energy_transfer': ('conditional triplet energy transfer', 'energy_transfer'),
    # Term-only reverse of triplet sensitization: a1Δg O=O returns to X3Σg−.
    'singlet_deactivation': ('singlet oxygen physical deactivation', 'electronic_transition'),
    'o2_notation': ('O2 electronic representation normalization', 'electronic_transition'),
}


def channel_name(channel):
    return CHANNELS[channel][0]


def channel_kind(channel):
    return CHANNELS[channel][1]


def plan(*, profile, kind, manifold, spin, n_reactants, oxygen_term=None,
         has_parent=False, oxygen_is_double=False):
    """Channel ids for one reactant state. Profiles keep the historical predicates."""
    kind = kind or ''
    if profile == 'polymer':
        ensemble = {'correlated_fragment_ensemble'}
        pending = {'separated_fragment_pending', 'post_reaction_closed_shell'}
        excited = kind.startswith('localized_')
        carbonyl_only = False
        always_deactivate = True
    elif profile == 'legacy':
        ensemble = {'correlated_fragment_ensemble'}
        pending = {'separated_fragment_pending', 'post_reaction_closed_shell'}
        excited = True
        carbonyl_only = True
        always_deactivate = False
    else:
        ensemble = {'localized_correlated_ensemble'}
        pending = {'localized_pending_fragment'}
        excited = kind.startswith('localized_')
        carbonyl_only = False
        always_deactivate = False
    chosen = []
    if profile == 'legacy' and n_reactants == 1 and kind == 'oxygen_electronic_state' and not oxygen_is_double:
        chosen.append('o2_notation')
    # Same O=O drawing as triplet-to-singlet energy transfer; only the term flips.
    if (n_reactants == 1 and kind == 'oxygen_electronic_state'
            and oxygen_term == 'a1Delta_g' and oxygen_is_double):
        chosen.append('singlet_deactivation')
    if n_reactants == 1 and kind in ensemble:
        chosen.append('fragment_release')
        return chosen
    if n_reactants == 1 and kind in pending:
        chosen.append('relax')
        return chosen
    if n_reactants == 1 and excited and kind not in ensemble | pending:
        if manifold == 'Sn_unresolved':
            chosen.append('internal_conversion')
        if ((not carbonyl_only) or kind == 'carbonyl_excited_diradical') and manifold == 'S1_model' and spin == 'singlet':
            chosen.append('intersystem_crossing')
        if (not carbonyl_only) or kind == 'carbonyl_excited_diradical':
            if always_deactivate or has_parent:
                chosen.append('deactivation')
    transfer = (n_reactants == 2 and spin == 'triplet' and manifold == 'T1_model'
                and oxygen_term == 'X3Sigma_g-' and has_parent)
    if transfer and profile == 'polymer' and kind.startswith('localized_'):
        chosen.append('energy_transfer')
    elif transfer and profile == 'molecule' and kind.startswith('localized_'):
        chosen.append('energy_transfer')
    elif transfer and profile == 'legacy' and kind == 'carbonyl_excited_diradical' and oxygen_is_double:
        chosen.append('energy_transfer')
    return chosen
