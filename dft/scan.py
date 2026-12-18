"""A bounded, relaxed distance profile. It never creates a saddle or a rate constant."""
import math

from .protocol import SIDES, molecule, S2_TOLERANCE

N_STEPS = 8
STEP_ANGSTROM = 0.3


def coordinate(spec):
    """Find the sole interfragment bond. Do not invent a direction for coupled transfers."""
    from rdkit import Chem
    parts = {side: Chem.GetMolFrags(molecule(spec, side)) for side in SIDES}
    if sorted(map(len, parts.values())) != [1, 2]:
        raise ValueError('A distance scan needs two partners on one side and one on the other')
    bound = next(side for side in SIDES if len(parts[side]) == 1)
    free = next(side for side in SIDES if side != bound)
    fixed, moving = parts[free]
    bridges = [(i, j) if i in fixed else (j, i) for i, j, _ in spec[bound] if (i in fixed) != (j in fixed)]
    if len(bridges) != 1:
        raise ValueError('No unique interfragment distance')
    return bound, free, bridges[0], list(moving)


def run(spec, mol, make_scf, record, emit):
    """Relax the bound guess. Then move outward, keeping all other coordinates free."""
    import numpy as np
    from pathlib import Path
    from pyscf.geomopt.geometric_solver import kernel
    bound, free, (i, j), moving = coordinate(spec)
    points = []
    for n in range(N_STEPS + 1):
        opts = {}
        if n:
            xyz = mol.atom_coords(unit='Angstrom')
            delta = xyz[j] - xyz[i]
            target = points[0]['distance_angstrom'] + n * STEP_ANGSTROM
            length = np.linalg.norm(delta)
            xyz[moving] += (target / length - 1) * delta
            mol = mol.set_geom_(xyz, unit='Angstrom', inplace=False)
            constraint = Path('distance.txt')
            constraint.write_text(f'$set\ndistance {i+1} {j+1} {target:.10f}\n$end\n', encoding='ascii')
            opts.update(constraints=str(constraint.resolve()), enforce=0.1)
        guess = make_scf(mol)
        scanner = guess.nuc_grad_method().as_scanner()
        ok, mol = kernel(scanner, maxsteps=35, callback=lambda s: record('scan', s), **opts)
        mf = scanner.base
        if not ok or not mf.converged or not np.array_equal(mf.mol.atom_coords(), mol.atom_coords()):
            raise RuntimeError('Constrained geometry not converged')
        _, _, internal, external = mf.stability(internal=True, external=not mol.spin, return_status=True)
        if not internal or (not mol.spin and not external):
            raise RuntimeError('Unstable SCF on distance profile')
        xyz = mol.atom_coords(unit='Angstrom')
        p = dict(index=n, energy_Eh=float(mf.e_tot), xyz_angstrom=xyz.tolist(),
                 distance_angstrom=float(np.linalg.norm(xyz[i] - xyz[j])),
                 stability=dict(internal=True, rks_to_uks=None if mol.spin else True))
        if mol.spin:
            p['s2'] = float(mf.spin_square()[0])
        if spec.get('medium') == 'water':
            p['pcm_Eh'] = float(mf.with_solvent.e)
        if n and abs(p['distance_angstrom'] - target) > 0.002:
            raise RuntimeError('Constraint not met')
        emit('sample', sample=p)
        points.append(p)
    return points


def profile(spec, points):
    """Summarize measured points in reaction order. No thermal or separated reference is implied."""
    from rdkit import Chem
    bound, free, (i, j), _ = coordinate(spec)
    if len(points) != N_STEPS + 1:
        raise ValueError('Incomplete scan')
    spin = spec.get('multiplicity', 1) - 1
    for n, p in enumerate(points):
        xyz = p['xyz_angstrom']
        if len(xyz) != len(spec['elements']) or any(len(r) != 3 or not all(map(math.isfinite, r)) for r in xyz):
            raise ValueError('Invalid scan geometry')
        d = math.dist(xyz[i], xyz[j])
        if (p['index'] != n or not math.isclose(d, p['distance_angstrom'], abs_tol=1e-6)
                or abs(d - points[0]['distance_angstrom'] - n * STEP_ANGSTROM) > 0.002
                or not math.isfinite(p['energy_Eh']) or p['stability'].get('internal') is not True
                or p['stability'].get('rks_to_uks') is not (None if spin else True)):
            raise ValueError('Invalid constrained point')
        if spin and not abs(p.get('s2', math.inf) - spin*(spin + 2)/4) <= S2_TOLERANCE:
            raise ValueError('Unresolved scan spin')
        if spec.get('medium') == 'water' and not math.isfinite(p.get('pcm_Eh', math.nan)):
            raise ValueError('Missing solvent contribution')
    ordered = points if bound == 'reactants' else points[::-1]
    gaps = [(p['energy_Eh'] - ordered[0]['energy_Eh']) * 2625.49964 for p in ordered]
    excess = max(gaps[1:-1]) - max(gaps[0], gaps[-1])
    return dict(rule_id=spec['rule_id'], reaction='>>'.join(Chem.MolToSmiles(Chem.RemoveHs(molecule(spec,s))) for s in SIDES),
                pair_local_ids=[i+1, j+1], sampled_from=bound,
                distances_angstrom=[round(p['distance_angstrom'], 4) for p in ordered],
                relative_electronic_kJ_mol=[round(v, 3) for v in gaps],
                interior_above_both_ends=excess > 0, interior_max_minus_higher_end_kJ_mol=round(excess, 4),
                scope='One relaxed outward distance scan, reported in reaction order from its first displayed sample. '
                      'Finite range, one orientation, electronic energies only. A peak can fall between samples. '
                      'No saddle, free energy, asymptotic or global barrier determination.')
