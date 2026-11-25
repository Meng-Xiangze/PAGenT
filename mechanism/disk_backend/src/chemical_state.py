"""Chemical graph bookkeeping for the polymer pathway engine.

This module represents a *complete supplied graph*. An unexpanded polymer
continuation is not a hydrogen or a real free end: the caller must materialize
the required context before using automatic hydrogen addition here.

Charges and formal unpaired electrons are atom attributes. The electronic
state (including O2 term and spin multiplicity) is a separate descriptor; a
Lewis graph alone never determines it. Structural validation permits supplied
ions under a restricted element/valence policy. It does not generate ionic
reactions or license arbitrary charge separation.
"""
from collections import Counter, deque
from contextvars import ContextVar
import json

from rdkit import Chem, rdBase
from rdkit.Chem import rdMolDescriptors


class ChemicalStateError(ValueError):
    """An unsupported or inconsistent chemical graph or atom mapping."""


SUPPORTED_ELEMENTS = frozenset(('C', 'H', 'O', 'N', 'S', 'F', 'Cl', 'Br', 'Si'))
VALENCE_ELECTRONS = {'H': 1, 'C': 4, 'N': 5, 'O': 6, 'F': 7,
                     'Si': 4, 'S': 6, 'Cl': 7, 'Br': 7}
# These are admissible *formal atomic charges*, not a ban on multiply charged
# macromolecular components with several separate ionizable sites.
FORMAL_CHARGES = {'H': {-1, 0, 1}, 'C': {-1, 0, 1}, 'N': {-1, 0, 1},
                  'O': {-1, 0, 1}, 'F': {-1, 0, 1}, 'Si': {-1, 0, 1},
                  'S': {-2, -1, 0, 1, 2}, 'Cl': {-1, 0, 1},
                  'Br': {-1, 0, 1}}
POLICIES = frozenset(('neutral_only', 'restricted_ions'))
# One bonded system may carry at most two radical centres. The check below
# counts formal unpaired electrons in one connected component, including a
# chain whose continuation ports reconnect outside the window.
MAX_UNPAIRED_PER_COMPONENT = 2
electronic_limit_sink = ContextVar('pagent_electronic_limit_sink', default=None)


class ConnectedRadicalLimit(ChemicalStateError):
    """Structured failure of the existing per-connected-species cap."""
    def __init__(self, components, *, scope, mol=None,
                 message='More than two formal unpaired electrons in one connected component'):
        super().__init__(message)
        self.scope = scope
        self.limit = MAX_UNPAIRED_PER_COMPONENT
        self._component_input = components
        self._mol = mol

    @property
    def components(self):
        values = self._component_input() if callable(self._component_input) else self._component_input
        mol = self._mol
        components = []
        for item in values:
            count = item['formal_unpaired_electrons']
            radical_maps = item.get('radical_atom_maps')
            if radical_maps is None:
                radical_maps = (mol.GetAtomWithIdx(i).GetAtomMapNum()
                                for i in item.get('atom_indices', ())
                                if mol is not None and mol.GetAtomWithIdx(i).GetNumRadicalElectrons())
            components.append({
                'atom_maps': sorted({m for m in item['atom_maps'] if m}),
                'radical_atom_maps': sorted({m for m in radical_maps if m}),
                'formal_unpaired_electrons': count, 'offending': count > self.limit})
        return components


def observe_electronic_limit(error, spec, source, *, consumes_oxygen=None):
    """Project a rejected candidate as evidence; without a sink, store nothing."""
    sink = electronic_limit_sink.get()
    if sink is None:
        return
    def atom_map(index):
        return source.GetAtomWithIdx(index).GetAtomMapNum()
    bond_changes = []
    for edit in spec.get('physical_edits', ()):
        pair = sorted(atom_map(index) for index in edit['atoms'])
        bond_changes.append({'atom_maps': pair, 'before': edit['before'], 'after': edit['after']})
    if consumes_oxygen is None:
        consumes_oxygen = bool(spec.get('oxygen_required_term'))
    sink({'code': 'connected_radical_limit', 'limit': error.limit,
          'components': error.components, 'bond_changes': bond_changes,
          'family': spec.get('family'), 'rule_id': spec.get('rule_id'),
          'photons': int(spec.get('photons') or 0), 'consumes_oxygen': consumes_oxygen,
          'validation_scope': error.scope, 'message': str(error)})


def parse_molecule(value, *, add_hs=True):
    """Parse/copy a sanitized molecule or mixture, normally with explicit H.

    Atom maps, isotopes, formal charges and existing explicit hydrogens are
    preserved. Parsing a string with ``removeHs=False`` is essential for a
    mapped or isotopically labelled proton. The returned Mol is a fresh copy.
    """
    if isinstance(value, str):
        params = Chem.SmilesParserParams()
        params.removeHs = False
        with rdBase.BlockLogs():
            mol = Chem.MolFromSmiles(value, params)
        if mol is None:
            raise ChemicalStateError('Invalid SMILES or unsupported valence: ' + value)
    elif isinstance(value, Chem.Mol):
        mol = Chem.Mol(value)
        try:
            with rdBase.BlockLogs():
                Chem.SanitizeMol(mol)
        except Exception as exc:
            raise ChemicalStateError('Invalid molecular graph or valence') from exc
    else:
        raise TypeError('Expected a SMILES string or an RDKit Mol')
    if not mol.GetNumAtoms():
        raise ChemicalStateError('Empty molecular graph')
    if any(atom.GetAtomicNum() == 0 for atom in mol.GetAtoms()):
        raise ChemicalStateError('A bare dummy atom is not a chemical species; use validated polymer context')
    if add_hs:
        try:
            mol = Chem.AddHs(mol)
        except Exception as exc:
            raise ChemicalStateError('Cannot make hydrogens explicit') from exc
    return mol


def _co_encoding(mol, indices):
    if len(indices) != 2:
        return False
    atoms = {mol.GetAtomWithIdx(i).GetSymbol(): mol.GetAtomWithIdx(i) for i in indices}
    if set(atoms) != {'C', 'O'}:
        return False
    carbon, oxygen = atoms['C'], atoms['O']
    bond = mol.GetBondBetweenAtoms(carbon.GetIdx(), oxygen.GetIdx())
    return bool(bond and bond.GetBondTypeAsDouble() == 3 and
                carbon.GetFormalCharge() == -1 and oxygen.GetFormalCharge() == 1 and
                carbon.GetNumRadicalElectrons() == oxygen.GetNumRadicalElectrons() == 0)


