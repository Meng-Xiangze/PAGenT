"""Typed local continuation steps for singlet-oxygen-derived intermediates."""
from rdkit import Chem
from .ros_state import persulfoxides


def event_spec(source, family, changes, *, radicals=(), charges=(), doi,
               status='candidate elementary step', scope='', classification='elementary_candidate'):
    maps = [a.GetAtomMapNum() for a in source.GetAtoms()]
    physical = []
    for a, b, after in changes:
        bond = source.GetBondBetweenAtoms(a, b)
        physical.append({'atoms': [a, b], 'before': bond.GetBondTypeAsDouble() if bond else 0, 'after': after})
    return {'rule_id': 'ros.' + family.replace(' ', '_'), 'rule_version': 1,
        'family': family, 'event_kind': 'chemical_reaction', 'physical_event': True,
        'source_atom_maps': maps, 'physical_edits': physical,
        'resonance_edits': [], 'electronic_representation_edits': [],
        'radical_edits': [{'atom': i, 'map': maps[i],
            'before': source.GetAtomWithIdx(i).GetNumRadicalElectrons(), 'after': v} for i, v in radicals],
        'charge_edits': [{'atom': i, 'map': maps[i],
            'before': source.GetAtomWithIdx(i).GetFormalCharge(), 'after': v} for i, v in charges],
        'photons': 0, 'event_operations': sorted(set('bond_order_change' if e['before'] and e['after']
            else 'bond_cleavage' if e['before'] else 'bond_formation' for e in physical)),
        'process_classification': classification, 'elementary_status': status,
        'evidence': {'grade': 'model_quantum_chemistry', 'doi': [doi], 'scope': scope}}


def ros_continuation_specs(mols, *, policy='restricted_ions'):
    if not mols or len(mols) > 2:
        return []
    source = Chem.Mol(mols[0])
    for mol in mols[1:]:
        source = Chem.CombineMols(source, mol)
    owners = [k for k, mol in enumerate(mols) for _ in mol.GetAtoms()]
    result = []
    # O-radical at one end and allylic C-radical at the other end of the
    # 1,3-diene addition adduct. Closure consumes both radicals, with pi shift.
    pattern = Chem.MolFromSmarts('[O;+0]-[O;+0]-[C;+0]-[C;+0]-[C;+0]=[C;+0]')
    for o2, o1, a, b, c, d in source.GetSubstructMatches(pattern, uniquify=False):
        atoms = [source.GetAtomWithIdx(i) for i in (o2, o1, a, b, c, d)]
        if [x.GetNumRadicalElectrons() for x in atoms] != [1, 0, 0, 1, 0, 0]:
            continue
        if source.GetBondBetweenAtoms(o2, d) or len(mols) != 1:
            continue
        result.append(event_spec(source, 'diene peroxide diradical ring closure',
            [(b, c, 2), (c, d, 1), (o2, d, 1)], radicals=[(b, 0), (o2, 0)],
            doi='10.1021/ja010138x', scope='Stepwise 1,3-cyclohexadiene singlet-O2 model; local acyclic/polymer transfer is a candidate.'))
    if policy != 'restricted_ions':
        return result
    for s, c1, c2, o1, o2 in persulfoxides(source):
        # Explicit neutral water/alcohol addition: S+-OO- + ROH -> S(OR)(OOH).
        # The optimized methanol sulfurane is reported; water is a homologue
        # extension and carries this narrower scope in the event record.
        for donor in source.GetAtoms():
            q = donor.GetIdx()
            if (donor.GetSymbol() != 'O' or donor.GetFormalCharge() or
                donor.GetNumRadicalElectrons() or donor.GetDegree() != 2 or q in (o1, o2)):
                continue
            ns = list(donor.GetNeighbors())
            if not all(n.GetSymbol() in ('C', 'H') for n in ns):
                continue
            for h in ns:
                if h.GetSymbol() != 'H' or owners[q] == owners[s] or len(mols) != 2:
                    continue
                result.append(event_spec(source, 'persulfoxide protic solvent addition',
                    [(q, h.GetIdx(), 0), (o2, h.GetIdx(), 1), (s, q, 1)],
                    charges=[(s, 0), (o2, 0)], doi='10.1021/ja973782d',
                    status='sulfurane minimum supported for methanol; addition TS and water extension pending',
                    scope='Jensen et al. optimized methanol sulfurane 8. Explicit water is a local homologue extension, not a separately computed surface.'))
        # Computed outer-O transfer TS1/TS2 to a second sulfide/sulfoxide.
        for acceptor in source.GetAtoms():
            t = acceptor.GetIdx()
            if (t == s or acceptor.GetSymbol() != 'S' or acceptor.GetFormalCharge() or
                acceptor.GetNumRadicalElectrons() or source.GetBondBetweenAtoms(t, o2)):
                continue
            neigh = list(acceptor.GetNeighbors())
            cs = [n for n in neigh if n.GetSymbol() == 'C']
            ox = [n for n in neigh if n.GetSymbol() == 'O' and source.GetBondBetweenAtoms(t,n.GetIdx()).GetBondTypeAsDouble() == 2]
            if len(cs) != 2 or len(neigh) != 2 + len(ox) or len(ox) > 1:
                continue
            if len(mols) == 2 and owners[s] == owners[t]:
                continue
            result.append(event_spec(source, 'persulfoxide outer oxygen transfer',
                [(o1, o2, 0), (s, o1, 2), (t, o2, 2)], charges=[(s, 0), (o2, 0)],
                doi='10.1021/ja973782d',
                scope='Computed TS1/TS2 transfers outer oxygen to dimethyl sulfide/sulfoxide; intrachain geometry not computed.'))
    return result
