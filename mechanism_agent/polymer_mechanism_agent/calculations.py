"""Small-molecule input contract. Submitting a job never loads or runs a DFT backend."""
import math
import os
from pathlib import Path
import subprocess
import sys


METHOD = 'RKS B3LYP/def2-SVP, gas, singlet, grid 3'
PROTOCOL = 'stationary-v2'
OPEN_PROTOCOL = 'uks-minimum-v2'
OPEN_METHOD = 'UKS B3LYP-D3(BJ)/def2-SVP, gas, grid 3'
WORKER = Path(__file__).resolve().parents[2] / 'dft' / 'stationary.py'


def command(worker=WORKER):
    python = os.environ.get('PAGENT_DFT_PYTHON') or sys.executable
    return [python, '-I', '-B', '-X', 'utf8', str(worker)]


def environment():
    """The numerical child needs system libraries, not provider settings or the workspace."""
    keep = {'PATH', 'PATHEXT', 'WINDIR', 'SYSTEMROOT', 'COMSPEC', 'TEMP', 'TMP', 'TMPDIR',
            'HOME', 'USERPROFILE', 'HOMEDRIVE', 'HOMEPATH', 'LOCALAPPDATA', 'APPDATA',
            'PROGRAMDATA', 'LANG', 'LC_ALL', 'LD_LIBRARY_PATH', 'DYLD_LIBRARY_PATH'}
    return {k: v for k, v in os.environ.items() if k.upper() in keep}


def available():
    if not WORKER.is_file():
        return False
    try:
        probe = subprocess.run([*command(), '--probe'], env=environment(), stdin=subprocess.DEVNULL,
                               capture_output=True, timeout=15, creationflags=getattr(subprocess, 'CREATE_NO_WINDOW', 0))
    except (OSError, subprocess.TimeoutExpired):
        return False
    return probe.returncode == 0 and probe.stdout.strip() == PROTOCOL.encode()


ELEMENTS = {'H': 1, 'C': 6, 'N': 7, 'O': 8, 'F': 9, 'Si': 14, 'P': 15, 'S': 16, 'Cl': 17}


def model(smiles, multiplicity=1):
    """An explicit, capped model of an intermediate, not an open polymer."""
    from rdkit import Chem
    params = Chem.SmilesParserParams()
    params.allowCXSMILES = params.parseName = False
    mol = Chem.MolFromSmiles(smiles, params)
    if not mol or len(Chem.GetMolFrags(mol)) != 1:
        raise ValueError('Expected one connected molecule')
    for atom in mol.GetAtoms():
        atom.SetAtomMapNum(0)
    # A specified triplet has the same input identity in either O2 notation.
    if multiplicity == 3 and Chem.MolToSmiles(mol) == 'O=O':
        mol = Chem.MolFromSmiles('[O][O]')
    mol = Chem.AddHs(mol)
    minimum = 2 if multiplicity > 1 else 3
    if not minimum <= mol.GetNumAtoms() <= 18 or abs(Chem.GetFormalCharge(mol)) > 1:
        raise ValueError(f'Model must contain {minimum}–18 atoms including H, total charge -1, 0 or 1')
    unpaired = sum(a.GetNumRadicalElectrons() for a in mol.GetAtoms())
    if type(multiplicity) is not int or multiplicity not in (1, 2, 3) or unpaired != multiplicity - 1:
        raise ValueError('Multiplicity must match the explicit radical count plus one')
    for atom in mol.GetAtoms():
        if atom.GetSymbol() not in ELEMENTS or atom.GetIsotope():
            raise ValueError('Unsupported element or isotope')
    return mol


def calculation(args):
    """Normalize the physical input for a stable cache key. No paths, options or code."""
    if args.get('smiles'):
        from rdkit import Chem
        if 'geometry' in args or 'charge' in args:
            raise ValueError('A minimum takes only smiles')
        mult = args.get('multiplicity', 1)
        mol = model(args['smiles'], mult)
        spec = {'smiles': Chem.MolToSmiles(Chem.RemoveHs(mol))}
        if mult > 1:
            spec['multiplicity'] = mult
        return spec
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


