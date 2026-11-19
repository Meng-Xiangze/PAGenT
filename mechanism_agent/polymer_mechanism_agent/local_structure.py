"""Read local atom and bond facts from recorded reaction events."""

from copy import deepcopy
from rdkit import Chem


class LocalStructure:
    """Describe recorded reaction centers without changing a saved network."""

    def __init__(self, result):
        self.species = result['network']['species']
        self._cache = {}

    def _state(self, token):
        if token in self._cache:
            return self._cache[token]
        descriptor = self.species[token]
        snapshot = descriptor.get('snapshot')
        if snapshot is not None:
            atoms = {
                node['map']: {
                    'element': node['attrs']['element'],
                    'isotope': node['attrs'].get('isotope', 0),
                    'charge': node['attrs'].get('formal_charge', 0),
                    'radical': node['attrs'].get('radical_electrons', 0),
                    'polymer_origin': deepcopy(node['attrs'].get('polymer_origin')),
                }
                for node in snapshot.get('nodes', []) if node['map']
            }
            bonds = [(bond['a'], bond['b'], bond['attrs']['order'])
                     for bond in snapshot.get('bonds', [])]
            ports = snapshot.get('open_ports', [])
            hydrogen_counts = None
        else:
            graph = descriptor.get('graph')
            if not isinstance(graph, str):
                raise ValueError('Saved species has no readable molecular graph')
            options = Chem.SmilesParserParams()
            options.removeHs = False
            mol = Chem.MolFromSmiles(graph, options)
            if mol is None:
                raise ValueError('Saved species molecular graph could not be parsed')
            atoms = {
                atom.GetAtomMapNum(): {
                    'element': atom.GetSymbol(),
                    'isotope': atom.GetIsotope(),
                    'charge': atom.GetFormalCharge(),
                    'radical': atom.GetNumRadicalElectrons(),
                    'polymer_origin': None,
                }
                for atom in mol.GetAtoms() if atom.GetAtomMapNum()
            }
            bonds = [(bond.GetBeginAtom().GetAtomMapNum(),
                      bond.GetEndAtom().GetAtomMapNum(), bond.GetBondTypeAsDouble())
                     for bond in mol.GetBonds()]
            hydrogen_counts = {atom.GetAtomMapNum(): atom.GetTotalNumHs(includeNeighbors=True)
                               for atom in mol.GetAtoms() if atom.GetAtomMapNum()}
            ports = []
        neighbours = {atom_map: [] for atom_map in atoms}
        for a, b, order in bonds:
            if a not in atoms or b not in atoms:
                continue
            neighbours[a].append({'map': b, 'element': atoms[b]['element'], 'order': order})
            neighbours[b].append({'map': a, 'element': atoms[a]['element'], 'order': order})
        for atom_map, atom in atoms.items():
            atom['neighbors'] = sorted(neighbours[atom_map], key=lambda item: item['map'])
            atom['hydrogens'] = (hydrogen_counts[atom_map] if hydrogen_counts is not None
                                 else sum(n['element'] == 'H' for n in atom['neighbors']))
            atom['polymer_bound'] = bool(ports)
            atom['electronic_state'] = {
                key: descriptor[key] for key in ('kind', 'spin', 'manifold', 'term', 'site_maps')
                if descriptor.get(key) not in (None, [])
            }
            atom['continuation'] = [
                {k: port[k] for k in ('id', 'anchor_map', 'external_id', 'bond_order') if k in port}
                for port in ports if port.get('anchor_map') == atom_map
            ]
        self._cache[token] = atoms
        return atoms

    def _side(self, tokens):
        atoms = {}
        for token in tokens:
            current = self._state(token)
            if atoms.keys() & current.keys():
                raise ValueError('A mapped atom occurs in more than one reacting species')
            atoms.update(current)
        return atoms

    def event(self, event, atom_maps=None, details=False):
        """Return actual mapped bond edits and optionally nearby atom states.

        Atom lookups are restricted to species participating in this event.
        Open polymer continuations remain metadata rather than fictitious atoms.
        """
        before = self._side(event.get('reactant_tokens', []))
        after = self._side(event.get('product_tokens', []))
        maps = event.get('source_atom_maps') or []

        def identity(atom_map):
            atom = before.get(atom_map) or after.get(atom_map)
            if not atom or atom_map == 0:
                raise ValueError(f'Atom map {atom_map} is absent from this event')
            result = {'map': atom_map, 'element': atom['element']}
            if atom['isotope']:
                result['isotope'] = atom['isotope']
            return result

        center = []
        changed = set()
        for edit in event.get('physical_edits', []):
            a, b = (maps[index] for index in edit['atoms'])
            changed.update((a, b))
            center.append({'atoms': [identity(a), identity(b)],
                           'before': edit['before'], 'after': edit['after']})
        electronic_changes = []
        for field, kind in (('radical_edits', 'radical'), ('charge_edits', 'charge')):
            for edit in event.get(field, []):
                atom_map = edit.get('map')
                if atom_map is None:
                    atom_map = maps[edit['atom']]
                changed.add(atom_map)
                electronic_changes.append({'atom': identity(atom_map), 'kind': kind,
                                           'before': edit['before'], 'after': edit['after']})
        result = {'center': center, 'electronic_changes': electronic_changes, 'atoms': []}
        if details:
            selected = list(atom_maps) if atom_maps else sorted(changed)
            for atom_map in selected:
                label = identity(atom_map)
                result['atoms'].append({**label, 'before': deepcopy(before.get(atom_map)),
                                        'after': deepcopy(after.get(atom_map))})
        return result