def _cyclic_tetrahedral_ion_pair(mol, indices):
    """Recognize two local polarized states of tethered ester addition."""
    atoms = [mol.GetAtomWithIdx(i) for i in indices]
    charged = [a for a in atoms if a.GetFormalCharge()]
    if sorted(a.GetFormalCharge() for a in charged) != [-1, 1] or any(
            a.GetNumRadicalElectrons() for a in atoms):
        return None
    negative, positive = sorted(charged, key=lambda a: a.GetFormalCharge())
    if negative.GetSymbol() != 'O' or negative.GetDegree() != 1 or positive.GetSymbol() != 'O':
        return None
    center = negative.GetNeighbors()[0]
    if center.GetSymbol() != 'C' or center.GetDegree() != 4 or any(
            b.GetBondTypeAsDouble() != 1 for b in center.GetBonds()):
        return None
    sides = [a for a in center.GetNeighbors() if a.GetSymbol() == 'O' and a.GetIdx() != negative.GetIdx()]
    if len(sides) != 2 or not any(a.GetSymbol() in ('C', 'H') for a in center.GetNeighbors()):
        return None
    if positive.GetIdx() not in {a.GetIdx() for a in sides}:
        return None
    for side in sides:
        idx = side.GetIdx()
        if len([a for a in side.GetNeighbors() if a.GetIdx() != center.GetIdx()
                and a.GetSymbol() == 'C']) != 1:
            return None
        if side.GetTotalNumHs(includeNeighbors=True) != (1 if idx == positive.GetIdx() else 0):
            return None
    Chem.GetSymmSSSR(mol)
    closure = []
    for side in sides:
        bond = mol.GetBondBetweenAtoms(center.GetIdx(), side.GetIdx())
        if any(bond.IsInRingSize(size) for size in (5, 6, 7)):
            closure.append(side)
        elif bond.IsInRing():
            return None
    if len(closure) != 1:
        return None
    return ('cyclic_tetrahedral_addition_oxonium' if closure[0].GetIdx() == positive.GetIdx()
            else 'cyclic_tetrahedral_protonated_leaving_group')


def _pentacoordinate_silicon_sites(mol, indices):
    """Si(−1) with five single bonds and the O(+) ligands bound to it.

    This Lewis form is the pentacoordinate silicon intermediate. It does not
    relax valence for any other element, and charges outside that silicon and
    those oxygens stay forbidden in one component.
    """
    allowed = set(indices)
    covered = set()
    found = False
    for index in indices:
        atom = mol.GetAtomWithIdx(index)
        if (atom.GetSymbol() != 'Si' or atom.GetFormalCharge() != -1
                or atom.GetNumRadicalElectrons() or atom.GetIsAromatic()
                or atom.GetDegree() != 5
                or any(bond.GetBondTypeAsDouble() != 1 for bond in atom.GetBonds())):
            continue
        ligands = []
        ok = True
        for neighbor in atom.GetNeighbors():
            if neighbor.GetIdx() not in allowed or neighbor.GetFormalCharge() == 0:
                if neighbor.GetIdx() not in allowed:
                    ok = False
                    break
                continue
            if (neighbor.GetSymbol() == 'O' and neighbor.GetFormalCharge() == 1
                    and not neighbor.GetNumRadicalElectrons() and not neighbor.GetIsAromatic()
                    and neighbor.GetDegree() == 3
                    and all(bond.GetBondTypeAsDouble() == 1 for bond in neighbor.GetBonds())
                    and any(other.GetSymbol() == 'H' for other in neighbor.GetNeighbors())):
                ligands.append(neighbor.GetIdx())
            else:
                ok = False
                break
        if not ok or not ligands:
            continue
        found = True
        covered.add(index)
        covered.update(ligands)
    if not found:
        return None
    charged = {index for index in indices if mol.GetAtomWithIdx(index).GetFormalCharge()}
    if not charged or not charged <= covered:
        return None
    return 'pentacoordinate_silicon'


def perepoxide_centers(mol):
    """Yield each C–C–O+ ring that carries exactly one exocyclic O−.

    The three ring bonds are single bonds. The exocyclic oxygen is a
    singly bonded O− and is not itself in that ring. Other charge patterns
    are not perepoxides.
    """
    try:
        Chem.GetSymmSSSR(mol)
    except Exception:
        return
    for atom in mol.GetAtoms():
        if (atom.GetSymbol() != 'O' or atom.GetFormalCharge() != 1
                or atom.GetNumRadicalElectrons() or atom.GetIsAromatic()
                or atom.GetDegree() != 3
                or any(bond.GetBondTypeAsDouble() != 1 for bond in atom.GetBonds())):
            continue
        carbons = []
        oxide = None
        ok = True
        for neighbor in atom.GetNeighbors():
            bond = mol.GetBondBetweenAtoms(atom.GetIdx(), neighbor.GetIdx())
            if neighbor.GetNumRadicalElectrons() or bond.GetBondTypeAsDouble() != 1:
                ok = False
                break
            if (neighbor.GetSymbol() == 'O' and neighbor.GetFormalCharge() == -1
                    and not neighbor.GetIsAromatic() and neighbor.GetDegree() == 1):
                if oxide is not None:
                    ok = False
                    break
                oxide = neighbor.GetIdx()
            elif neighbor.GetSymbol() == 'C' and neighbor.GetFormalCharge() == 0:
                carbons.append(neighbor.GetIdx())
            else:
                ok = False
                break
        if not ok or oxide is None or len(carbons) != 2:
            continue
        left, right = carbons
        link = mol.GetBondBetweenAtoms(left, right)
        if (link is None or link.GetBondTypeAsDouble() != 1
                or not link.IsInRingSize(3)
                or not all(mol.GetBondBetweenAtoms(atom.GetIdx(), carbon).IsInRingSize(3)
                           for carbon in carbons)):
            continue
        yield atom.GetIdx(), left, right, oxide


def _perepoxide_sites(mol, indices):
    """Neutral perepoxide: one C–C–O+ ring and its single exocyclic O−.

    Every formal charge in the component has to be that O+/O− pair. A second
    zwitterion, an extra substituent charge, or a net charge is rejected.
    A neutral sulfurane needs no entry here: sulfur's six valence electrons
    already allow charge 0 and four single bonds, and that count is not
    extended to carbon or silicon.
    """
    allowed = set(indices)
    if sum(mol.GetAtomWithIdx(index).GetFormalCharge() for index in indices) != 0:
        return None
    covered = set()
    found = False
    for oxygen_plus, left, right, oxide in perepoxide_centers(mol):
        if not {oxygen_plus, left, right, oxide} <= allowed:
            continue
        found = True
        covered.update((oxygen_plus, oxide))
    if not found:
        return None
    charged = {index for index in indices if mol.GetAtomWithIdx(index).GetFormalCharge()}
    if not charged or not charged <= covered:
        return None
    return 'perepoxide'


