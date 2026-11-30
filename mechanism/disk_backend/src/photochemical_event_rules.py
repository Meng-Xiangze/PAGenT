"""Local chromophore photon/state event specifications.

Each photon creates one formal localized excitation; this graph notation is
not an excited-state eigenfunction, measured excitation energy, or proof of
a stable intermediate. The typed-Mol interface also accepts validated
polymer-context ``*`` stubs without ever using them as reactive centers.
"""
import json
from contextvars import ContextVar

from rdkit import Chem
from .chemical_state import canonical_key, parse_molecule, validate_molecule, normalize_ordinary_pairs
from .generic_radical_rules import generate_context_specs
from .stereo_policy import stereo_edits_for, apply_bond_stereo_edits


SUPPORTED_HALOGENS = frozenset(('F', 'Cl', 'Br'))
rule_skip_sink = ContextVar('pagent_rule_skip_sink', default=None)


def observe_rule_skip(row):
    """Record one rule that declined to emit an event. Without a sink, store nothing."""
    sink = rule_skip_sink.get()
    if sink is not None:
        sink(row)

SOURCES = {
    'carbonyl': {'url': ['https://pubmed.ncbi.nlm.nih.gov/18154378/',
                         'https://pubmed.ncbi.nlm.nih.gov/27539710/'],
                 'scope': 'Formamide and ester model photophysics; polymer site and alpha-cleavage surface remain pending.'},
    'carbon_halogen': {'doi': ['10.1063/5.0282223', '10.1021/acs.jpca.0c02800', '10.1021/jp970846y'],
        'scope': 'Model substrates exhibit C–Cl/C–Br photofragments and F loss in selected fluorinated molecules. This does not establish spectral access or a direct channel in another substrate.'},
    'halogen_halogen': {'doi': ['10.1016/S0009-2614(99)00393-0', '10.1063/1.463285', '10.1063/1.1410977', '10.1063/1.1615951'],
        'scope': 'Model photofragment experiments cover F2, Cl2, Br2 and BrCl, not universal spectral access or yields for other halogen pairs.'},
    'peroxide': {'doi': ['10.1063/1.458081', '10.1021/acs.jpca.5c00762', '10.1021/acs.jpca.1c07785'],
                 'scope': 'H2O2 and alkyl hydroperoxide absorption into a repulsive O–O sigma-star state cleaves the O–O bond in the same event.'},
    'disulfide': {'doi': ['10.1063/1.466881', '10.1002/app.1965.070091025'],
                  'scope': ('Dimethyl disulfide at 248 nm undergoes direct S–S scission to two thiyl radicals. '
                            'The same one-photon cut is the model for other neutral organic disulfides and for an '
                            'S–S bond in a polymer backbone or crosslink. A thioether or a thiol has no S–S bond '
                            'and is not this channel.')},
    'alkene': {'doi': ['10.1021/jp907111u', '10.1063/1.1807378'],
               'scope': 'Excited 1,3-butadiene is the conjugated nonaromatic model (Levine and Martínez). Isolated ethylene absorption is a vacuum-UV excitation and is not emitted.'},
}
NORRISH_CC = {'grade': 'literature',
    'doi': ['10.1002/1439-7641(20010518)2:5<273::aid-cphc273>3.0.co;2-h'],
    'scope': 'Ketone Norrish I C–C alpha cleavage of the excited carbonyl (acetone S1, Diau, Kötting and Zewail).'}
NORRISH_ACYL_O = {'grade': 'literature',
    'doi': ['10.1063/1.3020761',
            '10.1002/1439-7641(20010518)2:5<273::aid-cphc273>3.0.co;2-h'],
    'scope': 'Acyl C–O alpha cleavage is measured for methyl formate at 193.3 nm (Lee: CH3O + HCO). The same edit on other esters extends that model. Ketone C–C cleavage is separate. C–H alpha cleavage is not emitted.'}
BETA_CLEAVAGE = {'grade': 'literature',
    'doi': ['10.1021/ja00244a032', '10.1021/jo00288a019', '10.1021/jp805593m',
            '10.1021/cr300177k', '10.1021/acs.jpca.4c03615'],
    'scope': ('S1/T1 carbonyl diradical only. Breaks the bond beta to the '
              'carbonyl carbon. When the alpha atom is carbon, Y is O, S, Cl, '
              'Br, I, or a resonance-stabilised carbon. When the alpha atom is '
              'O or N, the beta bond is O–R or N–R and R is not hydrogen. H and '
              'F on carbon, and a plain alkyl carbon alpha, are not emitted. '
              'Ground-state carbonyls are not emitted. Alpha cleavage is a '
              'separate step and is enumerated as well.')}


def _conjugated_alkene(mol, left, right):
    """True when a nonaromatic C=C is conjugated through one single bond."""
    def extended(atom, partner):
        for bond in atom.GetBonds():
            nxt = bond.GetOtherAtom(atom)
            if nxt.GetIdx() == partner or bond.GetBondTypeAsDouble() != 1:
                continue
            if nxt.GetIsAromatic():
                return True
            for other in nxt.GetBonds():
                if other.GetOtherAtom(nxt).GetIdx() == atom.GetIdx():
                    continue
                if other.GetIsAromatic() or other.GetBondTypeAsDouble() >= 2:
                    return True
        return False
    return extended(mol.GetAtomWithIdx(left), right) or extended(mol.GetAtomWithIdx(right), left)


