"""Read-only projections of the numbered pool for geometry and reaction prototypes."""
from collections import defaultdict
from copy import deepcopy
from itertools import count
from statistics import median

from rdkit import Chem

from .endpoints import graph


def committed(session, number):
    for op in session.get('exploration_log', ()):
        if op.get('kind') == 'step' and op['step'] == number:
            return op['call_id'], session['journal'][op['call_id']]['result']
    raise ValueError('No active committed step with this number')


def _fragment(molecule, keep, caps):
    """Replace a severed ligand in its original stereo slot. Never split one partner."""
    from pagent_engine.material_pool import fill_port
    atoms = {a['number']: a for a in molecule['atoms']}
    retained = keep.intersection(atoms)
    if len(retained) == len(atoms) and not molecule.get('open_sites'):
        return molecule
    if not retained:
        raise ValueError('Each participating molecule needs a retained atom')
    if any(a.get('formal_charge') or a.get('unpaired_electrons') for n, a in atoms.items() if n not in retained):
        raise ValueError('Cannot remove a charge or radical from a participating molecule')
    selected = {n: deepcopy(a) for n, a in atoms.items() if n in retained}
    bonds = []

    def cap(n, ligand, port=0):
        h = caps[n, ligand, port]
        selected[h] = dict(number=h, element='H')
        bonds.append(dict(atoms=[n, h], order=1))
        fill_port(selected[n], ligand, h)

    original = graph(molecule, keep_hs=True)
    idx = {a.GetIntProp('number'): a.GetIdx() for a in original.GetAtoms() if a.HasProp('number')}
    for bond in molecule['bonds']:
        i, j = bond['atoms']
        if i in retained and j in retained:
            bonds.append(bond)
        elif (i in retained) != (j in retained):
            edge = original.GetBondBetweenAtoms(idx[i], idx[j])
            if bond['order'] != 1 or edge.GetIsAromatic() or edge.IsInRing():
                raise ValueError('Only non-ring single bonds may be capped')
            host, ligand = (i, j) if i in retained else (j, i)
            cap(host, ligand)
    counts = {}
    for site in molecule.get('open_sites', ()):
        n = site['atom']
        if n in retained:
            counts[n] = counts.get(n, 0) + 1
            cap(n, site.get('stereo_slot'), counts[n])
    part = dict(molecule, atoms=list(selected.values()), bonds=bonds, open_sites=[])
    check = graph(part, keep_hs=True)
    if len(Chem.GetMolFrags(check)) != 1:
        raise ValueError('Retain connecting atoms within each participating molecule')
    # Explicit caps can become indistinguishable from an original hydrogen.
    centers = sum('tetrahedral' in a for a in selected.values())
    doubles = sum('double_stereo' in a for a in selected.values()) // 2
    if centers or doubles:
        check = Chem.AddHs(check)
        Chem.AssignStereochemistry(check, cleanIt=True, force=True)
        specified = sum(s.specified == Chem.StereoSpecified.Specified for s in Chem.FindPotentialStereo(check))
        if specified != centers + doubles:
            raise ValueError('Capping loses a declared stereochemical relation')
    return part


def project(sides, keep, last_number):
    """Use the same cap numbers on both sides. Retain H with its host, including transfers."""
    molecules = [m for side in sides for m in side]
    elements = {a['number']: a['element'] for m in molecules for a in m['atoms']}
    heavy = {n for n, symbol in elements.items() if symbol != 'H'}
    selected = set(keep)
    if not selected or not selected <= heavy:
        raise ValueError('keep must contain participating heavy atom numbers only')
    for m in molecules:
        for b in m['bonds']:
            i, j = b['atoms']
            if i in selected and elements[j] == 'H':
                selected.add(j)
            if j in selected and elements[i] == 'H':
                selected.add(i)
    for molecule in molecules:
        if all(a['element'] == 'H' for a in molecule['atoms']):
            selected.update(a['number'] for a in molecule['atoms'])
    caps = defaultdict(count(max(last_number, max(elements)) + 1).__next__)
    result = [[_fragment(m, selected, caps) for m in side] for side in sides]
    details = [dict(host=n, replaced=ligand if not port else 'port', cap_H=h)
               for (n, ligand, port), h in caps.items()]
    return result, details


