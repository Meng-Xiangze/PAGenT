"""Typed local continuation steps for singlet-oxygen-derived intermediates.

Hydroperoxyl disproportionation is two small-molecule elementary steps from
the aqueous HO2/O2− review, not a general electron-transfer recipe and not
superoxide formation from dioxygen.
"""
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
    from .site_focus import generator_relevant
    if not generator_relevant('chemistry'):
        return []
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
    # R2S+–OOH + R''O− → neutral sulfurane. Protonation of the persulfoxide
    # is the existing proton_transfer_hetero step, not part of this addition.
    sulfonium = Chem.MolFromSmarts('[S+;X3]([#6])([#6])-[O;+0;X2]-[O;+0;X2]')
    for s, c1, c2, o1, o2 in source.GetSubstructMatches(sulfonium, uniquify=False):
        terminal = source.GetAtomWithIdx(o2)
        if (terminal.GetFormalCharge() or terminal.GetNumRadicalElectrons()
                or terminal.GetDegree() != 2
                or sum(atom.GetSymbol() == 'H' for atom in terminal.GetNeighbors()) != 1):
            continue
        for nucleophile in source.GetAtoms():
            q = nucleophile.GetIdx()
            if (nucleophile.GetSymbol() != 'O' or nucleophile.GetFormalCharge() != -1
                    or nucleophile.GetNumRadicalElectrons() or nucleophile.GetDegree() != 1
                    or q in (s, o1, o2)):
                continue
            neighbor = nucleophile.GetNeighbors()[0]
            if neighbor.GetSymbol() not in ('C', 'H') or source.GetBondBetweenAtoms(s, q):
                continue
            if len(mols) != 2 or owners[q] == owners[s]:
                continue
            spec = event_spec(source, 'hydroperoxysulfonium alkoxide addition',
                [(s, q, 1)], charges=[(s, 0), (q, 0)], doi='10.1021/ja973782d',
                status='elementary addition; the methanol sulfurane is a computed minimum',
                scope='Jensen, Greer, and Clennan optimized the methanol sulfurane as a minimum. '
                      'Hydroxide formed from water is a local homologue extension, not a separately computed surface.')
            spec['rule_id'] = 'hydroperoxysulfonium_alkoxide_addition'
            result.append(spec)
    for s, c1, c2, o1, o2 in persulfoxides(source):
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


BIELSKI_DOI = '10.1063/1.555739'
BIELSKI_SCOPE = ('Aqueous HO2/O2- disproportionation kinetics reviewed by Bielski, '
                 'Cabelli, Arudi and Ross. Product dioxygen is the X3Sigma_g- term. '
                 'Electron attachment to dioxygen, forming superoxide, is a different reaction.')


def _small_ros(mol):
    """Classify an isolated HO2· or O2·− Lewis fragment. Other graphs return None."""
    if not isinstance(mol, Chem.Mol) or len(Chem.GetMolFrags(mol)) != 1:
        return None
    atoms = list(mol.GetAtoms())
    if any(atom.GetSymbol() not in ('O', 'H') for atom in atoms):
        return None
    oxygens = [atom for atom in atoms if atom.GetSymbol() == 'O']
    hydrogens = [atom for atom in atoms if atom.GetSymbol() == 'H']
    if len(oxygens) != 2:
        return None
    bond = mol.GetBondBetweenAtoms(oxygens[0].GetIdx(), oxygens[1].GetIdx())
    if bond is None or bond.GetBondTypeAsDouble() != 1:
        return None
    charge = sum(atom.GetFormalCharge() for atom in atoms)
    radicals = sum(atom.GetNumRadicalElectrons() for atom in atoms)
    if len(hydrogens) == 1 and charge == 0 and radicals == 1:
        hydrogen = hydrogens[0]
        if hydrogen.GetDegree() != 1:
            return None
        hydroxyl = hydrogen.GetNeighbors()[0]
        if hydroxyl.GetSymbol() != 'O' or hydroxyl.GetFormalCharge() or hydroxyl.GetNumRadicalElectrons():
            return None
        terminal = next(atom for atom in oxygens if atom.GetIdx() != hydroxyl.GetIdx())
        if (terminal.GetDegree() != 1 or terminal.GetFormalCharge()
                or terminal.GetNumRadicalElectrons() != 1 or hydroxyl.GetDegree() != 2):
            return None
        return ('hydroperoxyl', hydroxyl.GetIdx(), terminal.GetIdx(), hydrogen.GetIdx())
    if len(hydrogens) == 0 and charge == -1 and radicals == 1:
        charged = [atom for atom in oxygens
                   if atom.GetFormalCharge() == -1 and not atom.GetNumRadicalElectrons()]
        radical = [atom for atom in oxygens
                   if not atom.GetFormalCharge() and atom.GetNumRadicalElectrons() == 1]
        if len(charged) != 1 or len(radical) != 1:
            return None
        if charged[0].GetDegree() != 1 or radical[0].GetDegree() != 1:
            return None
        return ('superoxide', charged[0].GetIdx(), radical[0].GetIdx())
    return None