def _excited_carbonyl_pair(mol, sites):
    """Return (carbon, oxygen) while the drawing is still the C•–O• single bond."""
    bymap = {atom.GetAtomMapNum(): atom.GetIdx() for atom in mol.GetAtoms() if _real(atom)}
    if len(sites) != 2 or any(site not in bymap for site in sites):
        return None
    i, j = bymap[sites[0]], bymap[sites[1]]
    symbols = {mol.GetAtomWithIdx(i).GetSymbol(), mol.GetAtomWithIdx(j).GetSymbol()}
    if symbols != {'C', 'O'}:
        return None
    carbon = i if mol.GetAtomWithIdx(i).GetSymbol() == 'C' else j
    oxygen = j if carbon == i else i
    bond = mol.GetBondBetweenAtoms(carbon, oxygen)
    if (bond is None or bond.GetBondTypeAsDouble() != 1
            or mol.GetAtomWithIdx(carbon).GetNumRadicalElectrons() != 1
            or mol.GetAtomWithIdx(oxygen).GetNumRadicalElectrons() != 1):
        return None
    return carbon, oxygen


def _carbonyl_h_abstraction_allowed(mol, spec):
    """One hydrogen atom moves onto an excited center.

    Intermolecular transfer and every intramolecular distance are kept,
    including the Norrish II 1,5 (gamma) abstraction. Distance is not a filter.
    """
    hydrogens = []
    for edit in spec.get('physical_edits', ()):
        for index in edit['atoms']:
            if mol.GetAtomWithIdx(index).GetSymbol() == 'H' and index not in hydrogens:
                hydrogens.append(index)
    if len(hydrogens) != 1:
        return False
    donor = acceptor = None
    hydrogen = hydrogens[0]
    for edit in spec['physical_edits']:
        if hydrogen not in edit['atoms']:
            continue
        other = next(index for index in edit['atoms'] if index != hydrogen)
        if edit['before'] and not edit['after']:
            donor = other
        elif not edit['before'] and edit['after']:
            acceptor = other
    return donor is not None and acceptor is not None


def _resonance_stabilized_carbon(leaving, anchor):
    """Carbon Y• is benzylic, allylic, or next to C=C, aryl or C=O.

    Y itself is saturated. The pi atom is a neighbour, so a plain alkyl
    carbon, a vinylic carbon and a phenyl radical are not included.
    """
    if leaving.GetSymbol() != 'C' or leaving.GetIsAromatic():
        return False
    if any(bond.GetBondTypeAsDouble() != 1 for bond in leaving.GetBonds()):
        return False
    for neighbor in leaving.GetNeighbors():
        if neighbor.GetIdx() == anchor:
            continue
        if neighbor.GetIsAromatic():
            return True
        for bond in neighbor.GetBonds():
            if bond.GetOtherAtom(neighbor).GetIdx() == leaving.GetIdx():
                continue
            if (bond.GetIsAromatic() or bond.GetOtherAtom(neighbor).GetIsAromatic()
                    or bond.GetBondTypeAsDouble() >= 2):
                return True
    return False


def _excited_carbonyl_cleavages(mol, sites, maps):
    """Norrish I and beta cleavage of an S1/T1 carbonyl diradical only.

    The C•–O• single-bond drawing is required, so a ground-state carbonyl
    does not enter. Beta cleavage is not the generic radical template.
    """
    pair = _excited_carbonyl_pair(mol, sites)
    if pair is None:
        return
    carbon, oxygen = pair
    for leaving in mol.GetAtomWithIdx(carbon).GetNeighbors():
        if leaving.GetIdx() == oxygen or not _real(leaving):
            continue
        bond = mol.GetBondBetweenAtoms(carbon, leaving.GetIdx())
        if bond is None or bond.GetBondTypeAsDouble() != 1:
            continue
        symbol = leaving.GetSymbol()
        if symbol not in ('C', 'O'):
            continue
        y = leaving.GetIdx()
        acyl_oxygen = symbol == 'O'
        yield {'rule_id': 'photo.excited_carbonyl_alpha_cleavage', 'rule_version': 1,
            'family': 'excited carbonyl alpha cleavage', 'event_kind': 'bond_reaction',
            'source_atom_maps': maps,
            'physical_edits': [{'atoms': [carbon, y], 'before': 1, 'after': 0}],
            'electronic_representation_edits': [{'atoms': [carbon, oxygen], 'before': 1, 'after': 2}],
            'resonance_edits': [], 'charge_edits': [],
            'radical_edits': [{'atom': oxygen, 'map': maps[oxygen], 'before': 1, 'after': 0},
                              {'atom': y, 'map': maps[y], 'before': 0, 'after': 1}],
            'site_maps': list(sites), 'photons': 0, 'source_excitation_consumed': True,
            'product_state_policy': 'ordinary_products_spin_unresolved',
            'excited_state_label': 'S1/T1',
            'event_operations': ['bond_cleavage', 'electronic_representation_change'],
            'elementary_status': ('excited carbonyl alpha cleavage (S1/T1); acyl C–O measured for methyl formate'
                                  if acyl_oxygen else
                                  'excited carbonyl alpha cleavage (S1/T1); ketone C–C'),
            'evidence': dict(NORRISH_ACYL_O if acyl_oxygen else NORRISH_CC)}
    for alpha in mol.GetAtomWithIdx(carbon).GetNeighbors():
        if alpha.GetIdx() == oxygen or alpha.GetSymbol() not in ('C', 'O', 'N') or not _real(alpha):
            continue
        link = mol.GetBondBetweenAtoms(carbon, alpha.GetIdx())
        if link is None or link.GetBondTypeAsDouble() != 1:
            continue
        if any(bond.GetBondTypeAsDouble() != 1 for bond in alpha.GetBonds()):
            continue
        hetero_alpha = alpha.GetSymbol() in ('O', 'N')
        for leaving in alpha.GetNeighbors():
            if leaving.GetIdx() == carbon or not _real(leaving):
                continue
            xb = mol.GetBondBetweenAtoms(alpha.GetIdx(), leaving.GetIdx())
            if xb is None or xb.GetBondTypeAsDouble() != 1:
                continue
            symbol = leaving.GetSymbol()
            if leaving.GetNumRadicalElectrons() or leaving.GetFormalCharge():
                continue
            if symbol == 'H':
                continue
            if not hetero_alpha and symbol not in ('O', 'S', 'Cl', 'Br', 'I') and not _resonance_stabilized_carbon(leaving, alpha.GetIdx()):
                continue
            x = leaving.GetIdx()
            atomic = symbol in ('Cl', 'Br', 'I') and leaving.GetDegree() == 1
            yield {'rule_id': 'photo.excited_carbonyl_beta_cleavage', 'rule_version': 1,
                'family': 'excited carbonyl beta cleavage', 'event_kind': 'bond_reaction',
                'source_atom_maps': maps,
                'physical_edits': [{'atoms': [carbon, alpha.GetIdx()], 'before': 1, 'after': 2},
                                   {'atoms': [alpha.GetIdx(), x], 'before': 1, 'after': 0}],
                'electronic_representation_edits': [], 'resonance_edits': [], 'charge_edits': [],
                'radical_edits': [{'atom': carbon, 'map': maps[carbon], 'before': 1, 'after': 0},
                                  {'atom': x, 'map': maps[x], 'before': 0, 'after': 1}],
                'site_maps': list(sites), 'photons': 0, 'source_excitation_consumed': True,
                'product_state_policy': 'ordinary_products_spin_unresolved',
                'documented_photo_atomic_channel': atomic,
                'excited_state_label': 'S1/T1',
                'event_operations': ['bond_cleavage', 'bond_order_change'],
                'elementary_status': 'excited carbonyl beta cleavage (S1/T1); one photochemical step',
                'evidence': dict(BETA_CLEAVAGE)}


