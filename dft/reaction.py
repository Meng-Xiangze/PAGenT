"""One deterministic saddle guess from two aligned molecular graphs."""
import numpy as np
from rdkit import Chem
from rdkit.Chem import AllChem
from scipy.optimize import least_squares


from dft.protocol import SIDES, molecule


def embed(part):
    if part.GetNumAtoms() == 1:
        return np.zeros((1, 3))
    if AllChem.EmbedMolecule(part, randomSeed=1701) != 0:
        raise RuntimeError('3D embedding failed')
    if AllChem.UFFHasAllMoleculeParams(part):
        AllChem.UFFOptimizeMolecule(part)
    return part.GetConformer().GetPositions()


def parts(mol):
    mapping = []
    molecules = Chem.GetMolFrags(mol, asMols=True, fragsMolAtomMapping=mapping)
    return zip(mapping, molecules, strict=True)


def separated_guess(left, right):
    """Position the incoming partner along the leaving bond for a direct exchange."""
    from scipy.spatial.transform import Rotation
    xyz = np.zeros((left.GetNumAtoms(), 3))
    pieces = list(parts(left))
    for indices, mol in pieces:
        xyz[list(indices)] = embed(mol)

    def edges(m):
        return {frozenset((b.GetBeginAtomIdx(), b.GetEndAtomIdx())) for b in m.GetBonds()}
    formed, broken = edges(right) - edges(left), edges(left) - edges(right)
    if len(pieces) != 2 or len(formed) != 1 or len(broken) != 1:
        raise ValueError('No single approach axis for this disconnected model')
    incoming, outgoing = formed.pop(), broken.pop()
    if not incoming & outgoing:
        raise ValueError('Exchange has no common center')
    b, = incoming & outgoing
    a, = incoming - outgoing
    c, = outgoing - incoming
    moving = next(list(ids) for ids, _ in pieces if a in ids)
    if b in moving:
        raise ValueError('Fragment approach axis is ambiguous')
    axis = xyz[b] - xyz[c]
    axis /= np.linalg.norm(axis)
    away = xyz[moving].mean(axis=0) - xyz[a]
    relative = xyz[moving] - xyz[a]
    if np.linalg.norm(away) > 1e-5:
        rot, _ = Rotation.align_vectors(axis, away)
        relative = rot.apply(relative)
    # Rotate about the approach axis to avoid starting with coincident planes.
    xyz[moving] = Rotation.from_rotvec(0.7 * axis).apply(relative) + xyz[b] + 2 * axis
    return xyz, (a, b, c)


def guess(spec):
    elements = spec['elements']
    sides = [molecule(spec, k) for k in SIDES]
    connected = next((m for m in sides if len(Chem.GetMolFrags(m)) == 1), None)
    if connected is not None:
        start, exchange = embed(connected), None
    else:
        start, exchange = separated_guess(*sides)
    # Interpolate bonds. Stretch forming/breaking contacts, allowing angles to relax.
    i, j = np.triu_indices(len(elements), 1)
    targets = np.linalg.norm(start[i] - start[j], axis=1)
    weights = np.full(len(i), 0.06)
    radii = np.array([Chem.GetPeriodicTable().GetRcovalent(el) for el in elements])
    lower = (radii[i] + radii[j]) * 1.38
    for k, (a, b) in enumerate(zip(i.tolist(), j.tolist())):
        lengths = [(AllChem.GetUFFBondStretchParams(side, a, b) or (0, radii[a] + radii[b]))[1]
                   for side in sides if side.GetBondBetweenAtoms(a, b)]
        if lengths:
            lower[k] = 0
            targets[k] = np.mean(lengths) * (1.25 if len(lengths) == 1 else 1)
            weights[k] = 1.0

    # Restrain valence angles from both graphs, including separated partners.
    lengths = np.zeros((len(elements), len(elements)))
    lengths[i, j] = lengths[j, i] = targets
    for k, (a, b) in enumerate(zip(i.tolist(), j.tolist())):
        if lower[k] == 0:
            continue
        if exchange and {a, b} == {exchange[0], exchange[2]}:
            via = exchange[1]
            targets[k], weights[k] = lengths[a, via] + lengths[via, b], 0.8
            lower[k] = 0
            continue
        spans = []
        for side in sides:
            if Chem.GetDistanceMatrix(side)[a, b] != 2:
                continue
            via = Chem.GetShortestPath(side, a, b)[1]
            params = AllChem.GetUFFAngleBendParams(side, a, via, b)
            if not params:
                continue
            angle = params[1]
            u, v = lengths[a, via], lengths[b, via]
            spans.append(np.sqrt(u*u + v*v - 2*u*v*np.cos(np.radians(angle))))
        if spans:
            targets[k], weights[k] = np.mean(spans), 0.30
            lower[k] = 0

    if exchange:
        # Between the two limiting valence angles the exchanged center may be planar.
        weights[(weights == 0.30) & ((i == exchange[0]) | (i == exchange[2]) |
                                    (j == exchange[0]) | (j == exchange[2]))] *= 0.4

    def residual(x):
        xyz = x.reshape(-1, 3)
        distances = np.linalg.norm(xyz[i] - xyz[j], axis=1)
        return np.r_[(distances - targets) * weights, np.minimum(distances - lower, 0)]

    # Embedding is only the starting point. Stop when its distance fit no longer changes.
    fit = least_squares(residual, start.ravel(), ftol=1e-6, xtol=1e-6, max_nfev=300)
    if not fit.success or not np.isfinite(fit.fun).all() or np.max(np.abs(fit.fun)) > 0.2:
        raise ValueError('Incompatible starting distances')
    return list(zip(elements, fit.x.reshape(-1, 3).tolist()))


