"""Translate one pool operation into a small, atom-aligned DFT model."""
from rdkit import Chem

from .calculations import ELEMENTS

PROTOCOL = 'reaction-irc-v2'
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
                                          committed=True))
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
    elements, bonds = {}, {}
    for m in view['molecules']:
        if m.get('open_sites'):
            raise ValueError('Use a capped model')
        for a in m['atoms']:
            if a['element'] not in ELEMENTS or a.get('formal_charge') or a.get('unpaired_electrons'):
                raise ValueError('Only neutral closed-shell atoms are supported')
            n = a['number']
            elements[n] = a['element']
            for i in range(a.get('hydrogen', 0)):
                h = (n, i)
                elements[h] = 'H'
                bonds[frozenset([n, h])] = 1
        for b in m['bonds']:
            bonds[frozenset(b['atoms'])] = b['order']
    return elements, bonds


def model(step):
    # Preserve atom identity across both sides, then discard every original pool number.
    elements, left = _side(step['before'])
    other, right = _side(step['after'])
    if not 3 <= len(elements) <= 18 or elements != other or left == right:
        raise ValueError('Need 3–18 atoms, unchanged implicit H counts and distinct mapped sides')
    if not step['rule_id'].startswith('primitive.'):
        raise ValueError('Use a primitive rule')
    if min(len(step[s]['molecules']) for s in ('before', 'after')) != 1:
        raise ValueError('At least one endpoint must be connected')

    # Canonicalize the joint graph. Bond vertices carry the two orders as isotope labels.
    g = Chem.RWMol()
    def atom(symbol, label=0):
        a = Chem.Atom(symbol)
        a.SetNoImplicit(True)
        a.SetIsotope(label)
        return g.AddAtom(a)
    ids = {n: atom(el) for n, el in elements.items()}
    for pair in left.keys() | right.keys():
        center = atom('*', int(left.get(pair, 0) * 10 + right.get(pair, 0)))
        for n in pair:
            g.AddBond(center, ids[n], Chem.BondType.SINGLE)
    g.UpdatePropertyCache(strict=False)
    rank = Chem.CanonicalRankAtoms(g)
    ordered = sorted(ids, key=lambda n: rank[ids[n]])
    index = {n: i for i, n in enumerate(ordered)}
    def edges(side):
        return sorted([*sorted(index[n] for n in pair), order] for pair, order in side.items())
    return dict(rule_id=step['rule_id'], elements=[elements[n] for n in ordered],
                reactants=edges(left), products=edges(right))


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
    if (freqs.shape != (3 * len(atoms) - 6 + int(linear),) or not np.isfinite(freqs).all() or
            (freqs == 0).any() or (freqs < 0).sum() != int(unstable)
            or not 0 <= data['max_gradient_Eh_per_bohr'] <= 0.00045
            or not math.isfinite(data['energy_Eh'])):
        raise ValueError('Unresolved stationary point')
    return data['energy_Eh']


def _descent(end, elements, graph, energy):
    import numpy as np
    r = end['relaxation']
    original, other = r['original'], r['alternative']
    mode = np.asarray(original['imaginary_mode'])
    initial = _energy(original, elements, unstable=True)
    if (r['selected_sign'] not in (-1, 1) or r['max_displacement_angstrom'] != 0.18
            or mode.shape != (len(elements), 3) or not np.isfinite(mode).all() or not mode.any()
            or not end['energy_Eh'] <= _energy(other, elements) < initial < energy
            or any(_identify(elements, p['xyz_angstrom'])[0] != graph for p in (original, other))):
        raise ValueError('Endpoint descent failed to preserve a downhill reaction')
    return dict(original_imaginary_cm1=round(min(original['frequencies_cm1']), 2),
                minima_cm1=[round(min(p['frequencies_cm1']), 2) for p in (end, other)],
                lowering_kJ_mol=round((original['energy_Eh'] - end['energy_Eh']) * 2625.49964, 2))


def _isolated_energy(parts, elements, side):
    import math
    # Verify a partition into whole connected molecules, with original atom identities.
    recovered, indices, energies = [], [], []
    for part in parts:
        ids = part['indices']
        if not ids or any(type(i) is not int or not 0 <= i < len(elements) for i in ids):
            raise ValueError('Invalid fragment indices')
        atoms = [elements[i] for i in ids]
        energies.append(_energy(part, atoms))
        edges, name = _identify(atoms, part['xyz_angstrom'])
        if '.' in name:
            raise ValueError('Disconnected isolated fragment')
        part['smiles'] = name
        indices.extend(ids)
        recovered.extend([*sorted((ids[i], ids[j])), order] for i, j, order in edges)
    if sorted(indices) != list(range(len(elements))) or sorted(recovered) != side:
        raise ValueError('Isolated fragments do not reproduce the mapped side')
    return math.fsum(energies)


def verify(spec, result):
    """Assign IRC branches by atom identity. Derive evidence only from numerical output."""
    import numpy as np
    elements = spec['elements']
    legacy = result['protocol'] == 'reaction-irc-v1'
    if ((not legacy and result['protocol'] != PROTOCOL)
            or result['method'] != METHOD or result['source'] != '自算'
            or result['kind'] != 'reaction' or result['spin'] != 0 or result['charge'] != 0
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
        graph, smiles = _identify(elements, end['xyz_angstrom'])
        if _identify(elements, end['irc_endpoint_angstrom'])[0] != graph:
            raise ValueError('Connectivity changed after IRC')
        side = next((k for k in ('reactants', 'products') if spec[k] == graph), None)
        if not side or side in assigned:
            raise ValueError('IRC endpoints do not reproduce requested atom-mapped reaction')
        if 'relaxation' in end:
            if legacy:
                raise ValueError('Unexpected endpoint descent in v1')
            relaxations[side] = _descent(end, elements, graph, energy)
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
    entry = dict(source='自算', rule_id=spec['rule_id'], method=METHOD,
                reaction=reactants + '>>' + products, forward_edits_local_ids=edits,
                protocol='Optimized saddle, bidirectional IRC, optimized minima and frequencies at same level',
                reference='Main barriers are electronic, referenced to each IRC minimum. Multiple fragments form a complex. '
                          'ZPE corrections listed separately. No isolated-fragment energies, ΔG or kinetics.',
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
    entry['reference'] = ('Main barriers and ZPE corrections use optimized endpoints (complex for '
                          'multiple molecules). No ΔG or kinetics.')
    separated = [k for k, (name, _) in assigned.items() if '.' in name]
    if not separated:
        if result['fragments']:
            raise ValueError('Unexpected isolated fragments')
        return entry
    side, = separated
    entry['reference'] += ' Separate references use individually optimized molecules, electronic only, no BSSE correction.'
    reference = _isolated_energy(result['fragments'], elements, spec[side])
    f, b = forward, reverse
    isolated = (energy - reference) * 2625.49964
    if side == 'reactants':
        f = isolated
    else:
        b = isolated
    entry['separated_kJ_mol'] = dict(side=side, forward=round(f, 2), reverse=round(b, 2),
                                    products_minus_reactants=round(f - b, 2))
    return entry