def _real(atom):
    return atom.GetSymbol() != '*'


def _mapped(mol):
    maps = [a.GetAtomMapNum() for a in mol.GetAtoms() if _real(a)]
    if not all(maps) or len(maps) != len(set(maps)):
        raise ValueError('Excitation requires unique positive real atom maps')
    if any(not _real(a) and (a.GetAtomMapNum() or not a.HasProp('_PolymerBoundaryPort'))
           for a in mol.GetAtoms()):
        raise ValueError('Only typed continuation stubs are permitted')
    return [a.GetAtomMapNum() for a in mol.GetAtoms()]


def _copy_kekule(mol):
    result = Chem.Mol(mol)
    Chem.Kekulize(result, clearAromaticFlags=True)
    representation = []
    for old in mol.GetBonds():
        a, b = old.GetBeginAtomIdx(), old.GetEndAtomIdx()
        new = result.GetBondBetweenAtoms(a, b)
        if old.GetBondTypeAsDouble() != new.GetBondTypeAsDouble():
            representation.append({'atoms': [a, b], 'before': old.GetBondTypeAsDouble(),
                                   'after': new.GetBondTypeAsDouble()})
    return result, representation


def _photo_absorption_form_specs(mol):
    """Return photon events on one neutral closed-shell Lewis drawing.

    Only an individual neutral closed-shell connected component is eligible.
    ``resonance_edits`` align aromatic Kekule notation. A carbonyl uses a
    formal excited-state drawing; peroxide and disulfide absorption cleave
    the O-O or S-S bond.
    """
    if not isinstance(mol, Chem.Mol):
        raise TypeError('Typed Mol required')
    maps = _mapped(mol)
    kekule, resonance = _copy_kekule(mol)
    component_of = {}
    allowed = {}
    for number, indices in enumerate(Chem.GetMolFrags(mol, asMols=False)):
        real = [mol.GetAtomWithIdx(i) for i in indices if _real(mol.GetAtomWithIdx(i))]
        radical = any(a.GetNumRadicalElectrons() for a in real)
        allowed[number] = (bool(real) and sum(a.GetFormalCharge() for a in real) == 0
                           and not radical
                           and not (len(real) == 2 and all(a.GetSymbol() == 'O' for a in real)))
        if radical:
            observe_rule_skip({
                'code': 'photo_absorption_forbidden_radical',
                'rule_id': 'photo.absorption',
                'family': 'photon absorption',
                'atom_maps': sorted(a.GetAtomMapNum() for a in real if a.GetAtomMapNum()),
                'photons': 1,
                'message': 'Photon absorption is not generated for a radical-bearing molecule.',
            })
        for i in indices:
            component_of[i] = number
    result = []
    for bond in kekule.GetBonds():
        a, b = bond.GetBeginAtomIdx(), bond.GetEndAtomIdx()
        left, right = kekule.GetAtomWithIdx(a), kekule.GetAtomWithIdx(b)
        if not (_real(left) and _real(right)) or not allowed[component_of[a]]:
            continue
        # Remote compensating charges do not invalidate a neutral molecule,
        # but the supported local chromophore itself must use its neutral
        # Lewis drawing. Equivalent C+/S+--O- forms are aligned below.
        if left.GetFormalCharge() or right.GetFormalCharge():
            continue
        pair = {left.GetSymbol(), right.GetSymbol()}
        value = bond.GetBondTypeAsDouble()
        if value == 1 and left.GetSymbol() == right.GetSymbol() == 'O':
            chromophore, kind = 'peroxide', 'localized_peroxide_excited'
            representation = []
            physical = [{'atoms': [a, b], 'before': 1, 'after': 0}]
            radicals = [{'atom': i, 'map': maps[i], 'before': 0, 'after': 1} for i in (a, b)]
        elif value == 1 and left.GetSymbol() == right.GetSymbol() == 'S':
            chromophore, kind = 'disulfide', 'localized_disulfide_excited'
            representation = []
            physical = [{'atoms': [a, b], 'before': 1, 'after': 0}]
            radicals = [{'atom': i, 'map': maps[i], 'before': 0, 'after': 1} for i in (a, b)]
        elif value == 1 and (('C' in pair and bool(pair & SUPPORTED_HALOGENS))
                             or pair <= SUPPORTED_HALOGENS):
            chromophore = 'carbon_halogen' if 'C' in pair else 'halogen_halogen'
            kind = 'direct_halogen_photohomolysis'
            representation = []
            physical = [{'atoms': [a, b], 'before': 1, 'after': 0}]
            radicals = [{'atom': i, 'map': maps[i], 'before': 0, 'after': 1} for i in (a, b)]
        elif (value == 2 and left.GetSymbol() == right.GetSymbol() == 'C'
              and not mol.GetAtomWithIdx(a).GetIsAromatic()
              and not mol.GetAtomWithIdx(b).GetIsAromatic()
              and not mol.GetBondBetweenAtoms(a, b).GetIsAromatic()
              and _conjugated_alkene(kekule, a, b)):
            chromophore, kind = 'alkene', 'localized_alkene_excited'
            representation = [{'atoms': [a, b], 'before': 2, 'after': 1}]
            physical = []
            radicals = [{'atom': i, 'map': maps[i], 'before': 0, 'after': 1} for i in (a, b)]
        elif value == 2 and pair == {'C', 'O'}:
            # Norrish-type reactions (Norrish I/II) are treated stepwise in this
            # rule library; their first step is usually this carbonyl excitation
            # to the C•–O• diradical, followed by ordinary local radical steps
            # (e.g. alpha/beta cleavage, intramolecular H abstraction). In this
            # system, 'Norrish-type intermediate' refers to this excited carbonyl
            # diradical.
            chromophore, kind = 'carbonyl', 'localized_carbonyl_excited'
            representation = [{'atoms': [a, b], 'before': 2, 'after': 1}]
            physical = []
            radicals = [{'atom': i, 'map': maps[i], 'before': 0, 'after': 1} for i in (a, b)]
        else:
            continue
        # Only include Kekule alignment from the actually excited component.
        align = [x for x in resonance if component_of[x['atoms'][0]] == component_of[a]]
        result.append({'rule_id': 'photo.absorption.' + chromophore, 'rule_version': 2,
            'family': ({'peroxide': 'peroxide photodissociation',
                        'disulfide': 'disulfide photohomolysis',
                        'carbon_halogen': 'C–halogen photohomolysis',
                        'halogen_halogen': 'halogen–halogen photohomolysis',
                        'alkene': 'alkene electronic excitation'}.get(chromophore,
                        'carbonyl electronic excitation')), 'event_kind': 'photon_absorption',
            'kind': kind, 'site_maps': [maps[a], maps[b]], 'excitation_bond_maps': [maps[a], maps[b]],
            'source_atom_maps': maps, 'physical_edits': physical, 'resonance_edits': align,
            'electronic_representation_edits': representation, 'radical_edits': radicals,
            'charge_edits': [], 'photons': 1, 'physical_event': True,
            **({'documented_photo_atomic_channel': True} if kind == 'direct_halogen_photohomolysis' else {}),
            'event_operations': (['photon_absorption', 'bond_cleavage'] if physical else
                                 ['photon_absorption', 'electronic_representation_change']),
            'elementary_status': ('peroxide photodissociation (S1/T1, dissociative σ*)'
                                  if chromophore == 'peroxide' else
                                  'disulfide photohomolysis (S1/T1, dissociative σ*)'
                                  if chromophore == 'disulfide' else
                                  'S1/T1 absorption' if chromophore in ('carbonyl', 'alkene') else
                                  'direct halogen photohomolysis'),
            **({'excited_spin': 'S1/T1', 'excited_manifold': 'S1/T1'}
               if chromophore in ('carbonyl', 'alkene') else {}),
            'evidence': {'grade': 'model_photophysics', **SOURCES[chromophore]},
            **stereo_edits_for(mol, align + representation + physical)})
    return result


