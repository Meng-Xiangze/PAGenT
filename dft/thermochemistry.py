"""Gas or continuum RRHO from saved geometries and Hessian frequencies. No SCF or optimization."""
import json
import math
import sys
from types import SimpleNamespace

import numpy as np
from pyscf import __version__ as pyscf_version, gto, lib, symm
from pyscf.data import nist
from pyscf.hessian import thermo


TEMPERATURE_K = 298.15
PRESSURE_PA = 100000
# Optimized Cartesian coordinates have small residual asymmetries. Keep this
# local to symmetry detection in the isolated worker, and record each sigma.
SYMMETRY_TOLERANCE = 0.01
# Inverse of harmonic_analysis's freq_au -> freq_wavenumber conversion.
AU_HZ = math.sqrt(nist.HARTREE2J / (nist.ATOMIC_MASS * nist.BOHR_SI**2)) / (2 * math.pi)


def totals(point, elements, charge, saddle, spin=0, correction=0.):
    xyz = np.asarray(point['xyz_angstrom'], dtype=float)
    modes = np.asarray(point['frequencies_cm1'], dtype=float)
    energy = point['energy_Eh']
    if (xyz.shape != (len(elements), 3) or not np.isfinite(xyz).all()
            or not math.isfinite(energy) or modes.ndim != 1 or not np.isfinite(modes).all()
            or (modes == 0).any() or (modes < 0).sum() != int(saddle)):
        raise ValueError('Invalid geometry, energy or vibrational modes for RRHO')
    mol = gto.M(atom=list(zip(elements, xyz)), unit='Angstrom', charge=charge, spin=spin,
                basis='def2-svp', verbose=0)
    real = modes[modes > 0]
    freq_au = real * (nist.LIGHT_SPEED_SI * 100 / AU_HZ)
    with lib.temporary_env(symm.geom, TOLERANCE=SYMMETRY_TOLERANCE):
        values = thermo.thermo(SimpleNamespace(mol=mol, e_tot=energy), freq_au,
                               temperature=TEMPERATURE_K, pressure=PRESSURE_PA)
    # Match the removal of translational and rotational modes in harmonic_analysis.
    rotor = thermo._get_rotor_type(values['rot_const'][0])
    expected = 0 if rotor == 'ATOM' else 3 * len(elements) - (5 if rotor == 'LINEAR' else 6)
    if len(modes) != expected:
        raise ValueError('Incomplete frequency list for RRHO')
    u, h, g = (float(values[k][0]) for k in ('E_tot', 'H_tot', 'G_tot'))
    if not all(map(math.isfinite, (u, h, g))):
        raise ValueError('Non-finite RRHO totals')
    return dict(u_Eh=u, h_Eh=h, g_Eh=g + correction, symmetry_number=int(values['sym_number'][0]),
                lowest_real_cm1=float(real.min()) if real.size else None)


def apply(result):
    """Only the accepted points enter the table. Keep descent diagnostics untouched."""
    spin = result['spin']
    water = result.get('medium') == 'water'
    # Ideal translation convention 1 bar -> 1 mol/L, one correction per independently
    # translating species. H and U retain their RRHO definitions.
    rt = nist.BOLTZMANN * TEMPERATURE_K
    correction = rt / nist.HARTREE2J * math.log(1000 * nist.AVOGADRO * rt / PRESSURE_PA) if water else 0.
    if spin and result['kind'] == 'reaction':
        if spin != 1 or result['charge'] != 0:
            raise ValueError('Expected one neutral doublet surface')
    elif spin:
        if (result['kind'] != 'minimum' or spin not in (1, 2) or result.get('multiplicity') != spin + 1
                or result.get('protocol') not in ('uks-minimum-v1', 'uks-minimum-v2')):
            raise ValueError('Invalid open-shell minimum for RRHO')
    elif result['kind'] not in ('minimum', 'saddle', 'reaction'):
        raise ValueError('Invalid stationary point for RRHO')
    elements = [atom for atom, _ in result['start_angstrom']]
    for p in [result['stationary'], *result.get('endpoints', []), *result.get('displaced_minima', [])]:
        p['thermal'] = totals(p, elements, result['charge'],
                              p is result['stationary'] and result['kind'] != 'minimum', spin, correction)
    for p in result.get('fragments', []):
        p['thermal'] = totals(p, [elements[i] for i in p['indices']], p.get('charge', 0),
                              False, p.get('spin', 0), correction)
    result['thermochemistry'] = dict(model='RRHO', temperature_K=TEMPERATURE_K, pressure_Pa=PRESSURE_PA,
                                    standard_state='ideal gas', pyscf=pyscf_version,
                                    symmetry_tolerance=SYMMETRY_TOLERANCE)
    if water:
        result['thermochemistry'].update(standard_state='1 mol/L aqueous', model='C-PCM + RRHO',
                                         concentration_mol_L=1.0, G_shift_per_species_Eh=correction,
                                         reference='1 bar ideal RRHO at solvated structure; G += RT ln(c° RT/p°)')
    if spin:
        result['thermochemistry']['electronic_degeneracy'] = spin + 1
    return result


if __name__ == '__main__':
    lib.num_threads(1)
    json.dump([apply(record) for record in json.load(sys.stdin)], sys.stdout, allow_nan=False)