def carbonyl_oxide_pairs(mol):
    """Neutral carbonyl oxide, drawn C=[O+]–[O−].

    The carbon is uncharged, the inner oxygen carries the double bond and
    charge +1, and the terminal oxygen is a singly bonded O−. Other O+/O−
    drawings are not carbonyl oxides.
    """
    pairs = []
    for oxygen_plus in mol.GetAtoms():
        if (oxygen_plus.GetSymbol() != 'O' or oxygen_plus.GetFormalCharge() != 1
                or oxygen_plus.GetNumRadicalElectrons() or oxygen_plus.GetIsAromatic()
                or oxygen_plus.GetDegree() != 2):
            continue
        oxide = carbon = None
        ok = True
        for neighbor in oxygen_plus.GetNeighbors():
            bond = mol.GetBondBetweenAtoms(oxygen_plus.GetIdx(), neighbor.GetIdx())
            if (neighbor.GetNumRadicalElectrons() or neighbor.GetIsAromatic()
                    or not neighbor.GetAtomicNum()):
                ok = False
                break
            if (neighbor.GetSymbol() == 'O' and neighbor.GetFormalCharge() == -1
                    and neighbor.GetDegree() == 1 and bond.GetBondTypeAsDouble() == 1):
                if oxide is not None:
                    ok = False
                    break
                oxide = neighbor.GetIdx()
            elif (neighbor.GetSymbol() == 'C' and neighbor.GetFormalCharge() == 0
                    and bond.GetBondTypeAsDouble() == 2):
                if carbon is not None:
                    ok = False
                    break
                carbon = neighbor.GetIdx()
            else:
                ok = False
                break
        if ok and oxide is not None and carbon is not None:
            pairs.append((carbon, oxygen_plus.GetIdx(), oxide))
    return pairs


def _ozone_sites(mol, indices):
    """Neutral ozone as the Lewis structure [O−][O+]=O.

    Exactly three oxygen atoms: the central O+ is singly bonded to O− and
    doubly bonded to the remaining oxygen. A diradical or cyclic drawing is
    not this representation.
    """
    atoms = [mol.GetAtomWithIdx(i) for i in indices]
    if (len(atoms) != 3 or any(atom.GetSymbol() != 'O' or atom.GetNumRadicalElectrons()
                               or not atom.GetAtomicNum() for atom in atoms)):
        return None
    if sorted(atom.GetFormalCharge() for atom in atoms) != [-1, 0, 1]:
        return None
    plus = next(atom for atom in atoms if atom.GetFormalCharge() == 1)
    minus = next(atom for atom in atoms if atom.GetFormalCharge() == -1)
    neutral = next(atom for atom in atoms if atom.GetFormalCharge() == 0)
    if plus.GetDegree() != 2 or minus.GetDegree() != 1 or neutral.GetDegree() != 1:
        return None
    to_minus = mol.GetBondBetweenAtoms(plus.GetIdx(), minus.GetIdx())
    to_neutral = mol.GetBondBetweenAtoms(plus.GetIdx(), neutral.GetIdx())
    if (to_minus is None or to_neutral is None
            or mol.GetBondBetweenAtoms(minus.GetIdx(), neutral.GetIdx()) is not None):
        return None
    if to_minus.GetBondTypeAsDouble() != 1 or to_neutral.GetBondTypeAsDouble() != 2:
        return None
    return 'ozone'


def _carbonyl_oxide_sites(mol, indices):
    """A component whose only formal charges are carbonyl-oxide O+/O− pairs."""
    allowed = set(indices)
    covered = set()
    found = False
    for carbon, oxygen_plus, oxide in carbonyl_oxide_pairs(mol):
        if not {carbon, oxygen_plus, oxide} <= allowed:
            continue
        found = True
        covered.update((oxygen_plus, oxide))
    if not found:
        return None
    charged = {index for index in indices if mol.GetAtomWithIdx(index).GetFormalCharge()}
    if not charged or not charged <= covered:
        return None
    return 'carbonyl_oxide'


def _preserved_charge_sites(mol):
    """Atoms whose documented Lewis charges must not be paired away."""
    preserved = set()
    for part in Chem.GetMolFrags(mol, asMols=False):
        if _co_encoding(mol, part):
            preserved.update(part)
        if (len(part) == 2 and all(mol.GetAtomWithIdx(i).GetSymbol() == 'O' for i in part)
                and not any(mol.GetAtomWithIdx(i).GetFormalCharge() for i in part)):
            preserved.update(part)
        if _ozone_sites(mol, part):
            preserved.update(part)
    for carbon, oxygen_plus, oxide in carbonyl_oxide_pairs(mol):
        preserved.update((oxygen_plus, oxide))
    return preserved


def local_charge_separation_exception(mol, indices):
    from .ros_state import charge_separation_exception
    return (charge_separation_exception(mol, indices)
            or _cyclic_tetrahedral_ion_pair(mol, indices)
            or _pentacoordinate_silicon_sites(mol, indices)
            or _perepoxide_sites(mol, indices)
            or _ozone_sites(mol, indices)
            or _carbonyl_oxide_sites(mol, indices))


def _connected_metadata(mol, *, omit_stubs=False):
    components = []
    for indices in Chem.GetMolFrags(mol, asMols=False):
        all_atoms = [mol.GetAtomWithIdx(i) for i in indices]
        atoms = [a for a in all_atoms if not omit_stubs or a.GetAtomicNum() != 0]
        charge = sum(a.GetFormalCharge() for a in atoms)
        formal_charge = any(a.GetFormalCharge() for a in atoms)
        category = ('ion' if charge else
                    'neutral_with_formal_charges' if formal_charge else 'neutral')
        components.append({'atom_indices': [a.GetIdx() for a in atoms],
                           'atom_maps': [a.GetAtomMapNum() for a in atoms],
                           'net_charge': charge,
                           'has_formal_charges': formal_charge,
                           'has_positive_charge': any(a.GetFormalCharge()>0 for a in atoms),
                           'has_negative_charge': any(a.GetFormalCharge()<0 for a in atoms),
                           'classification': category,
                           'formal_unpaired_electrons': sum(a.GetNumRadicalElectrons() for a in atoms),
                           'isolated_CO_encoding': _co_encoding(mol, indices),
                           'documented_charge_separation': local_charge_separation_exception(mol, indices),
                           'open_port_ids': [a.GetProp('_PolymerBoundaryPort') for a in all_atoms
                                             if a.GetAtomicNum() == 0 and a.HasProp('_PolymerBoundaryPort')]})
    return components