def photo_absorption_specs(mol):
    """Generate locally equivalent absorption from neutral Lewis forms.

    A connected molecule may contain compensating formal charges; actual
    nonzero component charge or any unpaired electron forbids absorption.
    A radical-bearing component records photo_absorption_forbidden_radical.
    C+-O- single-bond drawings are also examined in the locally
    equivalent double-bond notation, with the redrawing explicitly recorded.
    """
    if not isinstance(mol, Chem.Mol):
        raise TypeError('Typed Mol required')
    from .site_focus import generator_relevant
    if not generator_relevant('excitation'):
        return []
    result = _photo_absorption_form_specs(mol)
    maps = _mapped(mol)
    for bond in mol.GetBonds():
        left, right = bond.GetBeginAtom(), bond.GetEndAtom()
        if bond.GetBondTypeAsDouble() != 1 or not (_real(left) and _real(right)):
            continue
        if left.GetSymbol() == 'O' and right.GetSymbol() == 'C':
            oxygen, center = left, right
        elif right.GetSymbol() == 'O' and left.GetSymbol() == 'C':
            oxygen, center = right, left
        else:
            continue
        if (oxygen.GetFormalCharge() != -1 or center.GetFormalCharge() < 1 or
            oxygen.GetNumRadicalElectrons() or center.GetNumRadicalElectrons() or oxygen.GetDegree() != 1):
            continue
        a, b = center.GetIdx(), oxygen.GetIdx()
        rw = Chem.RWMol(mol)
        rw.GetBondBetweenAtoms(a, b).SetBondType(Chem.BondType.DOUBLE)
        rw.GetAtomWithIdx(a).SetFormalCharge(center.GetFormalCharge() - 1)
        rw.GetAtomWithIdx(b).SetFormalCharge(0)
        redraw = rw.GetMol()
        try:
            Chem.SanitizeMol(redraw)
        except (ValueError, RuntimeError):
            continue
        for spec in _photo_absorption_form_specs(redraw):
            if set(spec['site_maps']) != {maps[a], maps[b]}:
                continue
            spec['resonance_edits'] = [{'atoms': [a, b], 'before': 1, 'after': 2}] + spec['resonance_edits']
            spec['resonance_charge_edits'] = [
                {'atom': a, 'map': maps[a], 'before': center.GetFormalCharge(),
                 'after': center.GetFormalCharge() - 1},
                {'atom': b, 'map': maps[b], 'before': -1, 'after': 0}]
            spec['reactant_representation'] = 'equivalent local C-O Lewis drawing'
            result.append(spec)
    return result


