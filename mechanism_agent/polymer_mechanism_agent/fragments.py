"""Read-only projections of the numbered pool for geometry and reaction prototypes."""
from collections import defaultdict
from copy import deepcopy
from dataclasses import dataclass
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


def _local_atoms(molecule, numbers):
    """Keep the connecting paths and two shells. Never truncate rings or conjugation."""
    mol = graph(molecule, keep_hs=True)
    ids = {a.GetIntProp('number'): a.GetIdx() for a in mol.GetAtoms() if a.HasProp('number')}
    anchors = {ids[n] for n in numbers}
    anchors.update(a.GetIdx() for a in mol.GetAtoms() if a.GetFormalCharge() or a.GetNumRadicalElectrons())
    start = min(anchors)
    selected = {start}
    for end in anchors - {start}:
        selected.update(Chem.GetShortestPath(mol, start, end))
    for _ in range(2):
        selected |= {a.GetIdx() for i in selected for a in mol.GetAtomWithIdx(i).GetNeighbors()}
    stack = list(selected)
    while stack:
        i = stack.pop()
        for edge in mol.GetAtomWithIdx(i).GetBonds():
            j = edge.GetOtherAtomIdx(i)
            if j not in selected and (edge.IsInRing() or edge.GetIsConjugated() or edge.GetBondType() != Chem.BondType.SINGLE):
                selected.add(j)
                stack.append(j)
    return sorted(n for n, i in ids.items() if i in selected and mol.GetAtomWithIdx(i).GetAtomicNum() > 1)


ATTEMPTS = 32
SEED = 1234
SCOPE = ('Sampled reactant geometry only. No population, transition state, barrier, '
         'electronic-state or feasibility inference.')


@dataclass(frozen=True)
class Conformers:
    mol: Chem.Mol
    valid: list[int]
    force_field: str | None
    converged: int | None

    @property
    def method(self):
        if self.force_field == 'MMFF94s':
            return 'ETKDGv3 / MMFF94s'
        if self.force_field == 'UFF':
            return 'ETKDGv3 / UFF (incomplete MMFF94s parameters)'
        return 'ETKDGv3 only (incomplete MMFF94s and UFF parameters, no force-field optimization)'

    def distances(self, first, second):
        from rdkit.Chem import rdMolTransforms
        if first == second:
            raise ValueError('Choose distinct atoms')
        return [(rdMolTransforms.GetBondLength(self.mol.GetConformer(i), first, second), i) for i in self.valid]


def sample(mol):
    """Embed once and select at most one optimizer by complete parameter coverage."""
    import numpy as np
    from rdkit.Chem import AllChem
    from dft.protocol import matches_geometry
    if len(Chem.GetMolFrags(mol)) != 1 or any(not a.GetAtomicNum() for a in mol.GetAtoms()):
        raise ValueError('Choose distinct atoms on one finite fragment')
    if mol.GetNumAtoms(onlyExplicit=False) > 128:
        raise ValueError('Geometry sampling supports up to 128 atoms including H')
    mol = Chem.AddHs(mol)
    options = AllChem.ETKDGv3()
    options.randomSeed, options.numThreads = SEED, 1
    options.maxIterations = 50
    ids = list(AllChem.EmbedMultipleConfs(mol, ATTEMPTS, options))
    if not ids:
        raise ValueError('No conformers embedded')

    field = fits = None
    if AllChem.MMFFHasAllMoleculeParams(mol):
        field = 'MMFF94s'
        fits = AllChem.MMFFOptimizeMoleculeConfs(mol, numThreads=1, maxIters=500, mmffVariant=field)
    elif AllChem.UFFHasAllMoleculeParams(mol):
        field = 'UFF'
        fits = AllChem.UFFOptimizeMoleculeConfs(mol, numThreads=1, maxIters=500)

    # Missing coverage leaves the original embeddings untouched. Never report
    # failed or partially optimized coordinates as raw ETKDGv3 observations.
    converged = None
    if fits is not None:
        ids = [i for i, (flag, energy) in zip(ids, fits, strict=True) if flag == 0 and np.isfinite(energy)]
        converged = len(ids)
        if not converged:
            raise ValueError(f'No converged {field} conformer with finite energy')
    valid = [i for i in ids if np.isfinite(mol.GetConformer(i).GetPositions()).all()
             and matches_geometry(mol, mol.GetConformer(i))]
    if not valid:
        raise ValueError(f'No finite {field or "ETKDGv3"} conformer retaining declared stereochemistry')
    return Conformers(mol, valid, field, converged)


def _measure(pool, numbers, keep=None):
    from .chemistry_drawing import depiction_smiles
    molecule = next((m for m in pool.get('molecules', []) if numbers <= {a['number'] for a in m['atoms']}), None)
    if molecule is None:
        raise ValueError('Both numbered atoms must belong to one molecule in this view')
    caps = []
    size = sum(1 + (a.get('hydrogen') or 0) for a in molecule['atoms'])
    if keep is None and (molecule.get('open_sites') or size > 128):
        keep = _local_atoms(molecule, numbers)
    if keep is not None:
        ((molecule,),), caps = project([[molecule]], keep, pool['max_assigned_atom_number'])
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
    if not numbers <= ids.keys():
        raise ValueError('Both measured atoms must be retained')
    return sample(reactant), ids, smiles, caps


def geometry(session, pair, step=None, keep=None):
    pool = committed(session, step)[1]['before'] if step is not None else session.get('material_pool', {})
    ensemble, ids, smiles, caps = _measure(pool, set(pair), keep)
    values = ensemble.distances(*(ids[n] for n in pair))
    distances = [d for d, i in values]
    xyz = ensemble.mol.GetConformer(min(values)[1]).GetPositions()
    return dict(status='returned', pair=pair, before_step=step, mapped_smiles=smiles,
                caps=caps, method=ensemble.method, force_field=ensemble.force_field,
                seed=SEED, attempted=ATTEMPTS, embedded=ensemble.mol.GetNumConformers(),
                converged=ensemble.converged, usable=len(values),
                distance_A=dict(min=round(min(distances), 4), median=round(median(distances), 4),
                                max=round(max(distances), 4)),
                closest_xyz_A={str(n): xyz[i].round(4).tolist() for n, i in ids.items()}, scope=SCOPE)


def contact_facts(pool, pairs):
    """One reactant ensemble per molecule, never a condition for accepting an edit."""
    lines = []
    for molecule in pool['molecules']:
        atoms = {a['number'] for a in molecule['atoms']}
        local = sorted(pair for pair in pairs if set(pair) <= atoms)
        if not local:
            continue
        try:
            ensemble, ids, _, caps = _measure(pool, set().union(*local))
            labels = {n: ensemble.mol.GetAtomWithIdx(i).GetSymbol() + str(n) for n, i in ids.items()}
            rows = []
            for i, j in local:
                ds = [d for d, _ in ensemble.distances(ids[i], ids[j])]
                rows.append(f'{labels[i]}···{labels[j]} {min(ds):.2f}/{median(ds):.2f}')
            scope = 'H-capped fragment' if caps else 'molecule'
            lines.append(f'Reactant {scope}, {ensemble.method}, {len(ensemble.valid)}/{ATTEMPTS} usable, '
                         'sampled heavy-atom min/median Å (H transfer: donor–acceptor; geometry only, no TS or barrier): ' + '; '.join(rows))
        except (ValueError, RuntimeError) as exc:
            lines.append(f'Reactant distances unavailable for {local}: {exc}')
    return lines
