"""One deterministic saddle guess from two aligned molecular graphs."""
import numpy as np
from rdkit import Chem
from rdkit.Chem import AllChem
from scipy.optimize import least_squares


def molecule(elements, edges):
    m = Chem.RWMol()
    for element in elements:
        a = Chem.Atom(element)
        a.SetNoImplicit(True)
        m.AddAtom(a)
    for i, j, order in edges:
        m.AddBond(i, j, Chem.BondType.values[order])
    Chem.SanitizeMol(m)
    if any(a.GetNumRadicalElectrons() for a in m.GetAtoms()):
        raise ValueError('Open-shell graph')
    return m.GetMol()


def guess(spec):
    elements = spec['elements']
    sides = [molecule(elements, spec[k]) for k in ('reactants', 'products')]
    m = next(side for side in sides if len(Chem.GetMolFrags(side)) == 1)
    if AllChem.EmbedMolecule(m, randomSeed=1701) != 0:
        raise RuntimeError('3D embedding failed')
    AllChem.UFFOptimizeMolecule(m)
    start = m.GetConformer().GetPositions()
    # Interpolate bonds. Stretch forming/breaking contacts, allowing angles to relax.
    i, j = np.triu_indices(len(elements), 1)
    targets = np.linalg.norm(start[i] - start[j], axis=1)
    weights = np.full(len(i), 0.06)
    radii = np.array([Chem.GetPeriodicTable().GetRcovalent(el) for el in elements])
    lower = (radii[i] + radii[j]) * 1.38
    for k, (a, b) in enumerate(zip(i.tolist(), j.tolist())):
        lengths = [AllChem.GetUFFBondStretchParams(side, a, b)[1] for side in sides
                   if side.GetBondBetweenAtoms(a, b)]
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
        spans = []
        for side in sides:
            if Chem.GetDistanceMatrix(side)[a, b] != 2:
                continue
            via = Chem.GetShortestPath(side, a, b)[1]
            angle = AllChem.GetUFFAngleBendParams(side, a, via, b)[1]
            u, v = lengths[a, via], lengths[b, via]
            spans.append(np.sqrt(u*u + v*v - 2*u*v*np.cos(np.radians(angle))))
        if spans:
            targets[k], weights[k] = np.mean(spans), 0.30
            lower[k] = 0

    def residual(x):
        xyz = x.reshape(-1, 3)
        distances = np.linalg.norm(xyz[i] - xyz[j], axis=1)
        return np.r_[(distances - targets) * weights, np.minimum(distances - lower, 0)]

    fit = least_squares(residual, start.ravel(), max_nfev=300)
    if not fit.success or np.max(np.abs(fit.fun)) > 0.2:
        raise ValueError('Incompatible starting distances')
    return list(zip(elements, fit.x.reshape(-1, 3).tolist()))


def fragments(spec):
    """Optimize isolated partners independently of their IRC complex."""
    for side in ('reactants', 'products'):
        m = molecule(spec['elements'], spec[side])
        mapping = []
        parts = Chem.GetMolFrags(m, asMols=True, fragsMolAtomMapping=mapping)
        if len(parts) == 1:
            continue
        for indices, part in zip(mapping, parts, strict=True):
            if AllChem.EmbedMolecule(part, randomSeed=1701) != 0:
                raise RuntimeError('Fragment embedding failed')
            yield indices, [(spec['elements'][i], xyz.tolist()) for i, xyz in
                            zip(indices, part.GetConformer().GetPositions(), strict=True)]


def follow(ts, hess, rks, endpoint):
    """Trace both signs separately. Each must converge on its own."""
    from geometric.optimize import run_optimizer
    from pyscf.geomopt.geometric_solver import PySCFEngine

    size = ts.natm * 3
    np.savetxt('ts.hess', hess.transpose(0, 2, 1, 3).reshape(size, size))
    endpoints = []
    for direction in ('forward', 'backward'):
        engine = PySCFEngine(rks(ts.copy()).nuc_grad_method().as_scanner())
        engine.assert_convergence = True
        engine.M.build_topology()
        progress = run_optimizer(customengine=engine, input=direction, irc=True, coordsys='dlc',
                                 irc_direction=direction, hessian='file:ts.hess',
                                 frequency=True, maxiter=80)
        end = endpoint(engine.mol)
        end.update(direction=direction, irc_points=len(progress.xyzs),
                   irc_endpoint_angstrom=engine.mol.atom_coords(unit='Angstrom').tolist())
        endpoints.append(end)
    return endpoints