def _photo_chemical_form_specs(mol, state, *, reactant_mols=None):
    """Local chemistry for one explicit excitation/resonance drawing."""
    if not isinstance(mol, Chem.Mol):
        raise TypeError('Typed Mol required')
    maps = _mapped(mol)
    bymap = {a.GetAtomMapNum(): a.GetIdx() for a in mol.GetAtoms() if _real(a)}
    sites = state.get('site_maps') or state.get('excitation_site', {}).get('atom_maps', [])
    if len(sites) != 2 or any(x not in bymap for x in sites):
        return []
    a, b = (bymap[x] for x in sites)
    result = []
    kind = state.get('kind')
    multiple = reactant_mols is not None and len(reactant_mols) > 1
    if kind == 'localized_carbonyl_excited' and not multiple:
        result.extend(_excited_carbonyl_cleavages(mol, sites, maps))
    # Local radical rules still apply to an explicitly excited pair.
    # Carbonyl alpha and beta cleavage are the dedicated events above, so the
    # generic beta-scission template is not also applied to that diradical.
    if kind in ('localized_carbonyl_excited', 'localized_alkene_excited',
                'localized_aromatic_excited', 'localized_other_pi_excited'):
        active = set(state.get('active_radical_maps') or sites)
        for spec in generate_context_specs(reactant_mols if reactant_mols is not None else [mol],
                                           _from_resonance=True):
            if spec['family'] not in ('H atom abstraction', 'atom abstraction',
                                      'radical addition to pi bond', 'beta scission'):
                continue
            if kind == 'localized_carbonyl_excited' and spec['family'] == 'beta scission':
                continue
            if kind == 'localized_carbonyl_excited' and spec['family'] == 'H atom abstraction':
                if _excited_carbonyl_pair(mol, sites) is None or not _carbonyl_h_abstraction_allowed(mol, spec):
                    continue
            used_radicals = {e['map'] for e in spec.get('radical_edits', ())
                             if e['before'] == 1 and e['after'] == 0}
            if not used_radicals.intersection(active):
                continue
            is_beta = spec['family'] == 'beta scission'
            atomic_h = is_beta and any(
                mol.GetAtomWithIdx(e['atom']).GetSymbol() == 'H' and e['after'] == 1
                and any(edit['after'] == 0 and e['atom'] in edit['atoms'] and
                        maps[next(i for i in edit['atoms'] if i != e['atom'])] in sites
                        for edit in spec['physical_edits'])
                for e in spec.get('radical_edits', ()))
            evidence = {'grade': 'structural_template',
                         'scope': 'Local radical edits on the explicitly excited structure.'}
            result.append({**spec, 'rule_id': 'photo.local_' + spec['family'].replace(' ', '_'),
                'rule_version': 2, 'event_kind': 'bond_reaction', 'photons': 0,
                'electronic_representation_edits': [], 'resonance_edits': [],
                'source_excitation_consumed': True, 'site_maps': list(sites),
                'product_state_policy': 'ordinary_products_spin_unresolved' if is_beta else None,
                'documented_photo_atomic_channel': atomic_h,
                'elementary_status': 'excited-center local reaction candidate; surface and barrier pending',
                'evidence': evidence})
    return result


