"""Translate one pool operation into a small, atom-aligned DFT model."""
from rdkit import Chem

from .calculations import ELEMENTS

from dft.protocol import REACTION as PROTOCOL, SIDES, matches_geometry, molecule, profile
METHOD = 'RKS B3LYP-D3(BJ)/def2-SVP, gas, singlet, grid 2'


def proposed(args):
    from .session import load_kernel
    load_kernel()
    from .structure_definition import define_structure
    from .pool_step import check_written_step

    params = Chem.SmilesParserParams()
    params.parseName = params.allowCXSMILES = False
    mol = Chem.MolFromSmiles(args['mapped_smiles'], params)
    if not mol or any(a.GetIsotope() for a in mol.GetAtoms()):
        raise ValueError('Use plain SMILES without isotopes')
    state = {}
    _, problems = define_structure(state, dict(name='model', mapped_smiles=args['mapped_smiles']))
    if problems:
        raise ValueError(problems[0]['message'])
    step = check_written_step(state, dict(rule_id=args['rule_id'], atom_roles=args['atom_roles'],
                                          direction=args.get('direction'), committed=True))
    if step['status'] != 'accepted':
        raise ValueError(step.get('message') or step.get('reason_code', 'Invalid elementary step'))
    if len(step['before']['molecules']) != len(state['material_pool']['molecules']):
        raise ValueError('Include only participating molecules')
    return step


def label(step):
    """Name the model from its actual participating molecules, without pool IDs."""
    from .endpoints import graph
    return ' → '.join(' + '.join(sorted(Chem.MolToSmiles(graph(m)) for m in step[k]['molecules']))
                      for k in ('before', 'after'))


def _side(view):
    from pagent_engine.material_pool import _is_neutral_o2
    elements, bonds, state, frames = {}, {}, {}, {}
    for m in view['molecules']:
        if m.get('electronic_state') or _is_neutral_o2(m):
            raise ValueError('Electronic terms and surface crossings need a different model')
        if m.get('open_sites'):
            raise ValueError('Use a capped model')
        for a in m['atoms']:
            n = a['number']
            if a['element'] not in ELEMENTS or n in elements:
                raise ValueError('Unsupported or repeated atom')
            elements[n] = a['element']
            charge, radicals = a.get('formal_charge', 0), a.get('unpaired_electrons', 0)
            if charge or radicals:
                state[n] = (charge, radicals)
            for i in range(a.get('hydrogen', 0)):
                h = (n, i)
                elements[h] = 'H'
                bonds[frozenset([n, h])] = 1
            if 'tetrahedral' in a:
                frames[n] = list(a['tetrahedral']) + [(n, i) for i in range(a.get('hydrogen', 0))]
        for b in m['bonds']:
            bonds[frozenset(b['atoms'])] = b['order']
    return elements, bonds, state, frames


def _align_hydrogen(elements, other, bonds, state, frames):
    """The pool may materialize one counted H or absorb it at a new site."""
    if elements == other:
        return bonds, state, frames
    lost, new = elements.keys() - other.keys(), other.keys() - elements.keys()
    if (len(lost) != 1 or len(new) != 1 or elements[next(iter(lost))] != 'H'
            or other[next(iter(new))] != 'H' or not any(isinstance(h, tuple) for h in lost | new)
            or any(elements[n] != other[n] for n in elements.keys() & other.keys())):
        raise ValueError('Ambiguous transferred atoms. Use explicitly mapped H')
    old, fresh = next(iter(lost)), next(iter(new))

    def remap(n):
        return old if n == fresh else n
    return ({frozenset(map(remap, pair)): order for pair, order in bonds.items()},
            {remap(n): v for n, v in state.items()},
            {n: list(map(remap, refs)) for n, refs in frames.items()})


def _double_bonds(molecules, bonds, index):
    """Use the lower-ranked ligand at each end for an order-independent calculation key."""
    from pagent_engine.material_pool import double_frames

    def choose(i, j, ligand):
        refs = [index[n] for bond in bonds if i in bond for n in bond if n not in (i, j)]
        if index[ligand] not in refs or len(refs) > 2:
            raise ValueError('Invalid double-bond stereo frame')
        return min(refs)

    frames = []
    for mol in molecules:
        for i, j, a, b, same in double_frames(mol):
            first, second = choose(i, j, a), choose(j, i, b)
            same ^= (first != index[a]) ^ (second != index[b])
            if index[i] > index[j]:
                i, j, first, second = j, i, second, first
            frames.append([index[i], index[j], first, second, same])
    return sorted(frames)


