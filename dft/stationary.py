"""One gas or implicit-water calculation. Run only in the worker child."""
import json
import math
import sys

from pathlib import Path

if __name__ == '__main__':
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from dft.protocol import EPS_WATER, MINIMUM, PCM_ORDER, S2_TOLERANCE, profile


def initial(spec):
    if 'geometry' in spec:
        return spec['geometry'], spec['charge']
    from rdkit import Chem
    from rdkit.Chem import AllChem
    mol = Chem.AddHs(Chem.MolFromSmiles(spec['smiles']))
    if AllChem.EmbedMolecule(mol, randomSeed=1701) != 0:
        raise RuntimeError('3D embedding failed')
    xyz = mol.GetConformer().GetPositions().tolist()
    return [[atom.GetSymbol(), r] for atom, r in zip(mol.GetAtoms(), xyz)], Chem.GetFormalCharge(mol)


def checked_point(solve, start, ts=False, *, endpoint=False):
    """At most one tighter solve. An IRC end with one mode still requires both descents."""
    stage = 'saddle' if ts else 'IRC endpoint' if endpoint else 'minimum'
    allowed = int(ts or endpoint)
    previous = None
    for tight in (False, True):
        point, geometry, hess = solve(start, ts, tight)
        freq = point['frequencies_cm1']
        if not all(math.isfinite(f) and f != 0 for f in freq):
            raise RuntimeError(f'{stage}: invalid or zero frequency')
        negative = sorted(f for f in freq if f < 0)
        strong = sum(f <= -50 for f in negative)
        if int(ts) <= len(negative) <= allowed and (not ts or strong == 1):
            if tight:
                point['refinement'] = dict(initial_negative_cm1=previous, convergence='GAU_TIGHT',
                                           scf_tolerance=1e-11)
            return point, geometry, hess
        if tight or strong > allowed or not negative:
            modes = [round(f, 2) for f in negative]
            raise RuntimeError(f'{stage}: {len(modes)} imaginary modes (cm-1), {strong} at or below -50, '
                               f'tight={tight}, {modes}')
        previous, start = negative, geometry


def stable_solution(optimize, start, *, restricted, allow_restart):
    """Test orbital curvature at the optimized geometry before paying for a Hessian."""
    drop = None
    for attempt in range(2):
        scanner, opt = optimize(start)
        mf = scanner.base
        orbitals, _, internal, external = mf.stability(
            internal=True, external=restricted, return_status=True)
        if internal:
            if restricted and not external:
                raise RuntimeError('RKS unstable towards UKS. Spin surface unresolved')
            audit = dict(internal=True, rks_to_uks=True if restricted else None,
                         restarts=attempt)
            if drop is not None:
                audit['restart_drop_Eh'] = drop
            return scanner, opt, audit
        if attempt or not allow_restart:
            raise RuntimeError('SCF internally unstable. Cannot certify this stationary point')
        # Follow the orbital mode at fixed nuclei and fixed N_alpha, N_beta.
        # Only independent minima may restart. Never switch a path to a new root.
        energy = float(mf.e_tot)
        density = mf.make_rdm1(orbitals, mf.mo_occ)
        mf.kernel(dm0=density)
        drop = energy - float(mf.e_tot)
        if not mf.converged or not math.isfinite(drop) or drop <= 0:
            raise RuntimeError('Orbital restart failed to lower the SCF energy')
        start = mf


def emit(stage, **data):
    """Append a complete event before the next expensive operation. Also survives failure."""
    with open('progress.jsonl', 'a', encoding='utf-8') as stream:
        stream.write(json.dumps(dict(stage=stage, **data), allow_nan=False) + '\n')


