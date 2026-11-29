"""Criegee ozonolysis as separate elementary graph steps.

Ozone is the neutral Lewis structure [O−][O+]=O. These records are not the
singlet-oxygen ene or [4+2] channels.

Ozone addition to an alkene and carbonyl-oxide addition to an aldehyde or
ketone are one 1,3-dipolar cycloaddition. The two substrate pairs keep their
own recognition, regiochemistry and citations. Primary-ozonide cycloreversion
is not that reverse step and stays separate. Carbonyl-oxide ring closure to
dioxirane is the unimolecular isomerization whose saddle point has been
located; O-atom loss and the vinyl-hydroperoxide tautomerization are not
added here.

The 1,2,3-trioxolane has three directly connected oxygens. It is still
enumerated: that connectivity is the cycloaddition product, not a generic
oxygen chain the connectivity gate is meant to defer.
"""
from rdkit import Chem

from .chemical_state import carbonyl_oxide_pairs
from .ros_rules import event_spec


CRIEGEE_DOI = '10.1002/anie.197507451'
ANGLADA_DOI = '10.1002/(sici)1521-3765(19990604)5:6<1809::aid-chem1809>3.0.co;2-n'
# Wheeler, Ess, and Houk report the focal-point barrier for concerted ozone
# addition to ethylene. Pfeifle, Klippenstein and coworkers start trajectories
# at the concerted primary-ozonide cycloreversion transition state. Anglada,
# Crehuet, and Bofill studied that concerted cleavage. Jalan, Allen, and Green
# optimized the stationary points for carbonyl-oxide addition to an aldehyde
# or ketone, giving the secondary ozonide. Cremer, Schmidt, Gauss, and
# Radhakrishnan report the ab initio barrier for closure to dioxirane.
CYCLOADDITION_DOIS = ('10.1021/jp710104d', CRIEGEE_DOI)
CYCLOREVERSION_DOIS = ('10.1063/1.5028117', ANGLADA_DOI, CRIEGEE_DOI)
SECONDARY_DOIS = ('10.1039/c3cp52598h', CRIEGEE_DOI)
DIOXIRANE_DOIS = ('10.1002/anie.198804271',)

CYCLOADDITION_SCOPE = ('Concerted 1,3-dipolar cycloaddition of ozone, drawn [O-][O+]=O, '
                       'to a nonaromatic C=C, giving a 1,2,3-trioxolane. Wheeler, Ess, and '
                       'Houk report the focal-point barrier for ozone plus ethylene. Criegee '
                       'reviews the experimental succession of cycloaddition and cycloreversion. '
                       'Not a singlet-oxygen step.')
CYCLOREVERSION_SCOPE = ('Concerted cycloreversion of a 1,2,3-trioxolane. Either O–O bond may '
                        'break with the C–C bond, giving a carbonyl and a carbonyl oxide. Pfeifle, '
                        'Klippenstein and coworkers initiate trajectories at the concerted '
                        'cycloreversion transition state. Anglada, Crehuet, and Bofill studied that '
                        'concerted cleavage of the ethylene primary ozonide.')
SECONDARY_SCOPE = ('Concerted 1,3-dipolar cycloaddition of a carbonyl oxide to an aldehyde or '
                   'ketone, giving a 1,2,4-trioxolane. Jalan, Allen, and Green optimized the '
                   'stationary points for addition of CH2OO to formaldehyde, acetaldehyde and '
                   'acetone. Either approach is emitted.')
DIOXIRANE_SCOPE = ('Unimolecular ring closure of a carbonyl oxide to a dioxirane. Cremer, Schmidt, '
                   'Gauss, and Radhakrishnan report the ab initio activation barrier for that '
                   'isomerization. O-atom loss is a different reaction and is not this step.')


def _bond(mol, a, b):
    bond = mol.GetBondBetweenAtoms(a, b)
    return bond.GetBondTypeAsDouble() if bond is not None else 0


def _ozone_groups(mol):
    """Each [O−]–[O+]=O group, including ozone supplied beside another molecule."""
    groups = []
    for plus in mol.GetAtoms():
        if (plus.GetSymbol() != 'O' or plus.GetFormalCharge() != 1
                or plus.GetNumRadicalElectrons() or plus.GetDegree() != 2):
            continue
        minus = neutral = None
        ok = True
        for neighbor in plus.GetNeighbors():
            order = _bond(mol, plus.GetIdx(), neighbor.GetIdx())
            if neighbor.GetSymbol() != 'O' or neighbor.GetNumRadicalElectrons() or neighbor.GetDegree() != 1:
                ok = False
                break
            if neighbor.GetFormalCharge() == -1 and order == 1:
                minus = neighbor.GetIdx()
            elif neighbor.GetFormalCharge() == 0 and order == 2:
                neutral = neighbor.GetIdx()
            else:
                ok = False
                break
        if ok and minus is not None and neutral is not None:
            groups.append((minus, plus.GetIdx(), neutral))
    return groups