def model(step, *, atom_order=None):
    """Canonicalize the joint graph, retaining each side's charge, radicals and parity."""
    if step.get('electron'):
        raise ValueError('A free-electron exchange is outside the fixed-electron DFT path model.')
    if step.get('photo') or step.get('absorbed_photons'):
        raise ValueError('A ground-state path cannot model photon absorption or excited-state dynamics')
    elements, left, lstate, lframes = _side(step['before'])
    other, right, rstate, rframes = _side(step['after'])
    right, rstate, rframes = _align_hydrogen(elements, other, right, rstate, rframes)
    if len(elements) < 3:
        raise ValueError('A reaction path needs at least 3 atoms including H')
    if left == right:
        raise ValueError('Reaction models require distinct mapped bonds')
    if not step['rule_id'].startswith('primitive.'):
        raise ValueError('Use a primitive rule')
    def surface(state):
        return sum(c for c, _ in state.values()), sum(s for _, s in state.values())
    charge, spin = surface(lstate)
    if surface(rstate) != (charge, spin) or abs(charge) > 1 or spin not in (0, 1) or (spin and charge):
        raise ValueError('One conserved closed-shell singlet (charge 0 or ±1) or neutral doublet required')
    g = Chem.RWMol()

    def atom(symbol, label=0):
        a = Chem.Atom(symbol)
        a.SetNoImplicit(True)
        a.SetIsotope(label)
        return g.AddAtom(a)
    ids = {n: atom(el) for n, el in elements.items()}
    for n in lstate.keys() | rstate.keys():
        c, s = lstate.get(n, (0, 0))
        d, t = rstate.get(n, (0, 0))
        g.GetAtomWithIdx(ids[n]).SetAtomMapNum(1 + (((c+8)*17+d+8)*2+s)*2+t)
    for pair in left.keys() | right.keys():
        center = atom('*', int(left.get(pair, 0) * 10 + right.get(pair, 0)))
        for n in pair:
            g.AddBond(center, ids[n], Chem.BondType.SINGLE)
    g.UpdatePropertyCache(strict=False)
    rank = Chem.CanonicalRankAtoms(g)
    ordered = sorted(ids, key=lambda n: rank[ids[n]])
    if atom_order is not None:
        # A counted H can acquire its first pool number on transfer.
        added = next(iter(other.keys() - elements.keys()), None)
        for n in ordered:
            label = added if n not in other and isinstance(added, int) else n
            atom_order.append(label if isinstance(label, int) else f'H@{label[0]}.{label[1]+1}')
    index = {n: i for i, n in enumerate(ordered)}
    spec = dict(rule_id=step['rule_id'], elements=[elements[n] for n in ordered])
    states = {}
    for side, bonds, state, frames in [('reactants', left, lstate, lframes),
                                        ('products', right, rstate, rframes)]:
        spec[side] = sorted([*sorted(index[n] for n in pair), order] for pair, order in bonds.items())
        stereo = []
        for n, refs in frames.items():
            if len(refs) != 4 or set(refs) != {i for pair in bonds if n in pair for i in pair if i != n}:
                raise ValueError('Incomplete tetrahedral frame')
            order = [index[i] for i in refs]
            parity = sum(a > b for i, a in enumerate(order) for b in order[i+1:]) % 2
            stereo.append([index[n], parity])
        initial = side == 'reactants'
        doubles = _double_bonds(step['before' if initial else 'after']['molecules'], bonds, index)
        if state or stereo or doubles:
            states[side] = dict(atoms=sorted([index[n], *v] for n, v in state.items()), stereo=sorted(stereo))
            if doubles:
                states[side]['double_bonds'] = doubles
    if states:
        spec.update(states=states, charge=charge, multiplicity=1 + spin)
    return spec


def _identify(elements, xyz):
    from rdkit.Chem import rdDetermineBonds
    m = Chem.RWMol()
    conf = Chem.Conformer(len(elements))
    for symbol, point in zip(elements, xyz, strict=True):
        conf.SetAtomPosition(m.AddAtom(Chem.Atom(symbol)), point)
    m.AddConformer(conf)
    rdDetermineBonds.DetermineBonds(m, charge=0, useVdw=True, covFactor=1.25)
    if any(a.GetFormalCharge() or a.GetNumRadicalElectrons() for a in m.GetAtoms()):
        raise ValueError('Endpoint changed electronic assignment')
    edges = sorted([*sorted((b.GetBeginAtomIdx(), b.GetEndAtomIdx())), b.GetBondTypeAsDouble()]
                   for b in m.GetBonds())
    return edges, Chem.MolToSmiles(Chem.RemoveHs(m), isomericSmiles=False)