def solvent_hessian(mf, make_scf):
    """Central differences of solvated gradients, initialized from the same stationary density."""
    import numpy as np
    from dft.protocol import DISPLACEMENT_BOHR as h
    xyz = mf.mol.atom_coords()
    density = mf.make_rdm1()
    rows = []
    for index in range(xyz.size):
        shift = np.zeros_like(xyz)
        shift.flat[index] = h
        gradients = []
        for sign in (-1, 1):
            geometry = mf.mol.set_geom_(xyz + sign * shift, unit='Bohr', inplace=False)
            displaced = make_scf(geometry)
            displaced.conv_tol = 1e-11
            displaced.kernel(dm0=density)
            if not displaced.converged:
                raise RuntimeError('SCF failed at a displaced solvent geometry')
            grad = displaced.nuc_grad_method().kernel()
            record = dict(coordinate=index, sign=sign, step_bohr=h, converged=True,
                          energy_Eh=float(displaced.e_tot), gradient_Eh_bohr=grad.tolist(),
                          pcm_Eh=float(displaced.with_solvent.e))
            if geometry.spin:
                record['s2'] = float(displaced.spin_square()[0])
                if abs(record['s2'] - geometry.spin * (geometry.spin + 2)/4) > S2_TOLERANCE:
                    raise RuntimeError('Unresolved spin on displaced solvent geometry')
            emit('curvature', **record)
            gradients.append(grad.ravel())
        rows.append((gradients[1] - gradients[0]) / (2*h))
    matrix = np.asarray(rows)
    from dft.protocol import symmetric_hessian
    return symmetric_hessian(matrix)