def job(args, session):
    """Exactly one input form. Resolve step references before crossing the worker boundary."""
    fields = set(args) - {'action', 'template', 'question'}
    if fields in ({'smiles'}, {'smiles', 'multiplicity'}, {'geometry', 'charge'}):
        if not {'template', 'question'} <= set(args):
            raise ValueError('Include template and question for a standalone stationary point')
        spec = calculation(args)
        method, protocol = (OPEN_METHOD, OPEN_PROTOCOL) if 'multiplicity' in spec else (METHOD, PROTOCOL)
        return dict(calculation=spec, method=method, protocol=protocol,
                    template=args['template'].strip())
    from . import reaction_model
    if fields == {'step'}:
        op = next((x for x in session.get('exploration_log', [])
                   if x.get('kind') == 'step' and x['step'] == args['step']), None)
        if not op:
            raise ValueError('No active committed step with this number')
        step = session['journal'][op['call_id']]['result']
    elif fields == {'mapped_smiles', 'rule_id', 'atom_roles'}:
        step = reaction_model.proposed(args)
    else:
        raise ValueError('Use step, mapped_smiles + rule_id + atom_roles, smiles, or geometry + charge')
    return dict(calculation=reaction_model.model(step), method=reaction_model.METHOD,
                protocol=reaction_model.PROTOCOL,
                template=args.get('template', '').strip() or reaction_model.label(step))


def check_open_minimum(spec, result):
    """Check the requested high-spin determinant and the local minimum before indexing."""
    from rdkit import Chem
    from rdkit.Chem import rdDetermineBonds
    from .reaction_model import _energy
    mult = spec['multiplicity']
    mol = model(spec['smiles'], mult)
    elements = [a.GetSymbol() for a in mol.GetAtoms()]
    if (result['kind'] != 'minimum' or result['spin'] != mult - 1 or result['multiplicity'] != mult
            or result['charge'] != Chem.GetFormalCharge(mol)
            or [a for a, _ in result['start_angstrom']] != elements
            or result['thermochemistry']['electronic_degeneracy'] != mult):
        raise ValueError('Inconsistent open-shell minimum')
    point = result['stationary']
    _energy(point, elements)
    s2 = point['s2']
    target = (mult**2 - 1) / 4
    if not math.isfinite(s2) or abs(s2 - target) > 0.10:
        raise ValueError(f'Spin contamination: S^2={s2}, expected {target} within 0.10')
    # Infer adjacency only. Bond orders and spin localization cannot be read from XYZ.
    def pairs(m):
        return {frozenset((b.GetBeginAtomIdx(), b.GetEndAtomIdx())) for b in m.GetBonds()}
    coords = Chem.Conformer(len(elements))
    for i, xyz in enumerate(point['xyz_angstrom']):
        coords.SetAtomPosition(i, xyz)
    expected = pairs(mol)
    mol.AddConformer(coords)
    rdDetermineBonds.DetermineConnectivity(mol, useVdw=True, covFactor=1.25)
    if pairs(mol) != expected:
        raise ValueError('Open-shell minimum changed connectivity')
    result['spin_check'] = dict(multiplicity=mult, s2=s2, expected_s2=target, tolerance=0.10)


def check_stability(result):
    """Require the audit on every reported point, including isolated references."""
    restricted = result['spin'] == 0
    external = True if restricted else None
    points = [result['stationary'], *result.get('endpoints', []),
              *result.get('displaced_minima', []), *result.get('fragments', [])]
    for point in points:
        check = point.get('stability') or {}
        if (check.get('internal') is not True
                or check.get('rks_to_uks') is not external
                or type(check.get('restarts')) is not int
                or check.get('restarts') not in (0, 1)):
            raise ValueError('Missing or failed SCF stability check')
        if check['restarts']:
            drop = check.get('restart_drop_Eh', 0)
            if result['kind'] != 'minimum' or not math.isfinite(drop) or drop <= 0:
                raise ValueError('Invalid SCF restart')
    result['scf_stability'] = dict(internal=True, rks_to_uks=external, points=len(points),
                                   restarts=sum(p['stability']['restarts'] for p in points))


