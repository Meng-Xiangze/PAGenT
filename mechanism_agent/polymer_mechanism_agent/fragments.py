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


def preview_source(session, args):
    """A number refers to a committed step. An unnumbered preview uses the live check."""
    if 'step' in args:
        if 'check_id' in args:
            raise ValueError('Choose a pending check or a committed step')
        return committed(session, args['step'])
    pending = session.get('pending_step') or {}
    key = pending.get('call_id')
    if not key or args.get('check_id', key) != key:
        raise ValueError('No matching pending check')
    return key, session['journal'][key]['result']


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


def _reaction_sides(step):
    """Reveal one declared linear neighbour on copies, with the same IDs on both sides."""
    from pagent_engine.material_pool import pool_from_complete
    from .continuations import expand_periodic

    views = [step['before'], step['after']]
    last = max(v['max_assigned_atom_number'] for v in views)
    # A tail is already oriented. A network port cannot be treated as a free linear tail.
    tails = {u['id'] + ':' + label: u for u in step.get('pool', {}).get('repeat_units', ())
             for label in u.get('tails', {})}
    if not tails:
        return [v['molecules'] for v in views]
    sides = []
    for view in views:
        pool = pool_from_complete(dict(deepcopy(view), max_assigned_atom_number=last))
        ports = {p['boundary']: (m['mol_id'], p) for m in pool.molecules for p in m['open_sites']
                 if p.get('boundary') in tails}
        for key in sorted(ports):
            expand_periodic(pool, *ports[key], tails[key])
        sides.append(pool.complete()['molecules'])
    return sides


def prototype(step, keep=None):
    """A cut is shared by both sides and never changes the numbered pool."""
    roles = {int(n[2:]) if isinstance(n, str) else n for n in step['atom_roles'].values()}
    sides = _reaction_sides(step)
    # A committed electronic rearrangement may also edit bonds outside the primitive roles.
    left, right = ({(frozenset(b['atoms']), b['order']) for m in side for b in m['bonds']} for side in sides)
    changed = roles | {n for pair, _ in left ^ right for n in pair}
    # Extra sites enlarge the same connected region, never remove a participant.
    extra = set(keep or ())
    retained = set()
    for m in sides[0]:
        if not m.get('open_sites'):
            retained.update(a['number'] for a in m['atoms'] if a['element'] != 'H')
            continue
        anchors = changed.intersection(a['number'] for a in m['atoms'])
        retained.update(_local_atoms(m, anchors, reaction=True, extra=extra))
    if not extra <= retained:
        raise ValueError('keep must name participating heavy atoms')
    (before, after), caps = project(sides, retained, step['after']['max_assigned_atom_number'])
    model = dict(rule_id=step['rule_id'], before=dict(molecules=before), after=dict(molecules=after),
                 absorbed_photons=step.get('absorbed_photons'), photo=step.get('photo'),
                 **({'electron': step['electron']} if step.get('electron') else {}))
    return model, caps, sorted(retained)


def _local_atoms(molecule, numbers, *, reaction=False, extra=()):
    """Keep connected anchors. Geometry uses two shells, DFT cuts only at alkyl boundaries."""
    mol = graph(molecule, keep_hs=True)
    ids = {a.GetIntProp('number'): a.GetIdx() for a in mol.GetAtoms() if a.HasProp('number')}
    anchors = {ids[n] for n in numbers}
    anchors.update(a.GetIdx() for a in mol.GetAtoms() if a.GetFormalCharge() or a.GetNumRadicalElectrons())
    if not anchors:
        raise ValueError('No reaction centre in participating chain')
    start = min(anchors)
    selected = {start}
    for end in anchors - {start}:
        selected.update(Chem.GetShortestPath(mol, start, end))
    for _ in range(1 if reaction else 2):
        selected |= {a.GetIdx() for i in selected for a in mol.GetAtomWithIdx(i).GetNeighbors()}
    for end in {ids[n] for n in extra if n in ids} - selected:
        selected.update(Chem.GetShortestPath(mol, start, end))
    stack = list(selected)
    while stack:
        i = stack.pop()
        host = mol.GetAtomWithIdx(i)
        # An H cap may turn a remote methylene into a methyl end. Never put
        # that cap on a reaction atom, heteroatom, branch or conjugated site.
        can_cap = (reaction and i not in anchors and host.GetAtomicNum() == 6 and not host.IsInRing()
                   and host.GetHybridization() == Chem.HybridizationType.SP3
                   and host.GetTotalNumHs(includeNeighbors=True) == 2)
        for edge in host.GetBonds():
            j = edge.GetOtherAtomIdx(i)
            other = mol.GetAtomWithIdx(j)
            if not other.GetAtomicNum():
                if reaction and not can_cap:
                    raise ValueError(f"Open port at atom {host.GetIntProp('number')} would change the local substitution")
                continue
            cuttable = (can_cap and other.GetAtomicNum() == 6 and not other.IsInRing()
                        and other.GetHybridization() == Chem.HybridizationType.SP3)
            if j not in selected and (edge.IsInRing() or edge.GetIsConjugated() or edge.GetBondType() != Chem.BondType.SINGLE
                                      or (reaction and not cuttable)):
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
