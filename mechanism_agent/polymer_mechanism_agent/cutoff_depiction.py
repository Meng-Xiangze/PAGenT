"""Display-only finite cutoffs, resolved through recorded materializations."""
from rdkit import Chem


def resolved_cutoffs(job, edges):
    """Resolve declared local identities only through this path's expansion ledger."""
    declarations = job.get('display_cutoffs') or []
    if not declarations:
        return []
    contexts = job.get('contexts') or []
    ids = [item.get('id') for item in contexts]
    unique = {value for value in ids if value is not None and ids.count(value) == 1}
    instances = {}
    for edge in edges:
        if edge.get('event_kind') != 'context_expansion':
            continue
        snapshot = edge.get('context_after') or {}
        source = (snapshot.get('metadata') or {}).get('source_id')
        if source not in unique:
            continue
        for event in edge.get('expansion_ledger') or []:
            if event.get('event') != 'real_continuation_materialized':
                continue
            external = event.get('external_id')
            # A support-radius slice keeps the same exterior under id~atoms.
            bases = [external]
            if isinstance(external, str) and '~' in external:
                bases.append(external.split('~', 1)[0])
            for atom in event.get('local_to_global') or []:
                number = atom.get('map')
                if type(number) is not int or number <= 0:
                    continue
                for base in bases:
                    instances.setdefault((source, base, atom.get('local_id')), set()).add(number)
    def resolve(source, identity):
        if not isinstance(identity, dict):
            return None
        if 'map' in identity:
            number = identity['map']
            return number if type(number) is int and number > 0 else None
        candidates = instances.get((source, identity.get('external_id'), identity.get('local_id')), set())
        return next(iter(candidates)) if len(candidates) == 1 else None
    result = []
    for item in declarations:
        source = item.get('context_id')
        if source not in unique:
            continue
        anchor, cap = resolve(source, item.get('anchor')), resolve(source, item.get('cap'))
        if anchor and cap and anchor != cap:
            result.append((anchor, cap))
    return result


def cutoff_cap_indices(mol, cutoffs):
    """Only mark the declared cap while the exact bond and terminal cap survive."""
    by_map = {atom.GetAtomMapNum(): atom for atom in mol.GetAtoms() if atom.GetAtomicNum()}
    found = set()
    for anchor_map, cap_map in cutoffs:
        anchor, cap = by_map.get(anchor_map), by_map.get(cap_map)
        if anchor is None or cap is None or cap.GetAtomicNum() <= 1:
            continue
        bond = mol.GetBondBetweenAtoms(anchor.GetIdx(), cap.GetIdx())
        heavy = [a for a in cap.GetNeighbors() if a.GetAtomicNum() > 1]
        if (bond is None or bond.GetBondType() != Chem.BondType.SINGLE or bond.IsInRing()
                or len(heavy) != 1 or heavy[0].GetIdx() != anchor.GetIdx()
                or cap.GetFormalCharge() or cap.GetNumRadicalElectrons() or cap.GetIsotope()):
            continue
        found.add(cap.GetIdx())
    return found