def energy_table(result):
    """Absolute totals in Eh. Legacy calculations retain empty thermal cells until postprocessing."""
    points = [('minimum' if result['kind'] == 'minimum' else 'saddle', result['stationary'])]
    points.extend((p['side'], p) for p in result.get('endpoints', []))
    points.extend(zip(('A', 'B'), result.get('displaced_minima', [])))
    points.extend(('isolated ' + p['smiles'], p) for p in result.get('fragments', []))
    rows = []
    for label, p in points:
        electronic = p['energy_Eh']
        # Use only real modes. 1 Eh/(h c) in inverse centimetres.
        zpe = math.fsum(f for f in p['frequencies_cm1'] if f > 0) / (2 * 219474.6313632)
        t = p.get('thermal', {})
        rows.append(dict(point=label, single_point_Eh=electronic,
                         u_Eh=t.get('u_Eh'), h_Eh=t.get('h_Eh'), g_Eh=t.get('g_Eh'),
                         zpe_Eh=zpe, zpe_scale=1.0, corrected_Eh=electronic + zpe))
    return rows


def annotate(result):
    """Record derived columns on new calculations and expose them on legacy records."""
    result['energies'] = energy_table(result)
    term = f"multiplicity {result['multiplicity']}" if result.get('spin') else 'singlet'
    conditions = (f'Gas, {term}. SPE at the optimized geometry, same method. '
                  'Unscaled harmonic ZPE from real modes only. ')
    t = result.get('thermochemistry')
    if t:
        if not all(row[k] is not None and math.isfinite(row[k])
                   for row in result['energies'] for k in ('u_Eh', 'h_Eh', 'g_Eh')):
            raise ValueError('Missing RRHO totals')
        conditions += (f"{t['model']}, {t['temperature_K']} K, {t['pressure_Pa']} Pa "
                       f"({t['pressure_Pa'] / 100000:g} bar), {t['standard_state']} standard state. "
                       'U, H and G are absolute totals including ZPE. Imaginary modes excluded. '
                       'No low-frequency cutoff. Very soft modes can strongly affect G.')
    else:
        conditions += 'Thermal totals pending postprocessing.'
    result['conditions'] = conditions
    if 'entry' in result:
        entry = result['entry']
        corrected = {row['point']: row['corrected_Eh'] for row in result['energies']}
        entry['with_unscaled_zpe_kJ_mol'] = {
            label: round((corrected['saddle'] - corrected[side]) * 2625.49964, 2)
            for label, side in [('forward', 'reactants'), ('reverse', 'products')]}
    return result


def reaction_differences(rows, reaction):
    """Project verified stationary points onto each available reference, in chemical direction."""
    sides = dict(zip(('reactants', 'products'), reaction.split('>>'), strict=True))
    side = next((name for name, smiles in sides.items() if '.' in smiles), None)
    points = {row['point']: row for row in rows if not row['point'].startswith('isolated ')}
    # Keep multiplicity even when two independently optimized fragments have the same SMILES.
    isolated = [row for row in rows if row['point'].startswith('isolated ')]
    names = sorted(row['point'].removeprefix('isolated ') for row in isolated)
    complete = side is not None and names == sorted(sides[side].split('.'))

    def delta(a, b):
        return round((a - b) * 2625.49964, 2)

    def differences(ts, reactants, products):
        return dict(forward=delta(ts, reactants), reverse=delta(ts, products),
                    products_minus_reactants=delta(products, reactants))

    summary = dict(reference='Activation (ΔE‡, ΔU‡, ΔH‡, ΔG‡, ΔE₀‡): forward = saddle minus reactants, '
                   'reverse = saddle minus products. Reaction = products minus reactants. '
                   'E is electronic. E₀, U, H and G include ZPE. Units: kJ/mol.')
    if side:
        summary['complex_side'] = side
        summary['reference'] += f' optimized_endpoints treats {side} as one complex.'
        if complete:
            summary['reference'] += f' separated_molecules replaces only {side} with isolated molecules. No BSSE correction.'
    for field, name in (('single_point_Eh', 'electronic_only'), ('corrected_Eh', 'with_unscaled_zpe'),
                        ('u_Eh', 'internal_energy'), ('h_Eh', 'enthalpy'), ('g_Eh', 'gibbs_free_energy')):
        ts = points['saddle'].get(field)
        ends = {k: points[k].get(field) for k in sides}
        if ts is None or None in ends.values():
            continue
        values = summary[name + '_kJ_mol'] = dict(optimized_endpoints=differences(ts, **ends))
        if complete and all(row.get(field) is not None for row in isolated):
            total = math.fsum(row[field] for row in isolated)
            values['complex_minus_separated'] = delta(ends[side], total)
            ends[side] = total
            values['separated_molecules'] = dict(side=side, **differences(ts, **ends))
    return summary
