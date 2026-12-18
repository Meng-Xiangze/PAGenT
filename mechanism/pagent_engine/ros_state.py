"""Local ROS identities and the documented persulfoxide Lewis exception."""
from rdkit import Chem


def persulfoxides(mol):
    pattern = Chem.MolFromSmarts('[S+;X3]([#6])([#6])-[O;+0;X2]-[O-;X1]')
    return list(mol.GetSubstructMatches(pattern))


def charge_separation_exception(mol, indices):
    charged = {i for i in indices if mol.GetAtomWithIdx(i).GetFormalCharge()}
    covered = set()
    for s, c1, c2, o1, o2 in persulfoxides(mol):
        if {s, c1, c2, o1, o2} <= set(indices):
            covered.update((s, o2))
    return 'persulfoxide' if charged and charged <= covered else None


def ros_identity(mol):
    """Graph identity; neutral O2 term remains supplied by electronic_states."""
    result = []
    for frag in Chem.GetMolFrags(mol):
        atoms = [mol.GetAtomWithIdx(i) for i in frag]
        oxy = [a for a in atoms if a.GetSymbol() == 'O']
        if len(oxy) != 2:
            continue
        x, y = oxy
        bond = mol.GetBondBetweenAtoms(x.GetIdx(), y.GetIdx())
        if bond is None:
            continue
        q = sum(a.GetFormalCharge() for a in atoms)
        rad = sum(a.GetNumRadicalElectrons() for a in atoms)
        heavy = [a for a in atoms if a.GetAtomicNum() != 1]
        h = sum(a.GetAtomicNum() == 1 for a in atoms)
        identity = None
        if len(heavy) == 2:
            if q == -1 and rad == 1 and h == 0:
                identity = 'superoxide'
            elif q == 0 and rad == 1 and h == 1:
                identity = 'hydroperoxyl'
            elif q == 0 and rad == 0 and h == 2:
                identity = 'hydrogen_peroxide'
            elif q == 0 and h == 0:
                identity = 'dioxygen_term_required'
        elif q == 0 and bond.GetBondTypeAsDouble() == 1:
            if rad == 1 and sum(a.GetNumRadicalElectrons() for a in oxy) == 1:
                identity = 'organic_peroxyl'
            elif not any(a.GetNumRadicalElectrons() for a in oxy) and any(n.GetAtomicNum() == 1 for a in oxy for n in a.GetNeighbors()):
                identity = 'organic_hydroperoxide'
        if identity:
            result.append({'identity': identity, 'oxygen_maps': [a.GetAtomMapNum() for a in oxy],
                'oxygen_isotopes': [a.GetIsotope() for a in oxy], 'charge': q,
                'formal_unpaired_electrons': rad,
                'multiplicity': 2 if q == -1 and rad == 1 else None})
    return result


def annotate_superoxide(source, spec):
    """Attach specific evidence to reused common ionic rules, not new templates."""
    superoxide = [r for r in ros_identity(source) if r['identity'] == 'superoxide']
    if not superoxide:
        return spec
    touched = {source.GetAtomWithIdx(i).GetAtomMapNum()
               for e in spec.get('physical_edits', ()) for i in e['atoms']}
    if not any(touched.intersection(r['oxygen_maps']) for r in superoxide):
        return spec
    result = {**spec, 'reactive_oxygen_identity': 'superoxide'}
    ester_cleavage = False
    for e in spec.get('physical_edits', ()):
        if e['before'] != 1 or e['after'] != 0:
            continue
        for i in e['atoms']:
            oxygen = source.GetAtomWithIdx(i)
            if oxygen.GetSymbol() != 'O':
                continue
            for c in oxygen.GetNeighbors():
                if c.GetSymbol() == 'C' and any(n.GetSymbol() == 'O' and
                    source.GetBondBetweenAtoms(c.GetIdx(),n.GetIdx()).GetBondTypeAsDouble() == 2
                    for n in c.GetNeighbors()):
                    ester_cleavage = True
    if spec['family'] == 'nucleophilic substitution' and ester_cleavage:
        result['evidence'] = {'grade': 'model_experiment_and_quantum',
            'doi': ['10.1021/jp2073914'],
            'scope': 'O-alkyl SN2 in carboxylic esters/carbonates; DFT with Poisson-Boltzmann continuum. Explicit inventory model does not import solvent barriers.'}
    elif spec['family'] == 'proton transfer':
        result['evidence'] = {'grade': 'model_quantum_chemistry',
            'doi': ['10.1002/cphc.202000318'],
            'scope': 'Explicit protonation of superoxide gives hydroperoxyl; subsequent disproportionation and O2 spin require separate channels.'}
    return result