def is_biradical(mol):
    """True when one connected species has exactly two radical centres.

    A radical centre is an atom with one formal unpaired electron. Two
    separate monoradicals are not one biradical. A component with three or
    more unpaired electrons is over the connected-species limit, not a
    biradical this helper should authorize.
    """
    if not isinstance(mol, Chem.Mol):
        mol = parse_molecule(mol)
    found = False
    for fragment in Chem.GetMolFrags(mol, asMols=False):
        centres = 0
        unpaired = 0
        for index in fragment:
            atom = mol.GetAtomWithIdx(index)
            if not atom.GetAtomicNum():
                continue
            electrons = atom.GetNumRadicalElectrons()
            unpaired += electrons
            if electrons == 1:
                centres += 1
        if unpaired > MAX_UNPAIRED_PER_COMPONENT:
            return False
        if centres == 2 and unpaired == 2:
            found = True
    return found


def connected_metadata(value):
    """Describe connected components without inferring spin or ion pairing."""
    return _connected_metadata(parse_molecule(value))


def _check_atomic_electrons(mol, *, omit_stubs=False):
    # Kekule is a representation copy, not a physical event.
    kekule = Chem.Mol(mol)
    try:
        with rdBase.BlockLogs():
            Chem.Kekulize(kekule, clearAromaticFlags=True)
    except Exception as exc:
        raise ChemicalStateError('Aromatic graph cannot be Kekulized; expand context if needed') from exc
    for atom in kekule.GetAtoms():
        element = atom.GetSymbol()
        if omit_stubs and atom.GetAtomicNum() == 0:
            continue
        if element not in SUPPORTED_ELEMENTS:
            raise ChemicalStateError('Unsupported element: ' + element)
        charge = atom.GetFormalCharge()
        if charge not in FORMAL_CHARGES[element]:
            raise ChemicalStateError('Unsupported formal charge: %s %+d' % (element, charge))
        unpaired = atom.GetNumRadicalElectrons()
        if unpaired < 0 or unpaired > MAX_UNPAIRED_PER_COMPONENT:
            raise ChemicalStateError('Unsupported atomic formal radical count')
        bonds = sum(b.GetBondTypeAsDouble() for b in atom.GetBonds())
        if bonds != int(bonds):
            raise ChemicalStateError('Non-integer bond order in electron bookkeeping')
        remaining = VALENCE_ELECTRONS[element] - charge - int(bonds) - unpaired
        if remaining < 0 or remaining % 2:
            raise ChemicalStateError('Inconsistent valence-electron bookkeeping at atom %d (%s)' %
                                     (atom.GetIdx(), element))


def _check_component_policy(components, policy, *, state_scope='ordinary', mol=None, scope='materialized_components'):
    if state_scope not in ('ordinary', 'excited', 'representation'):
        raise ChemicalStateError('Unknown electronic-state validation scope')
    if policy not in POLICIES:
        raise ChemicalStateError('Unknown state policy: ' + str(policy))
    for item in components:
        if item['formal_unpaired_electrons'] > MAX_UNPAIRED_PER_COMPONENT:
            raise ConnectedRadicalLimit(components, scope=scope, mol=mol)
        if (state_scope != 'representation' and item['has_positive_charge'] and
                item['has_negative_charge'] and not item['isolated_CO_encoding'] and
                not item.get('documented_charge_separation')):
            raise ChemicalStateError('Single-component charge separation is outside the state policy')
        if policy == 'neutral_only' and item['has_formal_charges'] and not item['isolated_CO_encoding']:
            raise ChemicalStateError('Formal charges are outside the legacy neutral-only policy')


def normalize_ordinary_pairs(value, *, check_remaining=True, pair_radicals=True):
    """Pair only already-bonded neighbours; never join separate ion/radical species.

    This is the declared ordinary-state model, not a computed spin minimum.
    Explicit excitations must bypass it. CO and neutral isolated O2 keep their
    dedicated Lewis/term services. Every change keeps maps, H and sigma edges.
    """
    mol = Chem.Mol(value) if isinstance(value, Chem.Mol) else parse_molecule(value)
    # Reuse the existing acid Lewis identity service before forbidding a
    # charge-separated *state*. No proton is moved by this redraw.
    redrawn=normalize_acid_resonance(mol)
    acid_bonds=[];acid_atoms=[]
    for bond in mol.GetBonds():
        a,b=bond.GetBeginAtomIdx(),bond.GetEndAtomIdx()
        after=redrawn.GetBondBetweenAtoms(a,b).GetBondTypeAsDouble()
        if bond.GetBondTypeAsDouble()!=after:acid_bonds.append({'atoms':[a,b],'before':bond.GetBondTypeAsDouble(),'after':after})
    for i,a in enumerate(mol.GetAtoms()):
        after=redrawn.GetAtomWithIdx(i).GetFormalCharge()
        if a.GetFormalCharge()!=after:acid_atoms.append({'atom':i,'map':a.GetAtomMapNum(),'before':a.GetFormalCharge(),'after':after})
    changes=([{'kind':'carboxylic_Lewis_normalization','bond_edits':acid_bonds,'atomic_edits':acid_atoms}] if acid_bonds else [])
    mol=redrawn
    # CO, neutral O2, ozone and carbonyl oxide keep the Lewis charges required
    # by their representations. Adjacent pairing must not redraw them.
    exceptions=_preserved_charge_sites(mol)
    while True:
        changed=False
        bonds=sorted(mol.GetBonds(),key=lambda b:tuple(sorted((b.GetBeginAtom().GetAtomMapNum() or b.GetBeginAtomIdx()+1,b.GetEndAtom().GetAtomMapNum() or b.GetEndAtomIdx()+1))))
        for bond in bonds:
            a,b=bond.GetBeginAtomIdx(),bond.GetEndAtomIdx()
            x,y=mol.GetAtomWithIdx(a),mol.GetAtomWithIdx(b)
            order=bond.GetBondTypeAsDouble()
            if a in exceptions or b in exceptions or not x.GetAtomicNum() or not y.GetAtomicNum() or order not in (1,2):
                continue
            radical=pair_radicals and x.GetNumRadicalElectrons()>0 and y.GetNumRadicalElectrons()>0
            ionic=x.GetFormalCharge()*y.GetFormalCharge()<0 and not x.GetNumRadicalElectrons() and not y.GetNumRadicalElectrons()
            if not (radical or ionic):continue
            rw=Chem.RWMol(mol);rw.GetBondBetweenAtoms(a,b).SetBondType({1:Chem.BondType.DOUBLE,2:Chem.BondType.TRIPLE}[order])
            atomic=[]
            for i in (a,b):
                old=mol.GetAtomWithIdx(i);atom=rw.GetAtomWithIdx(i)
                before=old.GetNumRadicalElectrons() if radical else old.GetFormalCharge()
                after=before-1 if radical or before>0 else before+1
                if radical:atom.SetNumRadicalElectrons(after)
                else:atom.SetFormalCharge(after)
                atom.SetNoImplicit(True);atom.SetChiralTag(Chem.ChiralType.CHI_UNSPECIFIED)
                atomic.append({'atom':i,'map':old.GetAtomMapNum(),'before':before,'after':after})
            rw.GetBondBetweenAtoms(a,b).SetStereo(Chem.BondStereo.STEREONONE)
            rw.GetBondBetweenAtoms(a,b).SetBondDir(Chem.BondDir.NONE)
            candidate=rw.GetMol()
            intended=[(a.GetFormalCharge(),a.GetNumRadicalElectrons()) for a in candidate.GetAtoms()]
            try:
                with rdBase.BlockLogs():Chem.SanitizeMol(candidate)
                _check_atomic_electrons(candidate,omit_stubs=True)
                if intended!=[(a.GetFormalCharge(),a.GetNumRadicalElectrons()) for a in candidate.GetAtoms()]:continue
                if any((candidate.GetAtomWithIdx(i).GetNumRadicalElectrons() if radical else candidate.GetAtomWithIdx(i).GetFormalCharge())!=entry['after'] for i,entry in zip((a,b),atomic)):
                    continue
            except (ValueError,RuntimeError):continue
            changes.append({'kind':'adjacent_radical_pairing' if radical else 'adjacent_opposite_charge_pairing',
                'bond':{'atoms':[a,b],'atom_maps':[x.GetAtomMapNum(),y.GetAtomMapNum()],'before':order,'after':order+1},'atomic_edits':atomic})
            mol=candidate;changed=True;break
        if not changed:break
    if check_remaining:
        _check_component_policy(_connected_metadata(mol,omit_stubs=True),'restricted_ions',
                                mol=mol, scope='ordinary_pairing')
    return {'mol':mol,'adjustments':changes,'policy':'ordinary_adjacent_pairing_no_intramolecular_charge_separation_v1'}