def _energy(data, atoms, *, unstable=False):
    import math
    import numpy as np
    xyz = np.asarray(data['xyz_angstrom'])
    if xyz.shape != (len(atoms), 3) or not np.isfinite(xyz).all():
        raise ValueError('Invalid geometry')
    linear = np.linalg.matrix_rank(xyz - xyz.mean(axis=0), tol=1e-5) == 1
    freqs = np.asarray(data['frequencies_cm1'])
    count = 0 if len(atoms) == 1 else 3 * len(atoms) - 6 + int(linear)
    if (freqs.shape != (count,) or not np.isfinite(freqs).all() or
            (freqs == 0).any() or (freqs < 0).sum() != int(unstable)
            or not 0 <= data['max_gradient_Eh_per_bohr'] <= 0.00045
            or not math.isfinite(data['energy_Eh'])):
        raise ValueError('Unresolved stationary point')
    return data['energy_Eh']


def _matches(mol, xyz):
    """Only connectivity and handedness are inferred from XYZ, never formal spin or charges."""
    from rdkit.Chem import rdDetermineBonds
    observed = Chem.RWMol()
    conf = Chem.Conformer(mol.GetNumAtoms())
    for atom, coord in zip(mol.GetAtoms(), xyz, strict=True):
        conf.SetAtomPosition(observed.AddAtom(Chem.Atom(atom.GetSymbol())), coord)
    observed.AddConformer(conf)
    rdDetermineBonds.DetermineConnectivity(observed, useVdw=True, covFactor=1.25)

    def pairs(m):
        return {frozenset((b.GetBeginAtomIdx(), b.GetEndAtomIdx())) for b in m.GetBonds()}
    if pairs(observed) != pairs(mol):
        return False
    return matches_geometry(mol, conf)


def _assign(spec, xyz):
    if not spec.get('states'):
        edges, smiles = _identify(spec['elements'], xyz)
        matches = [s for s in SIDES if spec[s] == edges]
    else:
        matches = [s for s in SIDES if _matches(molecule(spec, s), xyz)]
    if len(matches) != 1:
        raise ValueError('IRC endpoint does not uniquely match a declared atom-mapped side')
    side, = matches
    return side, Chem.MolToSmiles(Chem.RemoveHs(molecule(spec, side)))


def _descent(end, spec, side, energy):
    import numpy as np
    elements = spec['elements']
    r = end['relaxation']
    original, other = r['original'], r['alternative']
    mode = np.asarray(original['imaginary_mode'])
    initial = _energy(original, elements, unstable=True)
    if (r['selected_sign'] not in (-1, 1) or r['max_displacement_angstrom'] != 0.18
            or mode.shape != (len(elements), 3) or not np.isfinite(mode).all() or not mode.any()
            or not end['energy_Eh'] <= _energy(other, elements) < initial < energy
            or any(_assign(spec, p['xyz_angstrom'])[0] != side for p in (original, other))):
        raise ValueError('Endpoint descent failed to preserve a downhill reaction')
    return dict(original_imaginary_cm1=round(min(original['frequencies_cm1']), 2),
                minima_cm1=[round(min(p['frequencies_cm1']), 2) for p in (end, other)],
                lowering_kJ_mol=round((original['energy_Eh'] - end['energy_Eh']) * 2625.49964, 2))


def _isolated_energy(parts, spec, side):
    """Each isolated reference must be exactly one of the mapped components."""
    import math
    mapping = []
    mols = Chem.GetMolFrags(molecule(spec, side), asMols=True, fragsMolAtomMapping=mapping)
    expected = dict(zip(mapping, mols, strict=True))
    energies = []
    for part in parts:
        ids = tuple(part['indices'])
        if not ids or any(type(i) is not int for i in ids) or ids not in expected:
            raise ValueError('Invalid or repeated isolated molecule')
        mol = expected.pop(ids)
        energies.append(_energy(part, [spec['elements'][i] for i in ids]))
        if (part.get('charge', 0) != Chem.GetFormalCharge(mol)
                or part.get('spin', 0) != sum(a.GetNumRadicalElectrons() for a in mol.GetAtoms())
                or not _matches(mol, part['xyz_angstrom'])):
            raise ValueError('Isolated fragment state or structure changed')
        part['smiles'] = Chem.MolToSmiles(Chem.RemoveHs(mol))
    if expected:
        raise ValueError('Incomplete set of isolated molecules')
    return math.fsum(energies)