def _simple_alkene_bonds(mol):
    bonds = []
    for bond in mol.GetBonds():
        if bond.GetBondTypeAsDouble() != 2:
            continue
        a, b = bond.GetBeginAtom(), bond.GetEndAtom()
        if any(atom.GetSymbol() != 'C' or atom.GetFormalCharge() or atom.GetNumRadicalElectrons()
               or atom.GetIsAromatic() or not atom.GetAtomicNum() for atom in (a, b)):
            continue
        if any(sum(_bond(mol, atom.GetIdx(), neighbor.GetIdx()) > 1
                   for neighbor in atom.GetNeighbors()) != 1 for atom in (a, b)):
            continue
        bonds.append((a.GetIdx(), b.GetIdx()))
    return bonds


def _ketone_bonds(mol, forbidden):
    """Aldehyde or ketone C=O. Esters, acids and the carbonyl oxide itself are excluded."""
    bonds = []
    for bond in mol.GetBonds():
        if bond.GetBondTypeAsDouble() != 2:
            continue
        a, b = bond.GetBeginAtom(), bond.GetEndAtom()
        if {a.GetSymbol(), b.GetSymbol()} != {'C', 'O'}:
            continue
        carbon, oxygen = (a, b) if a.GetSymbol() == 'C' else (b, a)
        if (carbon.GetIdx() in forbidden or oxygen.GetIdx() in forbidden
                or carbon.GetFormalCharge() or oxygen.GetFormalCharge()
                or carbon.GetNumRadicalElectrons() or oxygen.GetNumRadicalElectrons()
                or carbon.GetIsAromatic() or oxygen.GetIsAromatic()):
            continue
        others = [neighbor for neighbor in carbon.GetNeighbors() if neighbor.GetIdx() != oxygen.GetIdx()]
        if any(neighbor.GetSymbol() not in ('C', 'H') for neighbor in others):
            continue
        bonds.append((carbon.GetIdx(), oxygen.GetIdx()))
    return bonds


def _primary_ozonides(mol):
    try:
        Chem.GetSymmSSSR(mol)
    except Exception:
        return
    for ring in mol.GetRingInfo().AtomRings():
        if len(ring) != 5:
            continue
        atoms = [mol.GetAtomWithIdx(i) for i in ring]
        if any(atom.GetFormalCharge() or atom.GetNumRadicalElectrons() or atom.GetIsAromatic()
               or not atom.GetAtomicNum() for atom in atoms):
            continue
        if sorted(atom.GetSymbol() for atom in atoms) != ['C', 'C', 'O', 'O', 'O']:
            continue
        ring_set = set(ring)
        if any(_bond(mol, bond.GetBeginAtomIdx(), bond.GetEndAtomIdx()) != 1
               for bond in mol.GetBonds()
               if bond.GetBeginAtomIdx() in ring_set and bond.GetEndAtomIdx() in ring_set):
            continue
        oxygens = [atom.GetIdx() for atom in atoms if atom.GetSymbol() == 'O']
        carbons = [atom.GetIdx() for atom in atoms if atom.GetSymbol() == 'C']
        if _bond(mol, *carbons) != 1:
            continue
        central = [oxygen for oxygen in oxygens
                   if sum(neighbor.GetIdx() in oxygens for neighbor in mol.GetAtomWithIdx(oxygen).GetNeighbors()) == 2]
        if len(central) != 1:
            continue
        ends = [oxygen for oxygen in oxygens if oxygen != central[0]]
        if len(ends) != 2 or any(_bond(mol, central[0], oxygen) != 1 for oxygen in ends):
            continue
        attached = []
        ok = True
        for oxygen in ends:
            carbon = next((neighbor.GetIdx() for neighbor in mol.GetAtomWithIdx(oxygen).GetNeighbors()
                           if neighbor.GetIdx() in carbons), None)
            if carbon is None:
                ok = False
                break
            attached.append((oxygen, carbon))
        if ok:
            yield central[0], attached, carbons


def _spec(source, family, rule_id, changes, charges, dois, scope, *, status,
          grade='model_experiment_and_quantum'):
    spec = event_spec(source, family, changes, charges=charges, doi=dois[0],
                      status=status, scope=scope)
    spec['rule_id'] = rule_id
    spec['evidence'] = {'grade': grade, 'doi': list(dois), 'scope': scope}
    return spec