def photo_resonance_forms(mol, *, max_forms=32):
    """Enumerate conservative mapped radical-pi redrawings on typed Mols.

    Each result keeps the source atom order and typed-port properties. No
    sigma connection, atom, isotope, formal charge or radical count changes;
    these are graphical alignments, never extra chemical steps or photons.
    """
    if not isinstance(mol, Chem.Mol) or max_forms < 1:
        raise ValueError('A typed Mol and positive form limit are required')
    maps = _mapped(mol)
    base, _ = _copy_kekule(mol)
    def signature(m):
        return (tuple((min(b.GetBeginAtomIdx(), b.GetEndAtomIdx()),
                       max(b.GetBeginAtomIdx(), b.GetEndAtomIdx()), b.GetBondTypeAsDouble())
                      for b in sorted(m.GetBonds(), key=lambda x:(min(x.GetBeginAtomIdx(), x.GetEndAtomIdx()),
                                                                  max(x.GetBeginAtomIdx(), x.GetEndAtomIdx())))),
                tuple((a.GetFormalCharge(), a.GetNumRadicalElectrons()) for a in m.GetAtoms()))
    original_sigma = {tuple(sorted((b.GetBeginAtomIdx(), b.GetEndAtomIdx()))) for b in mol.GetBonds()}
    seen = {signature(base)}; forms = [base]; queue = [base]; truncated = False
    while queue and not truncated:
        current = queue.pop(0)
        for atom in current.GetAtoms():
            if not _real(atom) or atom.GetNumRadicalElectrons() != 1 or atom.GetChiralTag() != Chem.ChiralType.CHI_UNSPECIFIED:
                continue
            a = atom.GetIdx()
            for first in atom.GetBonds():
                b_atom = first.GetOtherAtom(atom); b = b_atom.GetIdx()
                if not _real(b_atom) or first.GetBondTypeAsDouble() != 1 or first.GetBondDir() != Chem.BondDir.NONE:
                    continue
                for second in b_atom.GetBonds():
                    c_atom = second.GetOtherAtom(b_atom); c = c_atom.GetIdx()
                    if (c == a or not _real(c_atom) or c_atom.GetNumRadicalElectrons() or
                        second.GetBondTypeAsDouble() != 2 or second.GetStereo() != Chem.BondStereo.STEREONONE or
                        c_atom.GetChiralTag() != Chem.ChiralType.CHI_UNSPECIFIED):
                        continue
                    rw = Chem.RWMol(current)
                    rw.GetBondBetweenAtoms(a, b).SetBondType(Chem.BondType.DOUBLE)
                    rw.GetBondBetweenAtoms(b, c).SetBondType(Chem.BondType.SINGLE)
                    rw.GetAtomWithIdx(a).SetNumRadicalElectrons(0)
                    rw.GetAtomWithIdx(c).SetNumRadicalElectrons(1)
                    candidate = rw.GetMol()
                    try:
                        Chem.SanitizeMol(candidate)
                    except (ValueError, RuntimeError):
                        continue
                    if ({tuple(sorted((x.GetBeginAtomIdx(), x.GetEndAtomIdx()))) for x in candidate.GetBonds()} != original_sigma or
                        any(candidate.GetAtomWithIdx(i).GetAtomMapNum() != maps[i] for i in range(len(maps))) or
                        sum(x.GetFormalCharge() for x in candidate.GetAtoms()) != sum(x.GetFormalCharge() for x in mol.GetAtoms()) or
                        sum(x.GetNumRadicalElectrons() for x in candidate.GetAtoms()) != sum(x.GetNumRadicalElectrons() for x in mol.GetAtoms())):
                        continue
                    key = signature(candidate)
                    if key in seen:
                        continue
                    if len(forms) >= max_forms:
                        truncated = True
                        break
                    seen.add(key); forms.append(candidate); queue.append(candidate)
                if truncated:
                    break
            if truncated:
                break
    result = []
    for form in forms:
        edits = []
        for old in mol.GetBonds():
            a, b = old.GetBeginAtomIdx(), old.GetEndAtomIdx()
            new = form.GetBondBetweenAtoms(a, b)
            if old.GetBondTypeAsDouble() != new.GetBondTypeAsDouble():
                edits.append({'atoms': [a, b], 'before': old.GetBondTypeAsDouble(),
                              'after': new.GetBondTypeAsDouble()})
        radical_edits = [{'atom': i, 'map': maps[i], 'before': a.GetNumRadicalElectrons(),
                          'after': form.GetAtomWithIdx(i).GetNumRadicalElectrons()}
                         for i, a in enumerate(mol.GetAtoms())
                         if a.GetNumRadicalElectrons() != form.GetAtomWithIdx(i).GetNumRadicalElectrons()]
        result.append({'mol': form, 'resonance_edits': edits,
                       'resonance_radical_edits': radical_edits,
                       'resonance_truncated': truncated})
    return result


def photo_chemical_specs(mol, state, *, reactant_mols=None):
    """Chemistry from one excitation and, optionally, another real reactant.

    For multiple participants ``mol`` is their ordered concatenation and
    ``reactant_mols`` contains the same typed source graphs in that order.
    Output indices always refer to this concatenated source. Every participant
    must occur in the actual chemical edit, and an active radical belonging to
    the excited source must be involved. No second photon is assumed.
    """
    from .site_focus import generator_relevant
    if not generator_relevant('chemistry'):
        return []
    if reactant_mols is not None:
        if not all(isinstance(m, Chem.Mol) for m in reactant_mols) or not 1 <= len(reactant_mols) <= 2:
            raise ValueError('One or two typed reactant Mols are required')
        combined = Chem.Mol(reactant_mols[0])
        for part in reactant_mols[1:]:
            combined = Chem.CombineMols(combined, part)
        if (_mapped(mol) != _mapped(combined) or
            Chem.MolToSmiles(mol) != Chem.MolToSmiles(combined)):
            raise ValueError('Source does not match the ordered concatenation of reactant Mols')
    if state.get('kind') in ('localized_peroxide_excited', 'localized_disulfide_excited'):
        # Absorption already cleaves the O–O or S–S bond. There is no second step.
        return []
    sizes = [m.GetNumAtoms() for m in reactant_mols] if reactant_mols is not None else [mol.GetNumAtoms()]
    sites = set(state.get('site_maps') or state.get('excitation_site', {}).get('atom_maps', ()))
    source_maps = _mapped(mol)
    offsets = [0]
    for size in sizes:
        offsets.append(offsets[-1] + size)
    owners = [i for i in range(len(sizes)) if sites and sites <= set(source_maps[offsets[i]:offsets[i+1]])]
    if len(owners) != 1:
        return []
    excited_owner = owners[0]
    result = []
    for form in photo_resonance_forms(mol):
        active = [form['mol'].GetAtomWithIdx(i).GetAtomMapNum()
                  for i in range(offsets[excited_owner], offsets[excited_owner+1])
                  if _real(form['mol'].GetAtomWithIdx(i)) and
                     form['mol'].GetAtomWithIdx(i).GetNumRadicalElectrons()]
        form_state = {**state, 'active_radical_maps': active}
        if reactant_mols is None:
            form_reactants = None
        elif len(sizes) == 1:
            form_reactants = [form['mol']]
        else:
            form_reactants = []
            for index in range(len(sizes)):
                rw = Chem.RWMol(form['mol'])
                for atom_index in reversed(range(form['mol'].GetNumAtoms())):
                    if not offsets[index] <= atom_index < offsets[index+1]:
                        rw.RemoveAtom(atom_index)
                part = rw.GetMol()
                Chem.SanitizeMol(part)
                form_reactants.append(part)
        for spec in _photo_chemical_form_specs(form['mol'], form_state, reactant_mols=form_reactants):
            all_edits = (form['resonance_edits'] + spec.get('electronic_representation_edits', []) +
                         spec.get('physical_edits', []))
            result.append({**spec, 'resonance_edits': form['resonance_edits'],
                           'resonance_radical_edits': form['resonance_radical_edits'],
                           'resonance_truncated': form['resonance_truncated'],
                           **stereo_edits_for(mol, all_edits)})
    return result


