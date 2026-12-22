"""Offline checks on the numerical path, independent of the agent or a quantum backend."""
import math
import numpy as np

from .protocol import DISPLACEMENT_BOHR, EPS_WATER, PCM_ORDER, S2_TOLERANCE, symmetric_hessian


def _same(a, b):
    return np.shape(a) == np.shape(b) and np.allclose(a, b, rtol=0, atol=1e-5)


def _curvature(events, atoms):
    """Rebuild the symmetric Cartesian Hessian from the two recorded gradients per axis."""
    if len(events) != 6 * atoms:
        raise ValueError('Missing displaced solvent gradients')
    rows = []
    for k in range(3 * atoms):
        pair = events[2*k:2*k+2]
        for sign, e in zip((-1, 1), pair):
            if e['coordinate'] != k or e['sign'] != sign or e['step_bohr'] != DISPLACEMENT_BOHR:
                raise ValueError('Inconsistent displacement grid')
        minus, plus = (np.asarray(e['gradient_Eh_bohr']) for e in pair)
        if minus.shape != (atoms,3) or plus.shape != minus.shape:
            raise ValueError('Wrong gradient size')
        rows.append((plus-minus).ravel()/(2*DISPLACEMENT_BOHR))
    return symmetric_hessian(np.asarray(rows))


def path(spec, result, events):
    """Reject missing, discontinuous or mismatched trace data, without rerunning DFT."""
    if not events or events[0].get('protocol') != result['protocol'] or events[0].get('method') != result['method']:
        raise ValueError('Calculation trace does not match this protocol')
    water = spec.get('medium') == 'water'
    if water and result.get('solvent') != dict(model='C-PCM', eps=EPS_WATER, lebedev_order=PCM_ORDER):
        raise ValueError('Incorrect solvent settings')
    spin, displaced = result['spin'], []
    for event in events:
        stage = event['stage']
        if stage == 'fragment':
            spin = event['spin']
        if 'converged' in event:
            if event['converged'] is not True or not math.isfinite(event['energy_Eh']):
                raise ValueError('SCF not converged along trajectory')
            if water and not math.isfinite(event.get('pcm_Eh', math.nan)):
                raise ValueError('Missing C-PCM contribution along trajectory')
            if spin and not abs(event.get('s2', math.inf) - spin*(spin+2)/4) <= S2_TOLERANCE:
                raise ValueError('Spin not resolved along trajectory')
            if stage in ('forward', 'backward') and not event.get('occupied_overlap_min', 1) >= .5:
                raise ValueError('Discontinuous IRC wavefunction')
        if stage == 'curvature':
            displaced.append(event)
        if water and stage == 'point':
            atoms = len(event['point']['xyz_angstrom'])
            if atoms > 1:
                _curvature(displaced, atoms)
            displaced.clear()
    if displaced:
        raise ValueError('Unassigned solvent gradients')
    if result['kind'] == 'scan':
        if [e['sample'] for e in events if e['stage']=='sample'] != result['samples']:
            raise ValueError('Scan table differs from trace')
        return
    observations = [e['point'] for e in events if e['stage']=='point']
    for point in (result['stationary'], *result.get('endpoints', []), *result.get('fragments', []),
                  *result.get('displaced_minima', [])):
        required = ('energy_Eh','xyz_angstrom','stability','frequencies_cm1')
        hit = next((observed for observed in observations
                    if all(observed[k] == point[k] for k in required)
                    and all(point.get(k) == v for k,v in observed.items())), None)
        if not hit:
            raise ValueError('Stationary point differs from numerical trace')
        observations.remove(hit)
    if result['kind'] != 'reaction':
        return
    ts = result['stationary']
    for end in result['endpoints']:
        direction = end['direction']
        branch = [e for e in events if e['stage']=='irc' and e['direction']==direction]
        if len(branch) < 3 or len(branch) != end['irc_points']:
            raise ValueError('Incomplete IRC path')
        if (not _same(branch[0]['xyz_angstrom'], ts['xyz_angstrom'])
                or abs(branch[0]['energy_Eh'] - ts['energy_Eh']) > 1e-6
                or not _same(branch[-1]['xyz_angstrom'], end['irc_endpoint_angstrom'])):
            raise ValueError('IRC trajectory endpoints differ from result')
        evaluations = [e for e in events if e['stage']==direction]
        if spec.get('multiplicity', 1) > 1 and any('occupied_overlap_min' not in e for e in evaluations[1:]):
            raise ValueError('Missing occupied space continuity data')
        for k, point in enumerate(branch):
            if point['index'] != k or not any(abs(e['energy_Eh']-point['energy_Eh']) < 1e-7 and
                    _same(e['xyz_angstrom'], point['xyz_angstrom']) for e in evaluations):
                raise ValueError('IRC point absent from gradient evaluations')