def validate_molecule(value, *, policy='restricted_ions', state_scope='ordinary'):
    """Validate supported atoms, valence/electron bookkeeping and components.

    ``neutral_only`` preserves the legacy no-formal-charge rule, with the
    isolated CO Lewis encoding exception. ``restricted_ions`` permits valid
    supplied ions with no intramolecular charge separation (isolated CO excepted). It does not restrict the
    *total* charge of the mixture; individual elementary steps must conserve
    the initial total charge and electron inventory.

    Charge bounds are intentionally limited to the current main-group model.
    RDKit sanitization checks its valence rules; the electron parity/lone-pair
    check below catches formally inconsistent atomic states that pass it.
    """
    mol = parse_molecule(value)
    maps = [a.GetAtomMapNum() for a in mol.GetAtoms() if a.GetAtomMapNum()]
    if len(maps) != len(set(maps)):
        raise ChemicalStateError('Duplicate atom map within supplied graph')
    _check_atomic_electrons(mol)
    components = _connected_metadata(mol)
    _check_component_policy(components, policy, state_scope=state_scope, mol=mol)
    if state_scope == 'ordinary':
        paired = normalize_ordinary_pairs(mol, check_remaining=False)
        if paired['adjustments']:
            raise ChemicalStateError('Ordinary adjacent electronic pairs must be normalized before state admission')
    return {'policy': policy, 'state_scope':state_scope, 'atom_count': mol.GetNumAtoms(),
            'net_charge': sum(x['net_charge'] for x in components),
            'formal_unpaired_electrons': sum(x['formal_unpaired_electrons'] for x in components),
            'components': components,
            'formula': rdMolDescriptors.CalcMolFormula(mol),
            'spin': 'not_inferred_from_graph'}