_RESONANCE_ORDERS = {1.0, 1.5, 2.0}
_MAX_RESONANCE_FORMS = 16


def _bond_signature(mol):
    return tuple(sorted(
        (min(bond.GetBeginAtomIdx(), bond.GetEndAtomIdx()),
         max(bond.GetBeginAtomIdx(), bond.GetEndAtomIdx()),
         bond.GetBondTypeAsDouble())
        for bond in mol.GetBonds()))


def _edited_atom_indices(spec):
    atoms = set()
    for field in ('initial_representation_edits', 'resonance_edits',
                  'electronic_representation_edits', 'physical_edits'):
        for edit in spec.get(field) or []:
            atoms.update(edit.get('atoms') or [])
    return atoms


def _conjugated_atoms(mol, seeds):
    """Rings that contain an edited atom, including fused neighbors."""
    rings = [set(ring) for ring in Chem.GetSymmSSSR(mol)]
    chosen = [ring for ring in rings if ring & seeds]
    changed = True
    while changed:
        changed = False
        for ring in rings:
            if ring in chosen:
                continue
            if any(ring & other for other in chosen):
                chosen.append(ring)
                changed = True
    atoms = set().union(*chosen) if chosen else set(seeds)
    return atoms


def _same_outside(original, form, affected):
    if form.GetNumAtoms() != original.GetNumAtoms():
        return False
    for index in range(original.GetNumAtoms()):
        left, right = original.GetAtomWithIdx(index), form.GetAtomWithIdx(index)
        if (left.GetAtomMapNum() != right.GetAtomMapNum() or
                left.GetFormalCharge() != right.GetFormalCharge() or
                left.GetNumRadicalElectrons() != right.GetNumRadicalElectrons() or
                left.GetAtomicNum() != right.GetAtomicNum()):
            return False
    for bond in original.GetBonds():
        a, b = bond.GetBeginAtomIdx(), bond.GetEndAtomIdx()
        other = form.GetBondBetweenAtoms(a, b)
        if other is None:
            return False
        if a in affected and b in affected:
            if other.GetBondTypeAsDouble() not in _RESONANCE_ORDERS:
                return False
            continue
        if other.GetBondTypeAsDouble() != bond.GetBondTypeAsDouble():
            return False
    return True


def _bond_order_equivalents(mol, seeds):
    """Aromatic and Kekulé drawings of the edited rings, in a fixed order."""
    affected = _conjugated_atoms(mol, seeds)
    found = {}

    def add(form):
        if form is None or not _same_outside(mol, form, affected):
            return
        found.setdefault(_bond_signature(form), form)

    add(mol)
    kekule = Chem.Mol(mol)
    try:
        Chem.Kekulize(kekule, clearAromaticFlags=True)
        add(kekule)
    except (ValueError, RuntimeError):
        kekule = None
    source = kekule if kekule is not None else Chem.Mol(mol)
    try:
        supplier = Chem.ResonanceMolSupplier(source, Chem.KEKULE_ALL, _MAX_RESONANCE_FORMS)
        for form in supplier:
            add(form)
            if len(found) >= _MAX_RESONANCE_FORMS:
                break
    except (ValueError, RuntimeError):
        pass
    return [found[key] for key in sorted(found)]


def _resonance_order_mismatch(exc):
    if not isinstance(exc, ValueError) or not exc.args or not isinstance(exc.args[0], tuple):
        return False
    detail = exc.args[0]
    if len(detail) < 4 or detail[1] != 'bond precondition mismatch':
        return False
    edit, actual = detail[2], detail[3]
    return edit.get('before') in _RESONANCE_ORDERS and actual in _RESONANCE_ORDERS


def apply_spec(mol, spec):
    """Apply indexed notation and physical edits to a copy; never add H.

    Aromatic 1.5 and the Kekulé assignments of the same rings are the same
    representation. If a recorded edit was drawn on one of them, try the
    others before rejecting the event.
    """
    try:
        return _apply_spec_exact(mol, spec)
    except ValueError as exc:
        if not _resonance_order_mismatch(exc):
            raise
        seeds = _edited_atom_indices(spec)
        if not seeds:
            raise
        for form in _bond_order_equivalents(mol, seeds):
            if _bond_signature(form) == _bond_signature(mol):
                continue
            try:
                return _apply_spec_exact(form, spec)
            except ValueError as again:
                if not _resonance_order_mismatch(again):
                    raise
        raise exc


