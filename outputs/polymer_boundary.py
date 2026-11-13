"""Continuation-port identity and a finite linear PMMA graft adapter.

Port classification is topology neutral: a connected graph with an open
continuation is a polymer region, not a complete small molecule. Actual
expansion requires a polymer-specific callback. The adapter below supports
only two independent linear PMMA continuations; crosslinked networks require
whole-network expansion and reconnection and are not implemented here.
"""
from rdkit import Chem
from reaction_rules_v3 import molecule


def components(graph, ports):
    """Assign open continuation ports to their *current* graph component."""
    mol = molecule(graph)
    anchors = {p['anchor_map'] for p in ports}
    seen = [a.GetAtomMapNum() for a in mol.GetAtoms() if a.GetAtomMapNum() in anchors]
    if len(seen) != len(set(seen)):
        raise ValueError('Continuation anchor map is not unique')
    answer = []
    for indices in Chem.GetMolFrags(mol, asMols=False):
        maps = sorted(mol.GetAtomWithIdx(i).GetAtomMapNum() for i in indices
                      if mol.GetAtomWithIdx(i).GetSymbol() != 'H')
        available = set(maps)
        attached = [dict(p) for p in ports if p['anchor_map'] in available
                    and p.get('status', 'open') == 'open']
        answer.append({'kind': 'polymer_region' if attached else 'complete_species',
                       'heavy_atom_maps': maps, 'ports': attached})
    return answer


class PolymerBoundary:
    """Classify components; use an explicit adapter before deciding a goal."""

    def __init__(self, ports, graft=None, scope='unspecified'):
        self.ports = [dict(p) for p in ports]
        self.graft = graft
        self.scope = scope
        if len({p['id'] for p in self.ports}) != len(self.ports):
            raise ValueError('Continuation port IDs must be unique')

    def describe(self, graph):
        return components(graph, self.ports)

    def resolve_target(self, graph, predicate):
        original = self.describe(graph)
        present = [p for c in original for p in c['ports']]
        raw = bool(predicate(graph))
        answer = {'initial_components': original,
                  'initial_status': 'unresolved' if present else 'complete',
                  'raw_graph_is_target': raw, 'ports': present,
                  'adapter_scope': self.scope}
        if not present:
            answer.update(status='target' if raw else 'not_target',
                          expansion_audit={'attempted': False,
                                           'reason': 'no_open_continuation_port'})
            return answer
        if self.graft is None:
            answer.update(status='unresolved', expansion_audit={
                'attempted': False, 'reason': 'no_polymer_graft_adapter'})
            return answer
        try:
            expanded = self.graft(graph)
            after_components = components(expanded['graph'], expanded['ports'])
            after_has_port = any(c['ports'] for c in after_components)
            after_matches = bool(predicate(expanded['graph']))
            # A graph that still carries a port is never a complete target,
            # even when its artificial finite drawing resembles that target.
            status = ('expanded_not_target' if not after_matches else
                      'unresolved' if after_has_port else 'target')
            answer.update(status=status, expansion_audit={
                'attempted': True, 'status': 'expanded',
                'graph': expanded['graph'], 'components': after_components,
                'old_port_ids': [p['id'] for p in present],
                'new_ports': expanded['ports'],
                'new_heavy_maps': expanded['new_heavy_maps'],
                'original_maps_preserved': expanded['original_maps_preserved'],
                'graph_is_target': after_matches,
                'remaining_open_ports': after_has_port})
        except (ValueError, RuntimeError) as exc:
            answer.update(status='unresolved', expansion_audit={
                'attempted': True, 'status': 'expansion_deferred',
                'reason': str(exc)})
        return answer