def verify(spec, result):
    """Assign IRC branches by atom identity. Derive evidence only from numerical output."""
    import numpy as np
    elements = spec['elements']
    legacy = result['protocol'] == 'reaction-irc-v1'
    if ((not legacy and result['protocol'] not in ('reaction-irc-v2', 'reaction-irc-v3', PROTOCOL))
            or result['method'] != profile(spec)[1] or result['source'] != '自算'
            or result['kind'] != 'reaction' or result['spin'] != spec.get('multiplicity', 1) - 1
            or result['charge'] != spec.get('charge', 0)
            or result.get('medium', 'gas') != spec.get('medium', 'gas')
            or [el for el, _ in result['start_angstrom']] != elements):
        raise ValueError('Unexpected reaction calculation')

    saddle = result['stationary']
    energy = _energy(saddle, elements, unstable=True)
    if min(saddle['frequencies_cm1']) > -50:
        raise ValueError('Weak saddle mode')
    ends = result['endpoints']
    if sorted(end['direction'] for end in ends) != ['backward', 'forward']:
        raise ValueError('Both IRC directions required')
    assigned, relaxations = {}, {}
    for end in ends:
        delta = (energy - _energy(end, elements)) * 2625.49964
        if not delta > 0 or end['irc_points'] < 3:
            raise ValueError('No downhill IRC')
        side, smiles = _assign(spec, end['xyz_angstrom'])
        if _assign(spec, end['irc_endpoint_angstrom'])[0] != side:
            raise ValueError('Connectivity or stereo changed after IRC')
        if side in assigned:
            raise ValueError('IRC endpoints do not reproduce requested atom-mapped reaction')
        if 'relaxation' in end:
            if legacy:
                raise ValueError('Unexpected endpoint descent in v1')
            relaxations[side] = _descent(end, spec, side, energy)
        end['side'] = side
        assigned[side] = smiles, delta

    def bonds(side):
        return {(i, j): order for i, j, order in spec[side]}
    left, right = bonds('reactants'), bonds('products')
    edits = {'formed': [], 'broken': [], 'order_changes': []}
    xyz = np.asarray(saddle['xyz_angstrom'])
    mode = np.asarray(saddle['imaginary_mode'])
    if (xyz.shape != (len(elements), 3) or xyz.shape != mode.shape or
            not np.isfinite([xyz, mode]).all()):
        raise ValueError('Invalid saddle geometry or mode')
    projections = []
    for i, j in sorted(left.keys() | right.keys()):
        a, b = left.get((i, j), 0), right.get((i, j), 0)
        if a != b:
            pair = f'{elements[i]}{i+1}–{elements[j]}{j+1}'
            if a and b:
                edits['order_changes'].append(f'{pair} {a}→{b}')
            else:
                edits['formed' if b else 'broken'].append(f'{pair} (order {a or b})')
            axis = xyz[i] - xyz[j]
            projections.append((a-b) * np.dot(axis, mode[i]-mode[j]) / np.linalg.norm(axis))
    if not (all(v > 0 for v in projections) or all(v < 0 for v in projections)):
        raise ValueError('Imaginary mode does not follow the requested bond changes')
    reactants, forward = assigned['reactants']
    products, reverse = assigned['products']
    entry = dict(source='自算', rule_id=spec['rule_id'], method=result['method'],
                reaction=reactants + '>>' + products, forward_edits_local_ids=edits,
                protocol='Optimized saddle, bidirectional IRC, optimized minima and frequencies at same level',
                forward_kJ_mol=round(forward, 2), reverse_kJ_mol=round(reverse, 2),
                products_minus_reactants_kJ_mol=round(forward - reverse, 2),
                imaginary_cm1=round(min(saddle['frequencies_cm1']), 1))
    if legacy:
        return entry
    if relaxations:
        entry['endpoint_relaxations'] = relaxations
        entry['protocol'] = ('Bidirectional IRC followed by endpoint relaxation along both signs of one '
                             'imaginary mode. Both minima retain the mapped graph. Lower electronic '
                             'energy used. Not a direct IRC to that minimum or proof of a unique path.')
    separated = [k for k, (name, _) in assigned.items() if '.' in name]
    if not separated:
        if result['fragments']:
            raise ValueError('Unexpected isolated fragments')
        return entry
    fragments = result['fragments']
    if any(p.get('side') not in separated for p in fragments) and (
            len(separated) != 1 or spec.get('states') or any('side' in p for p in fragments)):
        raise ValueError('Missing or invalid side of a separated reference')
    barriers = dict(reactants=forward, products=reverse)
    for side in separated:
        parts = [p for p in fragments if p.get('side', side) == side]
        barriers[side] = (energy - _isolated_energy(parts, spec, side)) * 2625.49964
    f, b = barriers['reactants'], barriers['products']
    entry['separated_kJ_mol'] = dict(side=separated[0] if len(separated) == 1 else 'both',
                                    forward=round(f, 2), reverse=round(b, 2),
                                    products_minus_reactants=round(f - b, 2))
    return entry
