"""Small, typed activation-reference layer; no rates or lifetime calculations."""
from copy import deepcopy

CHD_REFERENCE = {
    'doi': '10.1039/TF9676300985',
    'quantity': 'Arrhenius_Ea', 'value_kJ_mol': 43.8 * 4.184,
    'reported_uncertainty_kJ_mol': 0.4 * 4.184,
    'temperature_range_K': [603.15, 663.15], 'phase': 'gas',
    'reference_state': 'unimolecular parent',
    'reference_substrate': '1,4-cyclohexadiene',
    'reference_product': 'benzene + H2',
    'method': 'experimental unimolecular Arrhenius fit',
}


def annotate_activation(edge):
    """Never infer a barrier from a reaction-enthalpy field."""
    result = dict(edge)
    if 'activation' in result:
        return result
    nonchemical = (edge.get('event_kind') in (
        'context_expansion', 'oxygen_reservoir_supply', 'photon_absorption', 'electronic_transition', 'energy_transfer')
        and not edge.get('physical_edits'))
    activation = {'status': 'not_applicable' if nonchemical else 'pending',
        'value_kJ_mol': None, 'quantity': None, 'uncertainty_kJ_mol': None,
        'reason': 'No chemical barrier for this representation/electronic record' if nonchemical
                  else 'No compatible activation reference for this reaction family',
        'is_reaction_enthalpy': False}
    if edge.get('family') in ('radical recombination', 'radical addition to pi bond'):
        activation['screening_class'] = 'low_barrier_candidate'
        activation['reason'] = ('Qualitative encounter assumption for compatible radical sites; '
                                'geometry, spin and the substrate-specific barrier are unresolved')
    if edge.get('activation_family') == 'six_membered_diene_aromatizing_H2_loss':
        exact = edge.get('activation_reference_match') == 'parent'
        activation = {'status': 'reference' if exact else 'family_estimate',
            'quantity': CHD_REFERENCE['quantity'],
            'value_kJ_mol': CHD_REFERENCE['value_kJ_mol'],
            'uncertainty_kJ_mol': CHD_REFERENCE['reported_uncertainty_kJ_mol'] if exact else None,
            'reference_state': CHD_REFERENCE['reference_state'], 'phase': 'gas',
            'family': edge['activation_family'], 'reference': deepcopy(CHD_REFERENCE),
            'estimate_method': 'direct parent reference' if exact else 'zeroth-order within-family analogue; no fitted enthalpy correction',
            'pending': ['actual temperature/medium applicability'] + ([] if exact else
                ['substituent/polymer and conformational correction', 'analogue uncertainty']),
            'is_reaction_enthalpy': False,
            'use': 'family-local screening reference, not an electronic or free-energy barrier'}
    result['activation'] = activation
    return result


def activation_rank(edge):
    a = annotate_activation(edge)['activation']
    value = a['value_kJ_mol']
    # Unknown is a separate class and has no numerical zero placeholder.
    return (value is None, a.get('screening_class') != 'low_barrier_candidate',
            a.get('quantity') or '', a.get('reference_state') or '', value)


def node_activation_rank(node):
    return (node.get('activation_pending', True),
            node.get('activation_screening_class') != 'low_barrier_candidate', node.get('activation_quantity') or '',
            node.get('activation_reference_state') or '', node.get('activation_value_kJ_mol'))