def pmma_graft_adapter(model, reserved_maps=()):
    """Build an actual linear-PMMA continuation template with fresh maps.

    The original PMMA guards must be unreacted. An ordinary, unmapped,
    non-isotopic artificial H is replaced at each old anchor present in the
    supplied graph. The adapter is not suitable for crosslinked networks,
    labeled caps, changed caps, or connections between distinct open ports.
    """
    from pmma_models import expand_boundary

    extended = expand_boundary(model, extra_units=1)
    template = molecule(extended['smiles'])
    original = molecule(model['smiles'])
    old_maps = {int(x) for x in model['roles']}
    new_maps = {int(x) for x in extended['roles']} - old_maps
    if new_maps.intersection(reserved_maps):
        raise ValueError('New continuation atom maps collide with another initial species')
    bymap = {a.GetAtomMapNum(): a.GetIdx() for a in template.GetAtoms()
             if a.GetSymbol() != 'H'}
    old_by_map = {a.GetAtomMapNum(): a for a in original.GetAtoms()
                  if a.GetSymbol() != 'H'}
    unseen = set(new_maps)
    groups = []
    while unseen:
        todo = [unseen.pop()]
        group = set(todo)
        while todo:
            for neighbor in template.GetAtomWithIdx(bymap[todo.pop()]).GetNeighbors():
                mapping = neighbor.GetAtomMapNum()
                if mapping in unseen:
                    unseen.remove(mapping)
                    group.add(mapping)
                    todo.append(mapping)
        attachments = [(a.GetAtomMapNum(), nb.GetAtomMapNum(),
                        template.GetBondBetweenAtoms(a.GetIdx(), nb.GetIdx()).GetBondType())
                       for a in template.GetAtoms() if a.GetAtomMapNum() in group
                       for nb in a.GetNeighbors() if nb.GetAtomMapNum() in old_maps]
        if len(attachments) != 1:
            raise ValueError('Linear PMMA adapter requires one old anchor per added fragment')
        root, anchor, bond_type = attachments[0]
        indices = {bymap[x] for x in group}
        indices.update(a.GetIdx() for a in template.GetAtoms() if a.GetSymbol() == 'H'
                       and any(n.GetIdx() in indices for n in a.GetNeighbors()))
        original_h = [a for a in old_by_map[anchor].GetNeighbors() if a.GetSymbol() == 'H']
        groups.append({'anchor': anchor, 'root': root, 'bond_type': bond_type,
                       'indices': indices, 'new_maps': sorted(group),
                       'anchor_h_count': len(original_h)})
    if {g['anchor'] for g in groups} != {p['anchor_map'] for p in model['ports']}:
        raise ValueError('Continuation template does not cover the model ports')

    def graft(graph):
        rw = Chem.RWMol(molecule(graph))
        present_maps = {a.GetAtomMapNum() for a in rw.GetAtoms() if a.GetAtomMapNum()}
        if present_maps.intersection(new_maps):
            raise ValueError('Continuation atom maps collide with existing species')
        before = set(present_maps)
        attached = []
        def index_for(mapping):
            found = [a.GetIdx() for a in rw.GetAtoms() if a.GetAtomMapNum() == mapping]
            if len(found) > 1:
                raise ValueError('Continuation anchor map is not unique')
            return found[0] if found else None
        for group in groups:
            anchor = index_for(group['anchor'])
            if anchor is None:
                continue
            hs = [a for a in rw.GetAtomWithIdx(anchor).GetNeighbors() if a.GetSymbol() == 'H']
            if len(hs) != group['anchor_h_count'] or any(a.GetIsotope() or a.GetAtomMapNum() for a in hs):
                raise ValueError('Changed or isotope-labeled artificial cap requires separate expansion')
            rw.RemoveAtom(hs[0].GetIdx())
            anchor = index_for(group['anchor'])
            copied = {}
            for i in sorted(group['indices']):
                atom = Chem.Atom(template.GetAtomWithIdx(i)); atom.SetNoImplicit(True)
                copied[i] = rw.AddAtom(atom)
            for bond in template.GetBonds():
                a, b = bond.GetBeginAtomIdx(), bond.GetEndAtomIdx()
                if a in copied and b in copied:
                    rw.AddBond(copied[a], copied[b], bond.GetBondType())
            root = next(i for i in copied if template.GetAtomWithIdx(i).GetAtomMapNum() == group['root'])
            rw.AddBond(anchor, copied[root], group['bond_type'])
            attached.extend(group['new_maps'])
        result = rw.GetMol(); Chem.SanitizeMol(result)
        after = {a.GetAtomMapNum() for a in result.GetAtoms() if a.GetAtomMapNum()}
        new_ports = [dict(p) for p in extended['ports'] if p['anchor_map'] in after]
        return {'graph': Chem.MolToSmiles(result), 'ports': new_ports,
                'new_heavy_maps': sorted(attached),
                'original_maps_preserved': before <= after}

    return graft, extended


def pmma_boundary(model, reserved_maps=()):
    graft, extended = pmma_graft_adapter(model, reserved_maps)
    return PolymerBoundary(model['ports'], graft, 'linear_PMMA_independent_ports'), extended