def ozonolysis_specs(mols):
    """Elementary Criegee steps on one or two typed molecules."""
    from .site_focus import generator_relevant
    if not generator_relevant('chemistry'):
        return []
    if not mols or len(mols) > 2 or not all(isinstance(mol, Chem.Mol) for mol in mols):
        return []
    source = Chem.Mol(mols[0])
    for mol in mols[1:]:
        source = Chem.CombineMols(source, mol)
    owners = [owner for owner, mol in enumerate(mols) for _ in mol.GetAtoms()]
    events = []
    seen = set()

    def add(family, rule_id, changes, charges, dois, scope, status, grade='model_experiment_and_quantum'):
        key = (rule_id, tuple(sorted((min(a, b), max(a, b), after) for a, b, after in changes)))
        if key in seen:
            return
        center = {index for a, b, _ in changes for index in (a, b)}
        center.update(index for index, _ in charges)
        if any(not source.GetAtomWithIdx(index).GetAtomicNum() for index in center):
            return
        if {owners[index] for index in center} != set(range(len(mols))):
            return
        seen.add(key)
        events.append(_spec(source, family, rule_id, changes, charges, dois, scope,
                            status=status, grade=grade))

    # Ordinary polymers have neither an O+ Lewis site nor an O–O–O fragment.
    # Skip the ring search unless one of those local patterns is present.
    has_charged_oxygen = False
    has_central_ozonide_oxygen = False
    for atom in source.GetAtoms():
        if atom.GetSymbol() != 'O':
            continue
        if atom.GetFormalCharge():
            has_charged_oxygen = True
        if sum(neighbor.GetSymbol() == 'O' for neighbor in atom.GetNeighbors()) >= 2:
            has_central_ozonide_oxygen = True
    def dipolar(anion, center, changes, dois, scope, status):
        """A–B–C + D=E. The two new bonds are +1 and the two multiple bonds are −1.

        Terminal charges are the dipole's own charges plus +1 and −1. The edit
        sequence is the one each substrate pair already recorded.
        """
        add('1,3-dipolar cycloaddition', 'dipolar_3_2_cycloaddition', changes,
            [(anion, source.GetAtomWithIdx(anion).GetFormalCharge() + 1),
             (center, source.GetAtomWithIdx(center).GetFormalCharge() - 1)],
            dois, scope, status)

    ozone = _ozone_groups(source) if has_charged_oxygen else []
    ozone_atoms = {index for group in ozone for index in group}
    for minus, plus, neutral in ozone:
        for left, right in _simple_alkene_bonds(source):
            if {left, right} & ozone_atoms:
                continue
            for carbon_minus, carbon_neutral in ((left, right), (right, left)):
                if (_bond(source, carbon_minus, minus) or
                        _bond(source, carbon_neutral, neutral)):
                    continue
                dipolar(minus, plus, [
                    (carbon_minus, carbon_neutral, int(_bond(source, carbon_minus, carbon_neutral)) - 1),
                    (plus, neutral, int(_bond(source, plus, neutral)) - 1),
                    (carbon_minus, minus, 1),
                    (carbon_neutral, neutral, 1)],
                    CYCLOADDITION_DOIS, CYCLOADDITION_SCOPE,
                    'elementary concerted 1,3-dipolar cycloaddition')

    ozonides = _primary_ozonides(source) if has_central_ozonide_oxygen else ()
    for central, attached, carbons in ozonides:
        (end_a, carbon_a), (end_b, carbon_b) = attached
        # Break C–C and one O–O bond. The oxygen that stays on the carbonyl
        # oxide becomes O+; the central oxygen becomes the terminal O−.
        for carbonyl_end, carbonyl_carbon, oxide_end, oxide_carbon in (
                (end_a, carbon_a, end_b, carbon_b),
                (end_b, carbon_b, end_a, carbon_a)):
            add('primary ozonide cycloreversion', 'primary_ozonide_cycloreversion',
                [(carbons[0], carbons[1], 0), (central, carbonyl_end, 0),
                 (carbonyl_carbon, carbonyl_end, 2), (oxide_carbon, oxide_end, 2)],
                [(oxide_end, 1), (central, -1)], CYCLOREVERSION_DOIS, CYCLOREVERSION_SCOPE,
                'elementary cycloreversion; both regiochemistries are emitted')

    oxides = carbonyl_oxide_pairs(source) if has_charged_oxygen else []
    oxide_atoms = {index for group in oxides for index in group}
    for carbon, oxygen_plus, oxide in oxides:
        if not _bond(source, carbon, oxide):
            add('carbonyl oxide dioxirane closure', 'carbonyl_oxide_dioxirane_closure',
                [(carbon, oxygen_plus, 1), (carbon, oxide, 1)],
                [(oxygen_plus, 0), (oxide, 0)], DIOXIRANE_DOIS, DIOXIRANE_SCOPE,
                'elementary unimolecular ring closure', grade='model_quantum_chemistry')
        for carbonyl_carbon, carbonyl_oxygen in _ketone_bonds(source, oxide_atoms):
            # A is the terminal O−, B the inner O+, C the carbonyl-oxide carbon.
            if (_bond(source, oxide, carbonyl_carbon) or
                    _bond(source, carbonyl_oxygen, carbon)):
                continue
            dipolar(oxide, oxygen_plus, [
                (carbon, oxygen_plus, int(_bond(source, carbon, oxygen_plus)) - 1),
                (carbonyl_carbon, carbonyl_oxygen, int(_bond(source, carbonyl_carbon, carbonyl_oxygen)) - 1),
                (oxide, carbonyl_carbon, 1),
                (carbonyl_oxygen, carbon, 1)],
                SECONDARY_DOIS, SECONDARY_SCOPE,
                'elementary concerted cycloaddition to a 1,2,4-trioxolane')
    return events