def compute(spec, threads, memory_mb):
    import numpy as np
    from pyscf import dft, gto, lib
    from pyscf.geomopt.geometric_solver import kernel
    from pyscf.hessian.thermo import harmonic_analysis
    from importlib.metadata import version

    lib.num_threads(threads)
    reaction = 'reactants' in spec
    mult = spec.get('multiplicity', 1)
    protocol, method = profile(spec)
    water = spec.get('medium') == 'water'
    if reaction or mult > 1:
        from dftd3.pyscf import d3_energy
    if reaction:
        from dft.reaction import guess, follow, fragments
        charge = spec.get('charge', 0)
        if spec.get('scan'):
            from dft import scan
            from dft.reaction import embed, molecule
            bound = scan.coordinate(spec)[0]
            atoms = list(zip(spec['elements'], embed(molecule(spec, bound)).tolist()))
        else:
            atoms = guess(spec)
    else:
        atoms, charge = initial(spec)
    saddle = reaction or 'geometry' in spec
    mol = gto.M(atom=atoms, charge=charge, spin=mult-1, unit='Angstrom', basis='def2-svp',
                verbose=0, max_memory=memory_mb)

    def kohn_sham(molecule):
        mf = dft.UKS(molecule) if molecule.spin else dft.RKS(molecule)
        mf.xc = 'b3lyp'
        mf.grids.level = 2 if reaction else 3
        mf.conv_tol = 1e-9 if reaction else 1e-10
        if reaction or mult > 1:
            mf = d3_energy(mf, method='b3lyp', version='d3bj', atm=False)
        if water:
            from pyscf import solvent
            mf = solvent.PCM(mf)
            mf.with_solvent.method = 'C-PCM'
            mf.with_solvent.eps = EPS_WATER
            mf.with_solvent.lebedev_order = PCM_ORDER
            mf.with_solvent.equilibrium_solvation = True
        return mf

    def record(stage, step):
        engine = step['self']
        scanner = step['g_scanner']
        mf = scanner.base
        info = dict(energy_Eh=float(step['energy']), converged=bool(scanner.converged),
                    xyz_angstrom=engine.mol.atom_coords(unit='Angstrom').tolist(),
                    max_gradient_Eh_per_bohr=float(np.abs(step['gradients']).max()))
        if mf.mol.spin:
            info['s2'] = float(mf.spin_square()[0])
            occupied = [coeff[:, occ > 0].copy() for coeff, occ in zip(mf.mo_coeff, mf.mo_occ)]
            previous = getattr(engine, '_occupied', None)
            if previous is not None:
                old, blocks = previous
                overlap = gto.intor_cross('int1e_ovlp', old, mf.mol)
                info['occupied_overlap_min'] = min(
                    float(np.linalg.svd(a.T @ overlap @ b, compute_uv=False).min())
                    for a, b in zip(blocks, occupied) if a.shape[1])
            engine._occupied = (mf.mol.copy(), occupied)
        if water:
            info['pcm_Eh'] = float(mf.with_solvent.e)
        emit(stage, **info)
        if stage in ('forward', 'backward') and info.get('occupied_overlap_min', 1) < 0.5:
            raise RuntimeError('Discontinuous occupied subspace on IRC')
        if 's2' in info and abs(info['s2'] - mf.mol.spin * (mf.mol.spin+2)/4) > S2_TOLERANCE:
            raise RuntimeError('Unresolved spin contamination during ' + stage)

    independent_minimum = not saddle

    def solve(start, ts, tight):
        opts = {'transition': True, 'hessian': True} if ts else {}
        mf = kohn_sham(start)
        if tight:
            mf.conv_tol = 1e-11
            opts['convergence_set'] = 'GAU_TIGHT'
        if ts:
            mf.kernel()
            if not mf.converged:
                raise RuntimeError('Initial SCF failed')
            opts['frequency'] = False
            if reaction and water:
                # Guide the initial optimizer metric toward the requested coordinate.
                # Never use this metric for frequencies, IRC or stationary-point data.
                from dft.reaction import search_metric
                np.savetxt('search.hess', search_metric(spec, start.atom_coords(), mf.Hessian().kernel()))
                opts['hessian'] = 'file:search.hess'

        def optimize(guess):
            scanner = guess.nuc_grad_method().as_scanner()
            stage = 'saddle' if ts else 'optimization'
            ok, opt = kernel(scanner, maxsteps=45, callback=lambda step: record(stage, step), **opts)
            if not ok:
                raise RuntimeError('Geometry optimization failed')
            final = scanner.base
            if not np.array_equal(final.mol.atom_coords(), opt.atom_coords()):
                raise RuntimeError('Final SCF geometry differs from optimizer result')
            if not final.converged or not math.isfinite(final.e_tot):
                raise RuntimeError('SCF failed')
            return scanner, opt

        if start.natm == 1:
            # There are no internal coordinates and no vibrational degrees of freedom.
            def optimize(guess):
                guess.kernel()
                if not guess.converged:
                    raise RuntimeError('Atomic SCF failed')
                return guess.nuc_grad_method().as_scanner(), guess.mol

        scanner, opt, stability = stable_solution(
            optimize, mf, restricted=not start.spin, allow_restart=independent_minimum)
        mf = scanner.base
        energy = float(mf.e_tot)
        if start.natm == 1:
            atom = dict(energy_Eh=energy, stability=stability, max_gradient_Eh_per_bohr=0.,
                        frequencies_cm1=[], xyz_angstrom=opt.atom_coords(unit='Angstrom').tolist())
            if start.spin:
                atom['s2'] = float(mf.spin_square()[0])
            if water:
                atom['pcm_Eh'] = float(mf.with_solvent.e)
            emit('point', point=atom)
            return atom, opt, None
        gradient = float(np.abs(scanner.de).max())
        if not math.isfinite(gradient) or gradient > 0.00045:
            raise RuntimeError('Residual gradient too large')
        hess = solvent_hessian(mf, kohn_sham) if water else mf.Hessian().kernel()
        vib = harmonic_analysis(opt, hess, imaginary_freq=False)
        freq = np.asarray(vib['freq_wavenumber'])
        negative = int((freq < 0).sum())
        point = dict(energy_Eh=energy, stability=stability, max_gradient_Eh_per_bohr=gradient,
                     frequencies_cm1=freq.tolist(), xyz_angstrom=opt.atom_coords(unit='Angstrom').tolist())
        if start.spin:
            point['s2'] = float(mf.spin_square()[0])
        if negative == 1:
            point['imaginary_mode'] = vib['norm_mode'][freq.argmin()].tolist()
        if water:
            point['pcm_Eh'] = float(mf.with_solvent.e)
            point['hessian'] = 'central differences of C-PCM gradients'
        emit('point', point=point)
        return point, opt, hess

    def stationary(start, ts=False, *, endpoint=False):
        return checked_point(solve, start, ts, endpoint=endpoint)

    def descend(point, geometry):
        """Both signs must terminate at lower, independently verified minima."""
        mode = np.asarray(point['imaginary_mode'])
        shift = 0.18 * mode / np.linalg.norm(mode, axis=1).max()
        for sign in (-1, 1):
            coords = np.asarray(point['xyz_angstrom']) + sign * shift
            start = geometry.set_geom_(coords, unit='Angstrom', inplace=False)
            end, _, _ = stationary(start)
            if end['energy_Eh'] >= point['energy_Eh']:
                raise RuntimeError('Downhill endpoint not established')
            yield end

    def endpoint(start):
        p, geom, _ = stationary(start, endpoint=True)
        if 'imaginary_mode' not in p:
            return p
        first, second = descend(p, geom)
        if second['energy_Eh'] < first['energy_Eh']:
            chosen, other, sign = second, first, 1
        else:
            chosen, other, sign = first, second, -1
        chosen['relaxation'] = dict(original=p, alternative=other, selected_sign=sign,
                                    max_displacement_angstrom=0.18)
        return chosen

    data = dict(source='自算', method=method, protocol=protocol, spin=mult-1, charge=charge,
                multiplicity=mult, medium=spec.get('medium', 'gas'),
                versions={p: version(p) for p in ('pyscf', 'geometric', 'rdkit')},
                threads=lib.num_threads(), memory_mb=memory_mb,
                start_angstrom=atoms, kind='saddle' if saddle else 'minimum')
    if water:
        data['solvent'] = dict(model='C-PCM', eps=EPS_WATER, lebedev_order=PCM_ORDER)
    if reaction or mult > 1:
        data['versions']['dftd3'] = version('dftd3')
    if spec.get('scan'):
        data.update(kind='scan', samples=scan.run(spec, mol, kohn_sham, record, emit))
        return data
    point, opt, hess = stationary(mol, saddle)
    data['stationary'] = point
    if reaction:
        data.update(kind='reaction', endpoints=follow(spec, opt, hess, kohn_sham, endpoint, record, emit))
        # Isolated references are independent minima, outside the IRC.
        independent_minimum = True
        data['fragments'] = []
        for part, atoms in fragments(spec):
            emit('fragment', **part)
            fragment = gto.M(atom=atoms, charge=part['charge'], spin=part['spin'],
                             unit='Angstrom', basis='def2-svp', verbose=0, max_memory=memory_mb)
            minimum, _, _ = stationary(fragment)
            data['fragments'].append(dict(**part, **minimum))
    elif mult > 1:
        data.update(scope='One UKS minimum at specified multiplicity. No ground-state ordering, excited state, barrier or crossing inferred.')
    elif saddle:
        # Follow both signs of the mode. Neither the reaction identity nor the direction is assumed.
        ends = list(descend(point, opt))
        data['displaced_minima'] = ends
        data['delta_E_from_each_minimum_kJ_mol'] = [
            (point['energy_Eh'] - end['energy_Eh']) * 2625.49964 for end in ends]
        data['scope'] = 'Unassigned endpoints. Inspect mode and both minima. Reported barriers are electronic.'
    else:
        data['scope'] = 'One local minimum. Check final connectivity. No barrier or rate information.'
    from dft.thermochemistry import apply
    return apply(data)


def main():
    if sys.argv[1:] == ['--probe']:
        from importlib.util import find_spec
        if all(find_spec(pkg) for pkg in ('pyscf', 'geometric', 'rdkit', 'numpy', 'scipy', 'dftd3')):
            print(MINIMUM)
            return 0
        return 1

    job = json.loads(Path('job.json').read_text(encoding='utf-8'))
    expected = profile(job['calculation'])
    if (job['protocol'], job['method']) != expected:
        raise ValueError('Unexpected calculation protocol')
    emit('start', protocol=expected[0], method=expected[1])
    result = compute(job['calculation'], int(sys.argv[1]), int(sys.argv[2]))
    Path('result.json').write_text(json.dumps(result, allow_nan=False), encoding='utf-8')
    return 0


if __name__ == '__main__':
    sys.exit(main())