def validate_context_molecule(value, ports, *, policy='restricted_ions', state_scope='ordinary'):
    """Validate a polymer window with explicit, independently supplied ports.

    ``value`` must be a Mol from the trusted polymer context layer, with one
    degree-one dummy * per open continuation. Each dummy must have matching
    ``_PolymerBoundaryPort`` and ``_PolymerExternalInstance`` properties and
    must connect to the specified real mapped anchor with the given bond
    order. Dummy atoms contribute bond valence at their anchors, but are not
    chemical atoms, reactants, products, electrons, or reaction centers.

    The method never calls AddHs. All real H must already be actual mapped
    atoms. Sanitization must not change their formal charges or radical counts.
    The reported inventory is only the materialized window, not a complete
    electron or atom count for an implicit infinite polymer.
    """
    if not isinstance(value, Chem.Mol):
        raise ChemicalStateError('A polymer context requires a typed RDKit Mol, not a SMILES string')
    mol = Chem.Mol(value)
    if not mol.GetNumAtoms():
        raise ChemicalStateError('Empty polymer context')
    port_by_id = {}
    for port in ports:
        if not isinstance(port, dict):
            raise ChemicalStateError('Polymer ports must be explicit metadata records')
        identifier, external = port.get('id'), port.get('external_id')
        anchor, order = port.get('anchor_map'), port.get('bond_order')
        if (not isinstance(identifier, str) or not identifier or
                not isinstance(external, str) or not external or
                not isinstance(anchor, int) or isinstance(anchor, bool) or anchor < 1 or
                isinstance(order, bool) or order not in (1, 1.5, 2, 3) or
                port.get('status', 'open') != 'open'):
            raise ChemicalStateError('Invalid polymer continuation metadata')
        if identifier in port_by_id:
            raise ChemicalStateError('Duplicate polymer continuation ID')
        port_by_id[identifier] = port
    real = [a for a in mol.GetAtoms() if a.GetAtomicNum() != 0]
    stubs = [a for a in mol.GetAtoms() if a.GetAtomicNum() == 0]
    if not real:
        raise ChemicalStateError('A polymer context must contain real atoms')
    maps = [a.GetAtomMapNum() for a in real]
    if not all(maps) or len(maps) != len(set(maps)):
        raise ChemicalStateError('Polymer context real atoms require globally unique positive maps')
    if any(not a.GetNoImplicit() or a.GetNumExplicitHs() for a in real):
        raise ChemicalStateError('Polymer context requires explicit hydrogen atoms and NoImplicit on every real atom')
    seen = set()
    for atom in stubs:
        if (atom.GetAtomMapNum() or atom.GetIsotope() or atom.GetFormalCharge() or
                atom.GetNumRadicalElectrons() or not atom.GetNoImplicit() or atom.GetDegree() != 1 or
                not atom.HasProp('_PolymerBoundaryPort') or not atom.HasProp('_PolymerExternalInstance')):
            raise ChemicalStateError('Untrusted or chemically active polymer boundary stub')
        identifier = atom.GetProp('_PolymerBoundaryPort')
        if identifier in seen or identifier not in port_by_id:
            raise ChemicalStateError('Stub and polymer continuation IDs do not match')
        seen.add(identifier)
        port = port_by_id[identifier]
        neighbor = atom.GetNeighbors()[0]
        bond = mol.GetBondBetweenAtoms(atom.GetIdx(), neighbor.GetIdx())
        if (neighbor.GetAtomicNum() == 0 or neighbor.GetAtomMapNum() != port['anchor_map'] or
                atom.GetProp('_PolymerExternalInstance') != port['external_id'] or
                bond.GetBondTypeAsDouble() != port['bond_order']):
            raise ChemicalStateError('Stub anchor, external instance or bond order does not match the continuation')
    if seen != set(port_by_id):
        raise ChemicalStateError('Every open continuation must have exactly one matching stub')
    original = [(a.GetAtomMapNum(), a.GetIsotope(), a.GetFormalCharge(), a.GetNumRadicalElectrons())
                for a in real]
    try:
        with rdBase.BlockLogs():
            Chem.SanitizeMol(mol)
    except Exception as exc:
        raise ChemicalStateError('Invalid polymer window; expand context if aromaticity/valence is unresolved') from exc
    current = [(a.GetAtomMapNum(), a.GetIsotope(), a.GetFormalCharge(), a.GetNumRadicalElectrons())
               for a in mol.GetAtoms() if a.GetAtomicNum() != 0]
    if current != original:
        raise ChemicalStateError('Sanitization changed real atom identity, formal charge or radicals')
    _check_atomic_electrons(mol, omit_stubs=True)
    components = _connected_metadata(mol, omit_stubs=True)
    _check_component_policy(components, policy, state_scope=state_scope, mol=mol)
    if state_scope == 'ordinary':
        paired = normalize_ordinary_pairs(mol, check_remaining=False)
        if paired['adjustments']:
            raise ChemicalStateError('Ordinary adjacent electronic pairs must be normalized before state admission')
    return {'policy': policy, 'state_scope':state_scope, 'atom_count': len(real), 'boundary_stub_count': len(stubs),
            'net_charge': sum(c['net_charge'] for c in components),
            'formal_unpaired_electrons': sum(c['formal_unpaired_electrons'] for c in components),
            'components': components, 'ports': list(port_by_id.values()),
            'inventory_scope': 'materialized_real_atoms_only; external polymer remains unexpanded',
            'spin': 'not_inferred_from_graph'}


def context_atom_inventory(value, ports, *, policy='restricted_ions'):
    validate_context_molecule(value, ports, policy=policy, state_scope='representation')
    return Counter((a.GetSymbol(), a.GetIsotope(), a.GetAtomMapNum())
                   for a in value.GetAtoms() if a.GetAtomicNum() != 0)


def context_charge_inventory(value, ports, *, policy='restricted_ions'):
    return validate_context_molecule(value, ports, policy=policy, state_scope='representation')['net_charge']


def context_electron_inventory(value, ports, *, policy='restricted_ions'):
    validate_context_molecule(value, ports, policy=policy, state_scope='representation')
    return sum(a.GetAtomicNum() - a.GetFormalCharge()
               for a in value.GetAtoms() if a.GetAtomicNum() != 0)


def _molecules(values):
    if isinstance(values, (str, Chem.Mol)):
        values = [values]
    return [parse_molecule(v) for v in values]


def assign_global_maps(values, *, start=1, reserved_maps=()):
    """Assign unique positive maps to every atom, preserving supplied maps.

    Inputs may be a single SMILES/Mol or an iterable; the result is always a
    list in input order. Isotopic and ordinary explicit H are mapped too.
    Existing duplicate maps and maps already reserved outside the supplied
    mixture are errors, rather than silently renumbered source identities.
    """
    if not isinstance(start, int) or isinstance(start, bool) or start < 1:
        raise ChemicalStateError('start must be a positive integer')
    reserved = set(reserved_maps)
    if any(not isinstance(x, int) or isinstance(x, bool) or x < 1 for x in reserved):
        raise ChemicalStateError('reserved maps must be positive integers')
    mols = _molecules(values)
    existing = [a.GetAtomMapNum() for m in mols for a in m.GetAtoms() if a.GetAtomMapNum()]
    if len(existing) != len(set(existing)):
        raise ChemicalStateError('Atom maps collide within or between supplied species')
    if set(existing) & reserved:
        raise ChemicalStateError('A supplied atom map collides with an externally reserved map')
    used = reserved | set(existing)
    candidate = start
    for mol in mols:
        for atom in mol.GetAtoms():
            if atom.GetAtomMapNum():
                continue
            while candidate in used:
                candidate += 1
            atom.SetAtomMapNum(candidate)
            used.add(candidate)
            candidate += 1
    return [Chem.MolToSmiles(m, canonical=True, isomericSmiles=True) for m in mols]


def atom_inventory(values):
    """Counter of (element, isotope, atom-map); isotopes of H are retained."""
    return Counter((a.GetSymbol(), a.GetIsotope(), a.GetAtomMapNum())
                   for m in _molecules(values) for a in m.GetAtoms())


def charge_inventory(values):
    """Total formal charge of a whole mixture, without adding counterions."""
    return sum(a.GetFormalCharge() for m in _molecules(values) for a in m.GetAtoms())


def electron_inventory(values):
    """Total electrons corresponding to nuclear charges and net charge."""
    return sum(a.GetAtomicNum() - a.GetFormalCharge()
               for m in _molecules(values) for a in m.GetAtoms())


