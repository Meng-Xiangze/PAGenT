"""State-gated reactions of ¹O₂(a¹Δg) with radicals, alkenes, dienes and sulfides.

These are mapped graph hypotheses. In particular, experimental/computational
model literature reports different surfaces and sometimes multiple transition
states without an intervening minimum: one recorded concerted candidate here
is not proof of a single transition state for the supplied substrate.
"""
from rdkit import Chem
from .photochemical_event_rules import _copy_kekule, _mapped, _real
from .ros_rules import event_spec


def singlet_oxygen_specs(mols, *, oxygen_term=None):
    """Return typed-Mol event specs; no O2 term is inferred from its graph."""
    if oxygen_term != 'a1Delta_g' or len(mols) != 2:
        return []
    if not all(isinstance(m, Chem.Mol) for m in mols):
        raise TypeError('Typed RDKit Mols required')
    oxygen_owner = []
    for i, mol in enumerate(mols):
        if (mol.GetNumAtoms() == 2 and mol.GetNumBonds() == 1 and
            all(a.GetSymbol() == 'O' and not a.GetFormalCharge() for a in mol.GetAtoms()) and
            mol.GetBondWithIdx(0).GetBondTypeAsDouble() == 2):
            oxygen_owner.append(i)
    if len(oxygen_owner) != 1:
        return []
    source = Chem.CombineMols(mols[0], mols[1])
    maps = _mapped(source)
    substrate_owner = 1 - oxygen_owner[0]
    offset = mols[0].GetNumAtoms() if oxygen_owner[0] == 1 else 0
    oxy = (offset, offset + 1)
    sub = mols[substrate_owner]
    offset_sub = mols[0].GetNumAtoms() if substrate_owner == 1 else 0
    sub_indices = set(range(offset_sub, offset_sub + sub.GetNumAtoms()))
    kekule, resonance = _copy_kekule(source)
    events = []
    seen = set()

    def bond(a, b):
        x = kekule.GetBondBetweenAtoms(a, b)
        return int(x.GetBondTypeAsDouble()) if x else 0

    def emit(family, changes, doi, scope):
        key = (family, tuple(sorted((min(a, b), max(a, b), after) for a, b, after in changes)))
        if key in seen:
            return
        seen.add(key)
        touched = {i for a, b, _ in changes for i in (a, b)}
        if any(not _real(kekule.GetAtomWithIdx(i)) for i in touched):
            return
        # A distant ionic/radical group is not this reaction center. Locally
        # charged or radical alkene centers need their own surface evidence.
        if any(kekule.GetAtomWithIdx(i).GetFormalCharge() or
               kekule.GetAtomWithIdx(i).GetNumRadicalElectrons()
               for i in touched if i not in oxy):
            return
        events.append({'rule_id': 'singlet_oxygen.' + family.replace(' ', '_'),
            'rule_version': 1, 'family': family, 'event_kind': 'bond_reaction',
            'source_atom_maps': maps,
            'resonance_edits': [e for e in resonance if e['atoms'][0] in sub_indices],
            'electronic_representation_edits': [],
            'physical_edits': [{'atoms': [a, b], 'before': bond(a, b), 'after': after}
                               for a, b, after in changes],
            'radical_edits': [], 'charge_edits': [], 'photons': 0,
            'oxygen_required_term': 'a1Delta_g',
            'event_operations': ['bond_formation', 'bond_order_change'],
            'process_classification': 'net_transformation',
            'elementary_status': 'two-transition-state no-intermediate net ene process; not a single elementary step',
            'evidence': {'grade': 'model_experiment_and_quantum', 'doi': [doi], 'scope': scope}})

    # R· + ¹O₂ → R–O–O·. Only the oxygen attached to R pairs with its
    # electron. Keep both orientations so labelled oxygen can be traced.
    neutral_substrate = Chem.GetFormalCharge(sub) == 0
    for atom in sub.GetAtoms():
        if (not neutral_substrate or not _real(atom) or atom.GetFormalCharge()
                or atom.GetNumRadicalElectrons() != 1):
            continue
        center = offset_sub + atom.GetIdx()
        for near, far in (oxy, oxy[::-1]):
            spec = event_spec(source, 'singlet O2 radical capture',
                [(center, near, 1), (near, far, 1)], radicals=[(center, 0), (far, 1)],
                doi='10.1016/j.combustflame.2012.11.020',
                scope='Gas-phase methyl + O2(a1Delta_g): excited methylperoxy adduct '
                      '(2A-prime). Other radical sites are local-valence candidates.')
            spec['oxygen_required_term'] = oxygen_term
            spec['product_state_policy'] = 'ordinary_products_spin_unresolved'
            spec['product_surface_pending'] = 'Electronic energy of the radical adduct from O2(a1Delta_g) is unassigned.'
            spec['event_operations'].append('oxygen_capture')
            events.append(spec)

    carbons = [i for i in sub_indices if kekule.GetAtomWithIdx(i).GetSymbol() == 'C']
    for a in carbons:
        for b_atom in kekule.GetAtomWithIdx(a).GetNeighbors():
            b = b_atom.GetIdx()
            if b not in sub_indices or b_atom.GetSymbol() != 'C' or bond(a, b) != 2:
                continue
            for c_atom in b_atom.GetNeighbors():
                c = c_atom.GetIdx()
                if c in (a, b) or c not in sub_indices or c_atom.GetSymbol() != 'C' or bond(b, c) != 1:
                    continue
                for h_atom in c_atom.GetNeighbors():
                    h = h_atom.GetIdx()
                    if h_atom.GetSymbol() != 'H' or bond(c, h) != 1:
                        continue
                    for o1, o2 in (oxy, oxy[::-1]):
                        emit('singlet O2 ene hydroperoxide candidate',
                             [(a, b, 1), (b, c, 2), (c, h, 0), (a, o1, 1),
                              (o1, o2, 1), (o2, h, 1)],
                             '10.1021/ja027225p',
                             'Simple-alkene isotope experiments/computation; substrate-specific TS count and geometry pending.')
                for d_atom in c_atom.GetNeighbors():
                    d = d_atom.GetIdx()
                    if d in (a, b, c) or d not in sub_indices or d_atom.GetSymbol() != 'C' or bond(c, d) != 2:
                        continue
                    for o1, o2 in (oxy, oxy[::-1]):
                        touched = (a, b, c, d)
                        if any(kekule.GetAtomWithIdx(i).GetFormalCharge() or
                               kekule.GetAtomWithIdx(i).GetNumRadicalElectrons() for i in touched):
                            continue
                        spec = event_spec(kekule, 'singlet O2 diene diradical addition',
                            [(a, b, 1), (o1, o2, 1), (a, o1, 1)],
                            radicals=[(b, 1), (o2, 1)], doi='10.1021/ja010138x',
                            scope='1,3-cyclohexadiene stepwise diradical surface; transfer to acyclic/polymer diene is a candidate.')
                        spec['resonance_edits'] = [e for e in resonance if e['atoms'][0] in sub_indices]
                        spec['oxygen_required_term'] = 'a1Delta_g'
                        events.append(spec)
    # Closed-shell dialkyl/aryl sulfide + explicitly supplied singlet O2.
    # No arbitrary ion separation: this is the named persulfoxide exception.
    for s in sub_indices:
        atom = kekule.GetAtomWithIdx(s)
        if (atom.GetSymbol() != 'S' or atom.GetFormalCharge() or atom.GetNumRadicalElectrons()
            or atom.GetDegree() != 2 or any(n.GetSymbol() != 'C' for n in atom.GetNeighbors())):
            continue
        for o1, o2 in (oxy, oxy[::-1]):
            spec = event_spec(kekule, 'singlet O2 sulfide persulfoxide addition',
                [(o1, o2, 1), (s, o1, 1)], charges=[(s, 1), (o2, -1)],
                doi='10.1021/ja973782d',
                scope='Dimethyl sulfide + singlet O2: weakly bound dipolar persulfoxide; named charge-separated local exception.')
            spec['oxygen_required_term'] = 'a1Delta_g'
            events.append(spec)
    return events
