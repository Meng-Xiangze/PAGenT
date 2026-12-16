"""Small-molecule input contract. Submitting a job never loads or runs a DFT backend."""
import math
import os
from pathlib import Path
import subprocess
import sys


METHOD = 'RKS B3LYP/def2-SVP, gas, singlet, grid 3'
PROTOCOL = 'stationary-v1'
WORKER = Path(__file__).resolve().parents[2] / 'dft' / 'stationary.py'


def command():
    python = os.environ.get('PAGENT_DFT_PYTHON') or sys.executable
    return [python, '-I', '-B', '-X', 'utf8', str(WORKER)]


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