def _shift(role, delta):
    return (role[0],) + tuple(index + delta for index in role[1:])


def _bielski_spec(spec):
    spec = {**spec, 'product_oxygen_term': 'X3Sigma_g-'}
    spec['evidence'] = {'grade': 'reviewed_aqueous_kinetics', 'doi': [BIELSKI_DOI],
                        'scope': BIELSKI_SCOPE}
    return spec


def ros_disproportionation_specs(mols, *, allow_h_atom=True, allow_electron_transfer=True):
    """HOO· self-reaction and HOO· + O2·− as separate elementary transfers.

    The self-reaction moves a hydrogen atom. The cross reaction moves an
    electron and leaves that hydrogen on the hydroperoxyl fragment. Neither
    step creates superoxide from dioxygen.
    """
    if len(mols) != 2 or not all(isinstance(mol, Chem.Mol) for mol in mols):
        return []
    roles = [_small_ros(mol) for mol in mols]
    if any(role is None for role in roles):
        return []
    source = Chem.CombineMols(mols[0], mols[1])
    left, right = _shift(roles[0], 0), _shift(roles[1], mols[0].GetNumAtoms())
    specs = []
    if allow_h_atom and left[0] == 'hydroperoxyl' and right[0] == 'hydroperoxyl':
        for donor, acceptor in ((left, right), (right, left)):
            _, hydroxyl, terminal, hydrogen = donor
            _, _, accept_terminal, _ = acceptor
            spec = event_spec(source, 'hydroperoxyl H-atom disproportionation',
                [(hydroxyl, hydrogen, 0), (accept_terminal, hydrogen, 1), (hydroxyl, terminal, 2)],
                radicals=[(terminal, 0), (accept_terminal, 0)], doi=BIELSKI_DOI,
                status='elementary hydrogen-atom transfer',
                scope=BIELSKI_SCOPE)
            spec['event_operations'] = sorted(set(spec['event_operations']) | {'hydrogen_atom_transfer'})
            specs.append(_bielski_spec(spec))
    if allow_electron_transfer and {left[0], right[0]} == {'hydroperoxyl', 'superoxide'}:
        hydroperoxyl = left if left[0] == 'hydroperoxyl' else right
        superoxide = right if hydroperoxyl is left else left
        _, _, terminal, _ = hydroperoxyl
        _, charged, radical_oxygen = superoxide
        spec = event_spec(source, 'hydroperoxyl superoxide electron transfer',
            [(charged, radical_oxygen, 2)],
            radicals=[(terminal, 0), (radical_oxygen, 0)],
            charges=[(charged, 0), (terminal, -1)], doi=BIELSKI_DOI,
            status='elementary electron transfer', scope=BIELSKI_SCOPE)
        spec['event_operations'] = sorted(set(spec['event_operations']) | {'electron_transfer'})
        specs.append(_bielski_spec(spec))
    return specs