def fragments(spec):
    """Retain side and atom identity even in an exchange of identical partners."""
    for side in SIDES:
        mol = molecule(spec, side)
        if len(Chem.GetMolFrags(mol)) == 1:
            continue
        for indices, part in parts(mol):
            state = dict(side=side, indices=list(indices), charge=Chem.GetFormalCharge(part),
                         spin=sum(a.GetNumRadicalElectrons() for a in part.GetAtoms()))
            yield state, [(spec['elements'][i], xyz.tolist())
                          for i, xyz in zip(indices, embed(part), strict=True)]


def search_metric(spec, xyz, hess):
    """One negative direction from the mapped edit, positive curvature elsewhere."""
    v = np.zeros_like(xyz)
    for side, sign in zip(SIDES, (-1, 1)):
        for i, j, order in spec[side]:
            d = xyz[i] - xyz[j]
            stretch = sign * order * d / np.linalg.norm(d)
            v[i] += stretch
            v[j] -= stretch
    n = v.size
    v = v.ravel() / np.linalg.norm(v)
    values, modes = np.linalg.eigh(hess.transpose(0, 2, 1, 3).reshape(n, n))
    positive = (modes * np.maximum(abs(values), 0.01)) @ modes.T
    axis = np.outer(v, v)
    complement = np.eye(n) - axis
    return complement @ positive @ complement - 0.1 * axis


def follow(spec, ts, hess, make_scf, endpoint, record, emit):
    """Trace both signs separately. Each must converge on its own."""
    from geometric.optimize import run_optimizer
    from geometric.errors import GeomOptNotConvergedError, IRCError
    from pyscf.geomopt.geometric_solver import PySCFEngine

    # A connected side supplies a spanning set of internal coordinates. For exchange
    # between disconnected partners the approach axis can become singular.
    coords = 'dlc' if any(len(Chem.GetMolFrags(molecule(spec, s))) == 1 for s in SIDES) else 'cart'
    size = ts.natm * 3
    np.savetxt('ts.hess', hess.transpose(0, 2, 1, 3).reshape(size, size))
    endpoints = []
    for direction in ('forward', 'backward'):
        engine = PySCFEngine(make_scf(ts.copy()).nuc_grad_method().as_scanner())
        engine.callback = lambda step: record(direction, step)
        engine.assert_convergence = True
        engine.M.build_topology()
        try:
            progress = run_optimizer(customengine=engine, input=direction, irc=True, coordsys=coords,
                                     irc_direction=direction, hessian='file:ts.hess',
                                     frequency=True, maxiter=80)
        except (GeomOptNotConvergedError, IRCError) as exc:
            raise RuntimeError(f'{direction} IRC not established ({type(exc).__name__})') from exc
        # Distinguish the accepted path from gradient evaluations attempted by the optimizer.
        for index, (xyz, energy) in enumerate(zip(progress.xyzs, progress.qm_energies, strict=True)):
            emit('irc', direction=direction, index=index, xyz_angstrom=xyz.tolist(), energy_Eh=float(energy))
        end = endpoint(engine.mol)
        end.update(direction=direction, coordinates=coords, irc_points=len(progress.xyzs),
                   irc_endpoint_angstrom=engine.mol.atom_coords(unit='Angstrom').tolist())
        endpoints.append(end)
    return endpoints