def ion_pair_metadata(values, pairs):
    """Validate optional ion-pair annotations without adding chemical bonds.

    Each pair contains two global atom maps, one on each of two oppositely
    charged connected components. Association is an input annotation only;
    neither Coulomb energy, solvation nor a bound minimum is inferred. The
    caller must invalidate/revalidate the annotation after a chemical event;
    it must not assume the same pairing survives a reaction.
    """
    mols = _molecules(values)
    if not mols:
        raise ChemicalStateError('Ion pairing needs a nonempty mixture')
    combined = Chem.Mol(mols[0])
    for mol in mols[1:]:
        combined = Chem.CombineMols(combined, mol)
    info = validate_molecule(combined, policy='restricted_ions', state_scope='representation')
    atoms = list(combined.GetAtoms())
    maps = [a.GetAtomMapNum() for a in atoms]
    if not all(maps) or len(maps) != len(set(maps)):
        raise ChemicalStateError('Ion-pair anchors require globally unique positive maps for all atoms')
    by_map = {}
    for component_index, component in enumerate(info['components']):
        for mapping in component['atom_maps']:
            by_map[mapping] = component_index
    seen = set()
    result = []
    for pair in pairs:
        if (not isinstance(pair, (list, tuple)) or len(pair) != 2 or
                any(not isinstance(x, int) or isinstance(x, bool) or x < 1 for x in pair)):
            raise ChemicalStateError('Each ion-pair annotation requires two positive atom maps')
        anchors = tuple(sorted(pair))
        if anchors in seen:
            raise ChemicalStateError('Duplicate ion-pair annotation')
        seen.add(anchors)
        if any(anchor not in by_map for anchor in anchors):
            raise ChemicalStateError('Ion-pair anchor is absent from the mixture')
        indices = [by_map[anchor] for anchor in anchors]
        if indices[0] == indices[1]:
            raise ChemicalStateError('An ion pair requires two distinct connected components')
        components = [info['components'][i] for i in indices]
        if components[0]['net_charge'] * components[1]['net_charge'] >= 0:
            raise ChemicalStateError('Ion-pair components must have opposite nonzero net charges')
        result.append({'anchors': list(anchors), 'status': 'associated_annotation',
                       'components': [{'atom_maps': sorted(c['atom_maps']),
                                       'net_charge': c['net_charge']} for c in components],
                       'covalent_bond_created': False,
                       'binding_energy': None,
                       'note': 'Explicit association only; revalidate after a reaction'})
    return result


def _mapped_smiles(mol):
    return Chem.MolToSmiles(mol, canonical=True, isomericSmiles=True)


def _unmapped_smiles(mol):
    copy = Chem.Mol(mol)
    for atom in copy.GetAtoms():
        atom.SetAtomMapNum(0)
    return _mapped_smiles(copy)


def _component_invariants(mol):
    """Sigma connectivity, atom identities, and per-component charge/radicals."""
    components = Chem.GetMolFrags(mol, asMols=False)
    return (tuple((a.GetAtomicNum(), a.GetIsotope(), a.GetAtomMapNum()) for a in mol.GetAtoms()),
            tuple(sorted(tuple(sorted((b.GetBeginAtomIdx(), b.GetEndAtomIdx()))) for b in mol.GetBonds())),
            tuple(sorted((tuple(sorted(c)), sum(mol.GetAtomWithIdx(i).GetFormalCharge() for i in c),
                          sum(mol.GetAtomWithIdx(i).GetNumRadicalElectrons() for i in c)) for c in components)))


def _sanitized_candidate(rw, invariants):
    try:
        mol = rw.GetMol()
        with rdBase.BlockLogs():
            Chem.SanitizeMol(mol)
        if _component_invariants(mol) != invariants:
            return None
        # Do not silently admit an impossible valence/radical Lewis contributor.
        validate_molecule(mol, policy='restricted_ions', state_scope='representation')
        return mol
    except (ChemicalStateError, ValueError, RuntimeError):
        return None


def normalize_acid_resonance(mol):
    """Canonical neutral carboxylic-acid contributor; keep every H on its O.

    C(O-)=O(H)+ and C(=O)-OH differ only in electron placement. This
    identity helper is not a chemical event, proton transfer, or energy well.
    """
    rw = Chem.RWMol(mol)
    for c in mol.GetAtoms():
        if c.GetSymbol() != 'C' or c.GetFormalCharge() or c.GetNumRadicalElectrons():
            continue
        minus = [a for a in c.GetNeighbors() if a.GetSymbol() == 'O' and
                 a.GetFormalCharge() == -1 and a.GetDegree() == 1 and
                 not a.GetNumRadicalElectrons() and
                 mol.GetBondBetweenAtoms(c.GetIdx(), a.GetIdx()).GetBondTypeAsDouble() == 1]
        plus = [a for a in c.GetNeighbors() if a.GetSymbol() == 'O' and
                a.GetFormalCharge() == 1 and not a.GetNumRadicalElectrons() and
                mol.GetBondBetweenAtoms(c.GetIdx(), a.GetIdx()).GetBondTypeAsDouble() == 2 and
                any(n.GetSymbol() == 'H' for n in a.GetNeighbors())]
        if len(minus) == len(plus) == 1:
            for o, order in ((minus[0], Chem.BondType.DOUBLE), (plus[0], Chem.BondType.SINGLE)):
                rw.GetAtomWithIdx(o.GetIdx()).SetFormalCharge(0)
                rw.GetBondBetweenAtoms(c.GetIdx(), o.GetIdx()).SetBondType(order)
    return rw.GetMol()