def prototype(step, keep):
    roles = {int(n[2:]) if isinstance(n, str) else n for n in step['atom_roles'].values()}
    sides = [step[k]['molecules'] for k in ('before', 'after')]
    # A committed electronic rearrangement may also edit bonds outside the primitive roles.
    left, right = ({(frozenset(b['atoms']), b['order']) for m in side for b in m['bonds']} for side in sides)
    changed = roles | {n for pair, _ in left ^ right for n in pair}
    needed = {a['number'] for m in sides[0] for a in m['atoms'] if a['element'] != 'H'} & changed
    if not needed <= set(keep):
        raise ValueError(f'Missing reaction atoms {sorted(needed-set(keep))}')
    (before, after), caps = project(sides, keep, step['after']['max_assigned_atom_number'])
    return dict(rule_id=step['rule_id'], before=dict(molecules=before), after=dict(molecules=after)), caps


def sample(mol, first, second):
    """One deterministic conformer ensemble, shared with the offline distance audit."""
    from rdkit.Chem import AllChem, rdMolTransforms
    from dft.protocol import matches_geometry
    if first == second or len(Chem.GetMolFrags(mol)) != 1 or any(not a.GetAtomicNum() for a in mol.GetAtoms()):
        raise ValueError('Choose distinct atoms on one finite fragment')
    if mol.GetNumAtoms(onlyExplicit=False) > 128:
        raise ValueError('Geometry sampling supports up to 128 atoms including H')
    mol = Chem.AddHs(mol)
    if not AllChem.MMFFHasAllMoleculeParams(mol):
        raise ValueError('Missing MMFF parameters')
    options = AllChem.ETKDGv3()
    options.randomSeed, options.numThreads = 1234, 1
    options.maxIterations = 50
    conformers = AllChem.EmbedMultipleConfs(mol, 32, options)
    if not len(conformers):
        raise ValueError('No conformers embedded')
    fits = AllChem.MMFFOptimizeMoleculeConfs(mol, numThreads=1, maxIters=500, mmffVariant='MMFF94s')
    values = [(rdMolTransforms.GetBondLength(mol.GetConformer(i), first, second), i)
              for i, (flag, _) in zip(conformers, fits, strict=True)
              if flag == 0 and matches_geometry(mol, mol.GetConformer(i))]
    if not values:
        raise ValueError('No converged MMFF94s conformer retaining declared stereochemistry')
    return mol, values


def geometry(session, pair, step=None, keep=None):
    from .chemistry_drawing import depiction_smiles
    pool = committed(session, step)[1]['before'] if step is not None else session.get('material_pool', {})
    molecule = next((m for m in pool.get('molecules', []) if set(pair) <= {a['number'] for a in m['atoms']}), None)
    if molecule is None:
        raise ValueError('Both numbered atoms must belong to one molecule in this view')
    caps = []
    if keep is not None:
        ((molecule,),), caps = project([[molecule]], keep, pool['max_assigned_atom_number'])
    if molecule.get('open_sites'):
        raise ValueError('A polymer fragment requires explicit keep for hydrogen capping')
    # Canonical mapped order makes the offline and live sampling seeds comparable.
    smiles = depiction_smiles(molecule)
    if not smiles:
        raise ValueError('Cannot represent the selected molecule')
    params = Chem.SmilesParserParams()
    params.removeHs = False
    reactant = Chem.MolFromSmiles(smiles, params)
    if reactant is None:
        raise ValueError('Cannot parse the selected molecule')
    ids = {a.GetAtomMapNum(): a.GetIdx() for a in reactant.GetAtoms()}
    if not set(pair) <= ids.keys():
        raise ValueError('Both measured atoms must be retained')
    mol, values = sample(reactant, *(ids[n] for n in pair))
    distances = [d for d, i in values]
    xyz = mol.GetConformer(min(values)[1]).GetPositions()
    return dict(status='returned', pair=pair, before_step=step, mapped_smiles=smiles,
                caps=caps, method='ETKDGv3 / MMFF94s, seed 1234, 32 attempts', embedded=mol.GetNumConformers(),
                converged=len(values), distance_A=dict(min=round(min(distances), 4), median=round(median(distances), 4),
                                                       max=round(max(distances), 4)),
                closest_xyz_A={str(n): xyz[i].round(4).tolist() for n, i in ids.items()},
                scope='Sampled force-field geometries only. No TS, barrier or electronic-state inference.')
