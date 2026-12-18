"""A single bounded gas-phase calculation. Run only in the worker child."""
import json
import math
import sys

METHOD = 'RKS B3LYP/def2-SVP, gas, singlet, grid 3'
PROTOCOL = 'stationary-v2'
OPEN_PROTOCOL = 'uks-minimum-v2'
OPEN_METHOD = 'UKS B3LYP-D3(BJ)/def2-SVP, gas, grid 3'
IRC_METHOD = 'RKS B3LYP-D3(BJ)/def2-SVP, gas, singlet, grid 2'
IRC_PROTOCOL = 'reaction-irc-v3'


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


def compute(spec, threads, memory_mb):
    import numpy as np
    from pyscf import dft, gto, lib
    from pyscf.geomopt.geometric_solver import kernel
    from pyscf.hessian.thermo import harmonic_analysis
    from importlib.metadata import version

    lib.num_threads(threads)
    reaction = 'reactants' in spec
    mult = spec.get('multiplicity', 1)
    if mult not in (1, 2, 3) or (mult > 1 and set(spec) != {'smiles', 'multiplicity'}):
        raise ValueError('Open-shell calculations require one SMILES minimum')
    if reaction or mult > 1:
        from dftd3.pyscf import d3_energy
    if reaction:
        from reaction import guess, follow, fragments
        atoms, charge = guess(spec), 0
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
            return d3_energy(mf, method='b3lyp', version='d3bj', atm=False)
        return mf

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

        def optimize(guess):
            scanner = guess.nuc_grad_method().as_scanner()
            ok, opt = kernel(scanner, maxsteps=45, **opts)
            if not ok:
                raise RuntimeError('Geometry optimization failed')
            final = scanner.base
            if not np.array_equal(final.mol.atom_coords(), opt.atom_coords()):
                raise RuntimeError('Final SCF geometry differs from optimizer result')
            if not final.converged or not math.isfinite(final.e_tot):
                raise RuntimeError('SCF failed')
            return scanner, opt

        scanner, opt, stability = stable_solution(
            optimize, mf, restricted=not start.spin, allow_restart=not saddle)
        mf = scanner.base
        energy = float(mf.e_tot)
        gradient = float(np.abs(scanner.de).max())
        if not math.isfinite(gradient) or gradient > 0.00045:
            raise RuntimeError('Residual gradient too large')
        hess = mf.Hessian().kernel()
        vib = harmonic_analysis(opt, hess, imaginary_freq=False)
        freq = np.asarray(vib['freq_wavenumber'])
        negative = int((freq < 0).sum())
        point = dict(energy_Eh=energy, stability=stability, max_gradient_Eh_per_bohr=gradient,
                     frequencies_cm1=freq.tolist(), xyz_angstrom=opt.atom_coords(unit='Angstrom').tolist())
        if mult > 1:
            point['s2'] = float(mf.spin_square()[0])
        if negative == 1:
            point['imaginary_mode'] = vib['norm_mode'][freq.argmin()].tolist()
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

    point, opt, hess = stationary(mol, saddle)
    data = dict(source='自算', method=METHOD, protocol=PROTOCOL, spin=mult-1, charge=charge,
                versions={p: version(p) for p in ('pyscf', 'geometric', 'rdkit')},
                threads=lib.num_threads(), memory_mb=memory_mb,
                start_angstrom=atoms, stationary=point, kind='saddle' if saddle else 'minimum')
    if reaction:
        data.update(protocol=IRC_PROTOCOL, method=IRC_METHOD, kind='reaction',
                    endpoints=follow(opt, hess, kohn_sham, endpoint))
        data['fragments'] = []
        for indices, atoms in fragments(spec):
            fragment = gto.M(atom=atoms, charge=0, spin=0, unit='Angstrom', basis='def2-svp',
                             verbose=0, max_memory=memory_mb)
            minimum, _, _ = stationary(fragment)
            data['fragments'].append(dict(indices=indices, **minimum))
        data['versions']['dftd3'] = version('dftd3')
    elif mult > 1:
        data.update(protocol=OPEN_PROTOCOL, method=OPEN_METHOD, multiplicity=mult,
                    scope='One UKS minimum at specified multiplicity. No ground-state ordering, excited state, barrier or crossing inferred.')
        data['versions']['dftd3'] = version('dftd3')
    elif saddle:
        # Follow both signs of the mode. Neither the reaction identity nor the direction is assumed.
        ends = list(descend(point, opt))
        data['displaced_minima'] = ends
        data['delta_E_from_each_minimum_kJ_mol'] = [
            (point['energy_Eh'] - end['energy_Eh']) * 2625.49964 for end in ends]
        data['scope'] = 'Unassigned endpoints. Inspect mode and both minima. Reported barriers are electronic.'
    else:
        data['scope'] = 'One local minimum. Check final connectivity. No barrier or rate information.'
    from thermochemistry import apply
    return apply(data)


def main():
    from pathlib import Path
    if sys.argv[1:] == ['--probe']:
        from importlib.util import find_spec
        if all(find_spec(pkg) for pkg in ('pyscf', 'geometric', 'rdkit', 'numpy', 'scipy', 'dftd3')):
            print(PROTOCOL)
            return 0
        return 1

    job = json.loads(Path('job.json').read_text(encoding='utf-8'))
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    expected = (IRC_PROTOCOL, IRC_METHOD) if 'reactants' in job['calculation'] else (PROTOCOL, METHOD)
    if 'multiplicity' in job['calculation']:
        expected = OPEN_PROTOCOL, OPEN_METHOD
    if (job['protocol'], job['method']) != expected:
        raise ValueError('Unexpected calculation protocol')
    result = compute(job['calculation'], int(sys.argv[1]), int(sys.argv[2]))
    Path('result.json').write_text(json.dumps(result, allow_nan=False), encoding='utf-8')
    return 0


if __name__ == '__main__':
    sys.exit(main())
