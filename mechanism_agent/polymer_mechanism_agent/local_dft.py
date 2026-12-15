"""A single bounded, closed-shell gas-phase calculation. Run only in the worker child."""
import json
import math
import sys

METHOD = 'RKS B3LYP/def2-SVP, gas, singlet, grid 3'
PROTOCOL = 'stationary-v1'
ELEMENTS = {'H': 1, 'C': 6, 'N': 7, 'O': 8, 'F': 9, 'Si': 14, 'P': 15, 'S': 16, 'Cl': 17}


def model(smiles):
    """An explicit, capped model of an intermediate, not an open polymer."""
    from rdkit import Chem
    params = Chem.SmilesParserParams()
    params.allowCXSMILES = params.parseName = False
    mol = Chem.MolFromSmiles(smiles, params)
    if not mol or len(Chem.GetMolFrags(mol)) != 1:
        raise ValueError('Expected one connected molecule')
    mol = Chem.AddHs(mol)
    if not 3 <= mol.GetNumAtoms() <= 18 or abs(Chem.GetFormalCharge(mol)) > 1:
        raise ValueError('Model must contain 3–18 atoms including H, total charge -1, 0 or 1')
    for atom in mol.GetAtoms():
        if atom.GetSymbol() not in ELEMENTS or atom.GetNumRadicalElectrons() or atom.GetIsotope():
            raise ValueError('Unsupported element, isotope or open shell')
        atom.SetAtomMapNum(0)
    return mol


def calculation(args):
    """Normalize the physical input for a stable cache key. No paths, options or code."""
    if args.get('smiles'):
        from rdkit import Chem
        if 'geometry' in args or 'charge' in args:
            raise ValueError('A minimum takes only smiles')
        mol = model(args['smiles'])
        return {'smiles': Chem.MolToSmiles(Chem.RemoveHs(mol))}
    geom = args.get('geometry', [])
    charge = args.get('charge')
    if not 3 <= len(geom) <= 18 or type(charge) is not int or abs(charge) > 1:
        raise ValueError('A saddle needs 3–18 explicit atoms and total charge -1, 0 or 1')
    points = []
    for atom in geom:
        el, xyz = atom['element'], atom['xyz']
        if (el not in ELEMENTS or len(xyz) != 3 or
                not all(type(v) in (int, float) and -20 <= v <= 20 for v in xyz)):
            raise ValueError('Unsupported element or coordinates in angstrom')
        if any(math.dist(xyz, r) < 0.45 for _, r in points):
            raise ValueError('Overlapping atoms')
        points.append([el, list(map(float, xyz))])
    if (sum(ELEMENTS[el] for el, _ in points) - charge) % 2:
        raise ValueError('An even electron count is required')
    return {'geometry': points, 'charge': charge}


def initial(spec):
    if 'geometry' in spec:
        return spec['geometry'], spec['charge']
    from rdkit import Chem
    from rdkit.Chem import AllChem
    mol = model(spec['smiles'])
    if AllChem.EmbedMolecule(mol, randomSeed=1701) != 0:
        raise RuntimeError('3D embedding failed')
    xyz = mol.GetConformer().GetPositions().tolist()
    return [[atom.GetSymbol(), r] for atom, r in zip(mol.GetAtoms(), xyz)], Chem.GetFormalCharge(mol)


def compute(spec, threads, memory_mb):
    import numpy as np
    from pyscf import dft, gto, lib
    from pyscf.geomopt.geometric_solver import kernel
    from pyscf.hessian.thermo import harmonic_analysis
    from importlib.metadata import version

    lib.num_threads(threads)
    atoms, charge = initial(spec)
    saddle = 'geometry' in spec
    mol = gto.M(atom=atoms, charge=charge, spin=0, unit='Angstrom', basis='def2-svp',
                verbose=0, max_memory=memory_mb)

    def rks(molecule):
        mf = dft.RKS(molecule)
        mf.xc = 'b3lyp'
        mf.grids.level = 3
        mf.conv_tol = 1e-10
        return mf

    def stationary(start, ts=False):
        opts = {'transition': True, 'hessian': True} if ts else {}
        ok, opt = kernel(rks(start), maxsteps=45, **opts)
        if not ok:
            raise RuntimeError('Geometry optimization failed')
        mf = rks(opt)
        energy = float(mf.kernel())
        if not mf.converged or not math.isfinite(energy):
            raise RuntimeError('SCF failed')
        gradient = float(np.abs(mf.nuc_grad_method().kernel()).max())
        if not math.isfinite(gradient) or gradient > 0.00045:
            raise RuntimeError('Residual gradient too large')
        vib = harmonic_analysis(opt, mf.Hessian().kernel(), imaginary_freq=False)
        freq = np.asarray(vib['freq_wavenumber'])
        if not np.isfinite(freq).all() or (freq < 0).sum() != int(ts) or (ts and freq.min() > -50):
            raise RuntimeError('Unexpected vibrational modes (cm-1) ' + str(freq.round(1).tolist()))
        point = dict(energy_Eh=energy, max_gradient_Eh_per_bohr=gradient,
                     frequencies_cm1=freq.tolist(), xyz_angstrom=opt.atom_coords(unit='Angstrom').tolist())
        if ts:
            point['imaginary_mode'] = vib['norm_mode'][freq.argmin()].tolist()
        return point

    point = stationary(mol, saddle)
    data = dict(source='自算', method=METHOD, protocol=PROTOCOL, spin=0, charge=charge,
                versions={p: version(p) for p in ('pyscf', 'geometric', 'rdkit')},
                threads=lib.num_threads(), memory_mb=memory_mb,
                start_angstrom=atoms, stationary=point, kind='saddle' if saddle else 'minimum')
    if saddle:
        # Follow both signs of the mode. Neither the reaction identity nor the direction is assumed.
        mode = np.asarray(point['imaginary_mode'])
        shift = 0.18 * mode / np.linalg.norm(mode, axis=1).max()
        ends = []
        for direction in (-1, 1):
            coords = np.asarray(point['xyz_angstrom']) + direction * shift
            end = stationary(mol.set_geom_(coords, unit='Angstrom', inplace=False))
            if end['energy_Eh'] >= point['energy_Eh']:
                raise RuntimeError('Downhill endpoint not established')
            ends.append(end)
        data['displaced_minima'] = ends
        data['delta_E_from_each_minimum_kJ_mol'] = [
            (point['energy_Eh'] - end['energy_Eh']) * 2625.49964 for end in ends]
        data['scope'] = 'Unassigned endpoints. Inspect mode and both minima. Electronic energies only.'
    else:
        data['scope'] = 'One local minimum. Check final connectivity. No barrier or rate information.'
    return data


if __name__ == '__main__':
    from pathlib import Path
    spec = json.loads(Path('job.json').read_text(encoding='utf-8'))
    result = compute(spec, int(sys.argv[1]), int(sys.argv[2]))
    Path('result.json').write_text(json.dumps(result, allow_nan=False), encoding='utf-8')