def _apply_spec_exact(mol, spec):
    rw = Chem.RWMol(mol)
    apply_bond_stereo_edits(rw, spec)
    bond_types = {1: Chem.BondType.SINGLE, 2: Chem.BondType.DOUBLE,
                  3: Chem.BondType.TRIPLE, 1.5: Chem.BondType.AROMATIC}
    def charge_changes(field):
        for edit in spec.get(field, []):
            i = edit.get('atom', edit.get('source_index'))
            atom = rw.GetAtomWithIdx(i)
            if atom.GetFormalCharge() != edit['before']:
                raise ValueError('Charge precondition mismatch')
            atom.SetFormalCharge(edit['after'])
    def radical_changes(field):
        for edit in spec.get(field, []):
            i = edit.get('atom', edit.get('source_index'))
            atom = rw.GetAtomWithIdx(i)
            if atom.GetNumRadicalElectrons() != edit['before']:
                raise ValueError('Radical precondition mismatch')
            atom.SetNumRadicalElectrons(edit['after'])
    for field in ('initial_representation_edits', 'resonance_edits', 'electronic_representation_edits', 'physical_edits'):
        edits = spec.get(field, [])
        if field == 'initial_representation_edits':
            # Kekulé alignment replaces aromatic bonds with explicit bond orders.
            # Their atoms must also leave the aromatic representation before a
            # subsequent physical edit can open the ring.
            for edit in edits:
                if edit['before'] == 1.5 and edit['after'] != 1.5:
                    for i in edit['atoms']:
                        rw.GetAtomWithIdx(i).SetIsAromatic(False)
        if field == 'resonance_edits' and any(e['before'] == 1.5 for e in edits):
            aromatic_atoms = {i for edit in edits if edit['before'] == 1.5 for i in edit['atoms']}
            for i in aromatic_atoms:
                rw.GetAtomWithIdx(i).SetIsAromatic(False)
            for bond in rw.GetBonds():
                if bond.GetBeginAtomIdx() in aromatic_atoms and bond.GetEndAtomIdx() in aromatic_atoms:
                    bond.SetIsAromatic(False)
        for edit in edits:
            a, b = edit['atoms']; bond = rw.GetBondBetweenAtoms(a, b)
            before = bond.GetBondTypeAsDouble() if bond else 0
            if before != edit['before']:
                raise ValueError((field, 'bond precondition mismatch', edit, before))
            if bond:
                rw.RemoveBond(a, b)
            if edit['after']:
                rw.AddBond(a, b, bond_types[edit['after']])
        if field == 'resonance_edits':
            charge_changes('resonance_charge_edits')
            radical_changes('resonance_radical_edits')
    charge_changes('charge_edits')
    radical_changes('radical_edits')
    for i in spec.get('stereo_center_indices', []):
        rw.GetAtomWithIdx(i).SetChiralTag(Chem.ChiralType.CHI_UNSPECIFIED)
    for edit in spec.get('stereo_edits', []):
        i = edit.get('atom', edit.get('source_index'))
        if edit.get('after') != 'CHI_UNSPECIFIED':
            raise ValueError('Unsupported stereochemical reassignment')
        rw.GetAtomWithIdx(i).SetChiralTag(Chem.ChiralType.CHI_UNSPECIFIED)
    return rw.GetMol()


def complete_ordinary_spec(source, spec):
    """Close allowed adjacent electron pairs inside this event, never as a step.

    The raw proposed drawing and each pairing adjustment stay in metadata;
    existing net edit fields replay the actual ordinary product exactly.
    """
    raw=apply_spec(source,spec)
    paired=normalize_ordinary_pairs(raw)
    if not paired['adjustments']:return spec
    final=paired['mol']
    notation={k:spec.get(k,[]) for k in ('initial_representation_edits','resonance_edits',
        'resonance_charge_edits','resonance_radical_edits','electronic_representation_edits')}
    baseline=apply_spec(source,notation)
    physical=[]
    edges={tuple(sorted((b.GetBeginAtomIdx(),b.GetEndAtomIdx()))) for m in (baseline,final) for b in m.GetBonds()}
    for a,b in sorted(edges):
        old=baseline.GetBondBetweenAtoms(a,b);new=final.GetBondBetweenAtoms(a,b)
        before=old.GetBondTypeAsDouble() if old else 0;after=new.GetBondTypeAsDouble() if new else 0
        if before!=after:physical.append({'atoms':[a,b],'before':before,'after':after})
    result={**spec,'physical_edits':physical,'ordinary_pairing_adjustments':paired['adjustments'],
        'ordinary_state_policy':paired['policy']}
    for field,method in [('charge_edits','GetFormalCharge'),('radical_edits','GetNumRadicalElectrons')]:
        result[field]=[{'atom':i,'map':a.GetAtomMapNum(),'before':getattr(a,method)(),
            'after':getattr(final.GetAtomWithIdx(i),method)()} for i,a in enumerate(baseline.GetAtoms())
            if getattr(a,method)()!=getattr(final.GetAtomWithIdx(i),method)()]
    if not (result['physical_edits'] or result['charge_edits'] or result['radical_edits']):
        from .chemical_state import ChemicalStateError
        raise ChemicalStateError('Ordinary electronic pairing cancels the proposed chemical event')
    result.update(stereo_edits_for(source,notation['initial_representation_edits']+
        notation['resonance_edits']+notation['electronic_representation_edits']+physical))
    return result


def photo_state(graph, *, kind, site_maps, parent=None, spin='singlet',
                manifold='Sn_unresolved', origin=None):
    """Build a serialized coarse state from an already validated full graph."""
    validate_molecule(graph, state_scope='excited')
    identity = canonical_key(graph)
    key = json.dumps(['local-photo-v1', kind, spin, graph, manifold, list(site_maps)],
                     separators=(',', ':'), ensure_ascii=True)
    return {'state_key': key, 'kind': kind, 'graph': graph, 'spin': spin,
            'manifold': manifold, 'site_maps': list(site_maps),
            'excitation_site': {'atom_maps': list(site_maps)},
            'parent_ground_species': parent, 'excitation_energy': None,
            'state_offset_kJ_mol': None, 'origin_event_family': origin,
            'resonance_forms': [{'graph': g} for g in identity['resonance_forms']],
            'resonance_truncated': identity['resonance_truncated'],
            'electronic_assignment_status': 'candidate; surface and energy pending',
            'meaning': 'Formal graph/electronic-state bookkeeping, not a computed eigenstate.'}