def _local_resonance(mol, invariants):
    """Yield conservative radical-pi shifts and neutral oxo Lewis drawings.

    A•-B=C <-> A=B-C• moves one formal radical and changes no sigma connection.
    S=O <-> [S+]-[O-] and C=O <-> [C+]-[O-] preserve component charge,
    radicals, sigma connectivity, and electron count. The
    generator is deliberately local and does not claim an exhaustive electronic
    structure model. Stereochemically specified centers/bonds are skipped.
    """
    base = Chem.Mol(mol)
    with rdBase.BlockLogs():
        Chem.Kekulize(base, clearAromaticFlags=True)
    for atom in base.GetAtoms():
        if not atom.GetNumRadicalElectrons():
            continue
        if atom.GetChiralTag() != Chem.ChiralType.CHI_UNSPECIFIED:
            continue
        for first in atom.GetBonds():
            if first.GetBondType() != Chem.BondType.SINGLE or first.GetBondDir() != Chem.BondDir.NONE:
                continue
            middle = first.GetOtherAtom(atom)
            if middle.GetChiralTag() != Chem.ChiralType.CHI_UNSPECIFIED:
                continue
            for second in middle.GetBonds():
                if second.GetBondType() != Chem.BondType.DOUBLE or second.GetStereo() != Chem.BondStereo.STEREONONE:
                    continue
                dest = second.GetOtherAtom(middle)
                if dest.GetIdx() == atom.GetIdx() or dest.GetNumRadicalElectrons():
                    continue
                if dest.GetChiralTag() != Chem.ChiralType.CHI_UNSPECIFIED:
                    continue
                rw = Chem.RWMol(base)
                rw.GetBondBetweenAtoms(atom.GetIdx(), middle.GetIdx()).SetBondType(Chem.BondType.DOUBLE)
                rw.GetBondBetweenAtoms(middle.GetIdx(), dest.GetIdx()).SetBondType(Chem.BondType.SINGLE)
                rw.GetAtomWithIdx(atom.GetIdx()).SetNumRadicalElectrons(atom.GetNumRadicalElectrons() - 1)
                rw.GetAtomWithIdx(dest.GetIdx()).SetNumRadicalElectrons(1)
                candidate = _sanitized_candidate(rw, invariants)
                if candidate is not None:
                    yield candidate
    for bond in base.GetBonds():
        left, right = bond.GetBeginAtom(), bond.GetEndAtom()
        if {left.GetSymbol(), right.GetSymbol()} == {'C', 'O'}:
            carbon, oxygen = (left, right) if left.GetSymbol() == 'C' else (right, left)
            if (carbon.GetNumRadicalElectrons() or oxygen.GetNumRadicalElectrons()
                    or oxygen.GetDegree() != 1
                    or carbon.GetChiralTag() != Chem.ChiralType.CHI_UNSPECIFIED
                    or bond.GetStereo() != Chem.BondStereo.STEREONONE):
                continue
            if (bond.GetBondType() == Chem.BondType.DOUBLE and
                    carbon.GetFormalCharge() == oxygen.GetFormalCharge() == 0):
                order, cq, oq = Chem.BondType.SINGLE, 1, -1
            elif (bond.GetBondType() == Chem.BondType.SINGLE and
                    carbon.GetFormalCharge() == 1 and oxygen.GetFormalCharge() == -1):
                order, cq, oq = Chem.BondType.DOUBLE, 0, 0
            else:
                continue
            rw = Chem.RWMol(base)
            rw.GetBondBetweenAtoms(carbon.GetIdx(), oxygen.GetIdx()).SetBondType(order)
            rw.GetAtomWithIdx(carbon.GetIdx()).SetFormalCharge(cq)
            rw.GetAtomWithIdx(oxygen.GetIdx()).SetFormalCharge(oq)
            candidate = _sanitized_candidate(rw, invariants)
            if candidate is not None:
                yield candidate
            continue
        if {left.GetSymbol(), right.GetSymbol()} != {'S', 'O'}:
            continue
        sulfur, oxygen = (left, right) if left.GetSymbol() == 'S' else (right, left)
        if sulfur.GetNumRadicalElectrons() or oxygen.GetNumRadicalElectrons():
            continue
        if bond.GetBondType() == Chem.BondType.DOUBLE and sulfur.GetFormalCharge() < 2 and oxygen.GetFormalCharge() == 0:
            order, sq, oq = Chem.BondType.SINGLE, sulfur.GetFormalCharge() + 1, -1
        elif bond.GetBondType() == Chem.BondType.SINGLE and sulfur.GetFormalCharge() > 0 and oxygen.GetFormalCharge() == -1:
            order, sq, oq = Chem.BondType.DOUBLE, sulfur.GetFormalCharge() - 1, 0
        else:
            continue
        rw = Chem.RWMol(base)
        rw.GetBondBetweenAtoms(sulfur.GetIdx(), oxygen.GetIdx()).SetBondType(order)
        rw.GetAtomWithIdx(sulfur.GetIdx()).SetFormalCharge(sq)
        rw.GetAtomWithIdx(oxygen.GetIdx()).SetFormalCharge(oq)
        candidate = _sanitized_candidate(rw, invariants)
        if candidate is not None:
            yield candidate


def canonical_key(value, *, resonance=True, max_forms=128):
    """Return map-free and mapped graph keys, plus bounded resonance forms.

    The graph keys retain isotope, formal component charge, and formal radical
    count. A mapped key also retains each original atom map. Spin, electronic
    manifold, and O2 term are separate: use ``electronic_state_key`` or retain
    these labels alongside the key. Distinct keys after truncation do not prove
    that two graphs are non-equivalent.
    """
    if not isinstance(max_forms, int) or isinstance(max_forms, bool) or max_forms < 1:
        raise ChemicalStateError('max_forms must be a positive integer')
    mol = parse_molecule(value)
    validate_molecule(mol, policy='restricted_ions', state_scope='representation')
    if resonance:
        mol = normalize_acid_resonance(mol)
        # RDKit's resonance supplier can enumerate a different bounded set for
        # the same mapped graph when atom or bond insertion order differs.
        # Rebuild *ordinary* molecules from their canonical mapped graph to
        # fix both orders before enumeration. parse_molecule rejects typed
        # polymer stubs; their port-preserving service is separate.
        mol = parse_molecule(_mapped_smiles(mol))
    invariants = _component_invariants(mol)
    initial = _mapped_smiles(mol)
    seen = {initial: mol}
    queue = deque([mol]) if resonance else deque()
    truncated = False
    while queue and not truncated:
        current = queue.popleft()
        with rdBase.BlockLogs():
            supplier = Chem.ResonanceMolSupplier(current, 0, max_forms + 1)
            standard = list(supplier)
        for candidate in list(standard) + list(_local_resonance(current, invariants)):
            candidate = normalize_acid_resonance(candidate)
            if _component_invariants(candidate) != invariants:
                continue
            mapped = _mapped_smiles(candidate)
            if mapped in seen:
                continue
            if len(seen) >= max_forms:
                truncated = True
                break
            seen[mapped] = candidate
            queue.append(candidate)
    mapped_forms = sorted(seen)
    unmapped_forms = sorted({_unmapped_smiles(x) for x in seen.values()})
    return {'key': unmapped_forms[0], 'mapped_key': mapped_forms[0],
            'selected_smiles': unmapped_forms[0], 'mapped_selected_smiles': mapped_forms[0],
            'resonance_forms': mapped_forms, 'forms_count': len(mapped_forms),
            'resonance_truncated': truncated,
            'resonance_scope': 'RDKit Lewis forms plus local radical-pi and carbon/sulfur-oxo drawings; not an exhaustive electronic-structure calculation'}


def electronic_state_key(graph_key, *, kind='ordinary', spin=None, term=None, manifold=None):
    """Compose a separate electronic identity without inferring any labels."""
    if not isinstance(graph_key, str) or not graph_key:
        raise ChemicalStateError('A non-empty graph key is required')
    return json.dumps([graph_key, kind, spin, term, manifold],
                      ensure_ascii=True, separators=(',', ':'))
