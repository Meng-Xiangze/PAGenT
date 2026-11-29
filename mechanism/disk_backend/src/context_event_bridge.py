"""Mapped reaction events on finite views of actual polymer continuations.

``C|`` state tokens point to a full, serializable PolymerContext snapshot and
its content-addressed provider. The typed RDKit view contains marked ``*``
continuation metadata, never capping atoms or reactive particles. A rule
whose required support reaches such a port yields a separate context expansion
event; the caller must enqueue the expanded state and re-enumerate chemistry.
"""
from collections import Counter, defaultdict, deque, OrderedDict
from copy import deepcopy
from contextvars import ContextVar
import hashlib
import json
from itertools import combinations_with_replacement

import networkx as nx
from rdkit import Chem, rdBase

from .chemical_state import (atom_inventory, canonical_key, context_atom_inventory,
    context_charge_inventory, context_electron_inventory, parse_molecule,
    validate_context_molecule, _component_invariants, normalize_ordinary_pairs, ChemicalStateError,
    ConnectedRadicalLimit, MAX_UNPAIRED_PER_COMPONENT, is_biradical, observe_electronic_limit)
from .generic_radical_rules import generate_context_specs
from .event_policy import (admits_connected_oxygen, atomic_radical_policy_context, canonical_family,
                           canonical_rule_fields, canonical_rule_id, oxygen_component_policy)
from .oxygen_reservoir import MAP_FLOOR as OXYGEN_MAP_FLOOR
from .ionic_event_rules import (RULE_VERSION as IONIC_RULE_VERSION,
    _proton_transfers, _carbonyl_additions,
    _carbonyl_eliminations, _substitutions, _e2_eliminations, hydride_transfers)
from .halogen_rules import carbon_halogen_heterolyses, halide_beta_abstractions
from .pi_xy_rules import ionic_specs as pi_xy_ionic_specs
from .photochemical_event_rules import photo_absorption_specs, photo_chemical_specs, apply_spec, complete_ordinary_spec
from .singlet_oxygen_rules import perepoxide_abstraction_specs, singlet_oxygen_specs
from .ros_rules import ros_continuation_specs
from .ros_state import annotate_superoxide
from .activation_reference import annotate_activation
from .hetero_event_rules import (IONIC_SILICON_RULES,
                                generate_context_specs as hetero_context_specs)
from .concerted_event_rules import generate_context_specs as concerted_context_specs
from .ozonolysis_rules import ozonolysis_specs
from .stereo_policy import stereo_edits_for
from .context_merge import merge_contexts
from .polymer_context import (PolymerContext, PolymerContextError, WindowInsufficient,
    RepeatingChainProvider, StaticBlockProvider, deserialize_provider, serialize_provider,
    graph_from_mol, graph_to_mol)

provider_from_spec = deserialize_provider


def _stable(value):
    return json.dumps(value, sort_keys=True, separators=(',', ':'), ensure_ascii=True)


def _resonance_invariant_snapshot(mol, snapshot):
    """Hash aromatic rings as one drawing, whichever Kekulé form was stored.

    Bond orders outside rings that RDKit can aromatize stay as recorded, so a
    real double bond is still a different state. The stored snapshot is not
    rewritten.
    """
    rw = Chem.RWMol(mol)
    for index in reversed(range(rw.GetNumAtoms())):
        if rw.GetAtomWithIdx(index).GetAtomicNum() == 0:
            rw.RemoveAtom(index)
    bare = rw.GetMol()
    try:
        Chem.Kekulize(bare, clearAromaticFlags=True)
    except (ValueError, RuntimeError):
        pass
    try:
        Chem.SanitizeMol(bare)
    except (ValueError, RuntimeError):
        return snapshot
    aromatic = set()
    for bond in bare.GetBonds():
        if bond.GetIsAromatic():
            aromatic.add(frozenset((bond.GetBeginAtom().GetAtomMapNum(),
                                    bond.GetEndAtom().GetAtomMapNum())))
    if not aromatic:
        return snapshot
    normalized = deepcopy(snapshot)
    touched = set()
    for bond in normalized['bonds']:
        if frozenset((bond['a'], bond['b'])) in aromatic:
            bond['attrs']['order'] = 1.5
            bond['attrs']['aromatic'] = True
            touched.add(bond['a'])
            touched.add(bond['b'])
    for node in normalized['nodes']:
        if node['map'] in touched:
            node['attrs']['aromatic'] = True
    return normalized


def _registered_event_signature(event):
    """Compare all rule-generated fields, excluding independently attached reviews.

    Physical replay recomputes ``validation``.  External assessment identifiers
    link subsequent work and do not replace the original energy or evidence.
    Any other added, removed or changed field must agree with the registered
    event generated from these reactants and conditions. A stored member id is
    compared as the merged rule it names.
    """
    event = annotate_activation(canonical_rule_fields(event))
    body = {key: value for key, value in event.items()
            if key not in ('validation', 'external_assessment_ids')}
    # An empty resonance list is "not supplied", same as omitting the field.
    for key in ('resonance_edits', 'resonance_charge_edits', 'resonance_radical_edits'):
        if body.get(key) in (None, [], ()):
            body.pop(key, None)
    return _stable(body)


def _join(mols):
    result = Chem.Mol(mols[0])
    for mol in mols[1:]:
        result = Chem.CombineMols(result, mol)
    return result


def _real_maps(mol):
    return {a.GetAtomMapNum() for a in mol.GetAtoms() if a.GetAtomicNum()}


def _typed_real_graph(mol):
    rw = Chem.RWMol(mol)
    for i in reversed(range(rw.GetNumAtoms())):
        if rw.GetAtomWithIdx(i).GetAtomicNum() == 0:
            rw.RemoveAtom(i)
    return graph_from_mol(rw.GetMol())


def _inventory(mol):
    return Counter((a.GetSymbol(), a.GetIsotope(), a.GetAtomMapNum())
                   for a in mol.GetAtoms() if a.GetAtomicNum())


def _electrons(mol):
    return sum(a.GetAtomicNum() - a.GetFormalCharge()
               for a in mol.GetAtoms() if a.GetAtomicNum())


def _mapped_view_key(mol, port_aliases=None):
    """Exact mapped typed view, including persistent continuation identities."""
    copy = Chem.Mol(mol)
    maximum = max((a.GetAtomMapNum() for a in copy.GetAtoms()), default=0)
    aliases = port_aliases or {}
    stubs = sorted((aliases.get(a.GetProp('_PolymerBoundaryPort'),
                                a.GetProp('_PolymerBoundaryPort')), a.GetIdx())
                   for a in copy.GetAtoms() if not a.GetAtomicNum())
    if maximum + len(stubs) > 2147483647:
        raise ValueError('No temporary identity space for continuation metadata')
    for offset, (_, i) in enumerate(stubs, maximum + 1):
        copy.GetAtomWithIdx(i).SetAtomMapNum(offset)
    return Chem.MolToSmiles(copy, canonical=True, isomericSmiles=True)


def _logical_port_id(ctx, port):
    """Undo composite-provider aliases for stable real continuation identity."""
    provider, external, identifier = ctx.provider, port['external_id'], port['id']
    namespace = ctx.metadata.get('map_namespace', '')
    while provider is not None and hasattr(provider, '_member'):
        ns, inner, child = provider._member(external)
        if ns is None or not identifier.startswith(ns + '::'):
            raise PolymerContextError('Continuation alias does not match composite provider')
        namespace, external, provider = ns, inner, child
        identifier = identifier[len(ns) + 2:]
    return _stable([namespace, identifier, external, port['anchor_map'], port['bond_order']])


def _logical_port_aliases(ctx):
    return {p['id']: _logical_port_id(ctx, p) for p in ctx.open_ports.values()}


def _charge(mol):
    return sum(a.GetFormalCharge() for a in mol.GetAtoms() if a.GetAtomicNum())


def _state_energy(reason='Polymer-boundary or electronic-state energy not parameterized'):
    return {'dH_bond_kJ_mol': None, 'dH_state_aware_kJ_mol': None,
            'state_energy_status': 'pending', 'state_energy_pending_reason': reason,
            'interpretation': 'Unknown energy is not zero, a barrier, or a photon energy.'}


def _continuation_groups(ctx):
    """Conservatively classify materialized components through known tails.

    Linear periodic templates expose exact unmaterialized intervals. Shared
    finite blocks are joined only when their supplied graph connects the two
    attachment atoms. If different external blocks have unresolved topology,
    retain their components together with an explicit uncertainty label.
    """
    parts = [set(c) for c in nx.connected_components(ctx.graph)]
    if len(parts) < 2:
        return [(parts[0], 'known_connected')] if parts else []
    by_atom = {m: i for i, part in enumerate(parts) for m in part}
    parent = list(range(len(parts)))
    uncertain = set()
    def find(i):
        while parent[i] != i:
            parent[i] = parent[parent[i]]
            i = parent[i]
        return i
    def union(i, j, unknown=False):
        a, b = find(i), find(j)
        if a != b:
            parent[b] = a
        if unknown:
            uncertain.update((i, j))
    ports = list(ctx.open_ports.values())
    anchored = {by_atom[p['anchor_map']] for p in ports}
    # An already materialized instance can span two graph fragments only if
    # a real cleavage occurred; it must not be reconstructed from its old
    # original template. A live port to an existing atom is an actual pending
    # external attachment and therefore proves connectivity.
    for p in ports:
        if p['external_id'] in ctx.instances and ctx.provider is not None:
            spec = ctx.provider.resolve(p['external_id'])
            local = None if spec is None else spec.get('connections', {}).get(p['id'])
            target = ctx.instances[p['external_id']].get(local)
            if target in by_atom:
                union(by_atom[p['anchor_map']], by_atom[target])
            else:
                uncertain.add(by_atom[p['anchor_map']])
    def leaf(external):
        provider, inner = ctx.provider, external
        namespace = ctx.metadata.get('map_namespace', '')
        while provider is not None and hasattr(provider, '_member'):
            namespace, inner, provider = provider._member(inner)
            if namespace is None:
                return None, external, None
        return namespace, inner, provider
    by_namespace = defaultdict(list)
    for port in ports:
        namespace, inner, provider = leaf(port['external_id'])
        by_namespace[(namespace, id(provider))].append((port, inner, provider))
    for (namespace, _), scoped in by_namespace.items():
        provider = scoped[0][2]
        if isinstance(provider, RepeatingChainProvider):
            try:
                known = []
                for external in ctx.instances:
                    ns, inner, leaf_provider = leaf(external)
                    prefix = provider.chain_id + ':'
                    if ns == namespace and leaf_provider is provider and inner.startswith(prefix):
                        known.append(int(inner[len(prefix):]))
                known.sort()
                if not known or any(not nx.has_path(v['graph'], v['left'], v['right'])
                                    for v in provider.templates.values()):
                    raise ValueError('Disconnected or unknown repeat template')
                classes = defaultdict(list)
                for port, inner, _ in scoped:
                    if port['external_id'] in ctx.instances:
                        continue
                    prefix = provider.chain_id + ':'
                    if not inner.startswith(prefix):
                        raise ValueError('Unknown repeating external instance')
                    index = int(inner[len(prefix):])
                    lower = max((x for x in known if x < index), default=None)
                    upper = min((x for x in known if x > index), default=None)
                    classes[(lower, upper)].append(by_atom[port['anchor_map']])
                for values in classes.values():
                    for i in values[1:]:
                        union(values[0], i)
            except (ValueError, KeyError, nx.NetworkXError):
                indices = sorted({by_atom[p['anchor_map']] for p, _, _ in scoped})
                for i in indices[1:]:
                    union(indices[0], i, unknown=True)
            continue
        shared = defaultdict(list)
        for port, _, _ in scoped:
            shared[port['external_id']].append(port)
        for external, group in shared.items():
            if len(group) < 2 or external in ctx.instances:
                continue
            spec = None if ctx.provider is None else ctx.provider.resolve(external)
            if spec is None:
                for port in group[1:]:
                    union(by_atom[group[0]['anchor_map']], by_atom[port['anchor_map']], unknown=True)
                continue
            for i, port in enumerate(group):
                for other in group[i + 1:]:
                    try:
                        a, b = spec['connections'][port['id']], spec['connections'][other['id']]
                        connected = nx.has_path(spec['graph'], a, b)
                    except (KeyError, nx.NetworkXError):
                        connected = None
                    if connected is not False:
                        union(by_atom[port['anchor_map']], by_atom[other['anchor_map']], unknown=connected is None)
        # Different hidden blocks of the *same* non-linear external network
        # may reconnect. Without their full topology do not assert separation.
        if len(shared) > 1:
            indices = sorted({by_atom[p['anchor_map']] for p, _, _ in scoped})
            for i in indices[1:]:
                if find(indices[0]) != find(i):
                    union(indices[0], i, unknown=True)
    groups = defaultdict(set)
    for i, part in enumerate(parts):
        groups[find(i)].update(part)
    result = []
    for root, atoms in groups.items():
        members = {i for i, part in enumerate(parts) if part & atoms}
        status = ('external_connectivity_unresolved' if members & uncertain else 'known_connected')
        result.append((atoms, status))
    return result


class ContinuationRadicalLimit(ConnectedRadicalLimit, PolymerContextError):
    pass


def _validate_continuation_radical_limit(ctx, *, ordinary=False):
    """Count radicals across segments known to reconnect beyond the window."""
    groups = _continuation_groups(ctx)
    for atoms, status in groups:
        radicals = sum(int(ctx.graph.nodes[m].get('radical_electrons', 0)) for m in atoms)
        charges=[int(ctx.graph.nodes[m].get('formal_charge',0)) for m in atoms]
        if any(q>0 for q in charges) and any(q<0 for q in charges):
            elements={ctx.graph.nodes[m].get('element'):m for m in atoms}
            co=(len(atoms)==2 and set(elements)=={'C','O'} and
                ctx.graph.has_edge(elements['C'],elements['O']) and
                ctx.graph[elements['C']][elements['O']].get('order')==3 and
                ctx.graph.nodes[elements['C']].get('formal_charge')==-1 and
                ctx.graph.nodes[elements['O']].get('formal_charge')==1 and
                not radicals and not any(p['anchor_map'] in atoms for p in ctx.open_ports.values()))
            if not co:
                from .chemical_state import local_charge_separation_exception
                material = graph_to_mol(ctx, include_boundary_stubs=True)
                indices = [a.GetIdx() for a in material.GetAtoms() if a.GetAtomMapNum() in atoms]
                if not local_charge_separation_exception(material, indices):
                    raise PolymerContextError('One real connected polymer species contains opposite formal charges')
        if radicals > MAX_UNPAIRED_PER_COMPONENT:
            if status == 'external_connectivity_unresolved':
                raise WindowInsufficient('External connectivity is unresolved for the two-radical limit')
            def component_details():
                for members, _ in groups:
                    counts = {m: int(ctx.graph.nodes[m].get('radical_electrons', 0)) for m in members}
                    yield {'atom_maps': members, 'radical_atom_maps': [m for m in counts if counts[m]],
                           'formal_unpaired_electrons': sum(counts.values())}
            raise ContinuationRadicalLimit(component_details, scope='real_polymer_continuation',
                message='A real connected polymer species exceeds two formal unpaired electrons')


def _connected_polymer_can_absorb(ctx, site_maps):
    """Use known external connectivity when checking the whole species."""
    site = set(site_maps)
    for atoms, _ in _continuation_groups(ctx):
        if site and site <= atoms:
            return (sum(int(ctx.graph.nodes[m].get('formal_charge', 0)) for m in atoms) == 0 and
                    not any(ctx.graph.nodes[m].get('radical_electrons', 0) for m in atoms))
    return False


def _rule_center_indices(source, spec):
    """Read support around actual edits and declared centers, not global redraws.

    Kekule/resonance normalization can redraw distant already-materialized
    rings. It remains recorded and replayed, but does not require an
    unbounded chain of continuation expansions at unrelated ring ports.
    """
    indexes = {i for field in ('physical_edits', 'electronic_representation_edits')
               for edit in spec.get(field, ()) for i in edit['atoms']}
    indexes.update(e.get('atom', e.get('source_index')) for field in
                   ('charge_edits', 'radical_edits')
                   for e in spec.get(field, ()))
    indexes.update(spec.get('event_center_atom_indices', ()))
    # A photon site is needed even where a peroxide has no formal bond or
    # radical redraw, or a resonance redraw concerns a different local atom.
    if spec.get('site_maps'):
        by_map = {a.GetAtomMapNum(): a.GetIdx() for a in source.GetAtoms() if a.GetAtomicNum()}
        try:
            indexes.update(by_map[m] for m in spec['site_maps'])
        except KeyError as exc:
            raise ValueError('A declared reaction site is absent from the source') from exc
    if any(i is None or not isinstance(i, int) or i < 0 or i >= source.GetNumAtoms()
           or not source.GetAtomWithIdx(i).GetAtomicNum() for i in indexes):
        raise ValueError('A continuation stub cannot be a reaction center')
    return indexes


def _rule_active_indices(source, spec):
    """Atoms actually changed, plus the photon site, excluding resonance redraw."""
    indexes = {i for field in ('physical_edits', 'electronic_representation_edits')
               for edit in spec.get(field, ()) for i in edit['atoms']}
    indexes.update(e.get('atom', e.get('source_index')) for field in ('charge_edits', 'radical_edits')
                   for e in spec.get(field, ()))
    if spec.get('event_kind') in ('photon_absorption', 'electronic_transition', 'energy_transfer') and spec.get('site_maps'):
        by_map = {a.GetAtomMapNum(): a.GetIdx() for a in source.GetAtoms() if a.GetAtomicNum()}
        try:
            indexes.update(by_map[m] for m in spec['site_maps'])
        except KeyError as exc:
            raise ValueError('A declared photon site is absent from the source') from exc
    if any(i is None or not isinstance(i, int) or i < 0 or i >= source.GetNumAtoms()
           or not source.GetAtomWithIdx(i).GetAtomicNum() for i in indexes):
        raise ValueError('A continuation stub cannot be a reaction center')
    return indexes


def _with_stereo_records(source, raw):
    """Record the stereochemical assignments invalidated by this source edit."""
    spec = dict(raw)
    edits = [edit for field in ('initial_representation_edits', 'resonance_edits',
                                'electronic_representation_edits', 'physical_edits')
             for edit in spec.get(field, ())]
    expected = stereo_edits_for(source, edits)
    atoms = list(spec.get('stereo_edits', ()))
    declared = {e.get('atom', e.get('source_index')) for e in atoms}
    declared.update(spec.get('stereo_center_indices', ()))
    atoms.extend(e for e in expected['stereo_edits'] if e['atom'] not in declared)
    spec['stereo_edits'] = atoms
    for field in ('stereo_bond_edits', 'stereo_direction_edits'):
        items = list(spec.get(field, ()))
        declared = {tuple(sorted(e['atoms'])) for e in items}
        items.extend(e for e in expected[field] if tuple(sorted(e['atoms'])) not in declared)
        spec[field] = items
    return spec


_RESONANCE_CACHE = OrderedDict()
_RESONANCE_CACHE_LIMIT = 256


def _resonance_cache_key(mol, ports, max_forms, policy):
    """Mapped drawing plus port identity. A miss only recomputes; it never changes a class."""
    try:
        smiles = Chem.MolToSmiles(mol, canonical=True, isomericSmiles=True)
        port_key = json.dumps(ports, sort_keys=True, default=str)
    except (TypeError, ValueError):
        return None
    return (smiles, port_key, max_forms, policy)


def _copy_resonance(result):
    return {**result, 'forms': [Chem.Mol(form) for form in result['forms']]}


def context_resonance_forms(mol, ports, *, max_forms=128, policy='restricted_ions'):
    """Bounded resonance class for typed real atoms and immutable port identities.

    The returned Mols are independent copies; ``key``/``mapped_key`` encode
    port identity but do not turn metadata stubs into material atoms. A
    terminal C(+)-O(-) resonance drawing is normalized to C=O before the
    bounded enumeration, avoiding an exponential number of equivalent polar
    combinations on polymers with many carbonyls. A truncated result cannot
    prove two differing classes are inequivalent.
    """
    if isinstance(max_forms, bool) or not isinstance(max_forms, int) or max_forms < 1:
        raise ValueError('max_forms must be a positive integer')
    cache_key = _resonance_cache_key(mol, ports, max_forms, policy)
    cached = None if cache_key is None else _RESONANCE_CACHE.get(cache_key)
    if cached is not None:
        _RESONANCE_CACHE.move_to_end(cache_key)
        return _copy_resonance(cached)
    validate_context_molecule(mol, ports, policy=policy, state_scope='representation')
    original = Chem.Mol(mol)
    invariants = _component_invariants(original)
    max_map = max((a.GetAtomMapNum() for a in original.GetAtoms()), default=0)
    ordered_ports = {p['id']: i + max_map + 1 for i, p in
                     enumerate(sorted(ports, key=lambda item: item['id']))}
    if any(m > 2147483647 for m in ordered_ports.values()):
        raise ValueError('Cannot assign temporary canonicalization identities to continuation metadata')

    def encode(value, mapped):
        copy = Chem.Mol(value)
        for atom in copy.GetAtoms():
            if atom.GetAtomicNum() == 0:
                atom.SetAtomMapNum(ordered_ports[atom.GetProp('_PolymerBoundaryPort')])
            elif not mapped:
                atom.SetAtomMapNum(0)
        return Chem.MolToSmiles(copy, canonical=True, isomericSmiles=True)

    def acceptable(candidate):
        try:
            with rdBase.BlockLogs():
                Chem.SanitizeMol(candidate)
            validate_context_molecule(candidate, ports, policy=policy, state_scope='representation')
            return _component_invariants(candidate) == invariants
        except (ValueError, RuntimeError):
            return False

    def normalize_carbonyl(value):
        # Collapse a locally equivalent closed-shell polar C+-O- contributor
        # to one neutral representative. This is an identity operation only;
        # physical event records continue to retain their own notation edits.
        from .chemical_state import normalize_acid_resonance
        current = normalize_acid_resonance(value)
        while True:
            changed = False
            for bond in current.GetBonds():
                left, right = bond.GetBeginAtom(), bond.GetEndAtom()
                if {left.GetSymbol(), right.GetSymbol()} != {'C', 'O'}:
                    continue
                carbon, oxygen = (left, right) if left.GetSymbol() == 'C' else (right, left)
                if (bond.GetBondType() != Chem.BondType.SINGLE or oxygen.GetDegree() != 1 or
                        carbon.GetFormalCharge() != 1 or oxygen.GetFormalCharge() != -1 or
                        carbon.GetNumRadicalElectrons() or oxygen.GetNumRadicalElectrons() or
                        carbon.GetChiralTag() != Chem.ChiralType.CHI_UNSPECIFIED or
                        oxygen.GetChiralTag() != Chem.ChiralType.CHI_UNSPECIFIED):
                    continue
                rw = Chem.RWMol(current)
                rw.GetBondBetweenAtoms(carbon.GetIdx(), oxygen.GetIdx()).SetBondType(Chem.BondType.DOUBLE)
                rw.GetAtomWithIdx(carbon.GetIdx()).SetFormalCharge(0)
                rw.GetAtomWithIdx(oxygen.GetIdx()).SetFormalCharge(0)
                candidate = rw.GetMol()
                if acceptable(candidate):
                    current, changed = candidate, True
                    break
            if not changed:
                return current

    normalized = normalize_carbonyl(original)
    from .resonance import enumerate_resonance
    drawn = enumerate_resonance(normalized, max_forms=max_forms, charge_separation=False)
    seen = {}
    truncated = drawn['truncated']
    for candidate in drawn['forms']:
        if not acceptable(candidate):
            continue
        candidate = normalize_carbonyl(candidate)
        mapped = encode(candidate, True)
        if mapped in seen:
            continue
        if len(seen) >= max_forms:
            truncated = True
            break
        seen[mapped] = candidate
    if not seen:
        seen[encode(normalized, True)] = normalized
    result = {'forms': [seen[key] for key in sorted(seen)],
            'mapped_key': min(seen), 'key': min(encode(value, False) for value in seen.values()),
            'truncated': truncated, 'forms_count': len(seen),
            'carbonyl_polar_forms': 'collapsed to neutral, locally validated representative'}
    if cache_key is not None:
        _RESONANCE_CACHE[cache_key] = result
        if len(_RESONANCE_CACHE) > _RESONANCE_CACHE_LIMIT:
            _RESONANCE_CACHE.popitem(last=False)
    return _copy_resonance(result)


# Optional verifier-only observation; never stored on events or in checkpoints.
support_cause_sink = ContextVar("pagent_support_cause_sink", default=None)
support_failure_sink = ContextVar("pagent_support_failure_sink", default=None)

class ContextEventBridge:
    """Augment an ordinary UnifiedReactionNetwork with polymer states."""

    def __init__(self, network, *, support_radius=1, oxygen_reservoir=False):
        if isinstance(support_radius, bool) or not isinstance(support_radius, int) or support_radius < 0:
            raise ValueError('support_radius must be a nonnegative integer')
        self.network = network
        self.support_radius = support_radius
        self.descriptors = network.descriptors
        self.energy = network.energy
        self.policy = network.policy
        self.deferred = network.deferred
        self.generation_trace = network.generation_trace
        self._fingerprints = {}
        self._context_views = OrderedDict()
        self._instance_maps = {}
        self._map_owners = {}
        self._occupied_maps = set()
        self._feed_maps = set()
        self._next_map = 1
        self._oxygen_reservoir = oxygen_reservoir

    def _polymer_map_max(self, maps):
        if self._oxygen_reservoir:
            return max((m for m in maps if m < OXYGEN_MAP_FLOOR), default=0)
        return max(maps, default=0)

    @staticmethod
    def _instance_identity(ctx, external):
        if ctx.provider is not None and hasattr(ctx.provider, 'instance_identity'):
            value = ctx.provider.instance_identity(external)
            if value is not None:
                return tuple(value)
        return ctx.metadata['map_namespace'], external

    @staticmethod
    def _namespace(snapshot, source_id=None):
        metadata = snapshot.get('metadata', {})
        if metadata.get('map_namespace'):
            return metadata['map_namespace']
        seed = {'provider': snapshot.get('provider_sha256'), 'source_id': metadata.get('source_id', source_id),
                'initial_atoms': sorted(row['map'] for row in snapshot['nodes']),
                'initial_instances': snapshot.get('instances', [])}
        return 'chain:' + hashlib.sha256(_stable(seed).encode('ascii')).hexdigest()[:24]

    def set_finite_cutoffs(self, contexts, cutoffs):
        # A fully materialized finite polymer has no provider ports, but a product
        # retaining an explicitly modeled truncation still represents that chain.
        roots = defaultdict(list)
        for item in contexts:
            roots[item.get('id')].append(item['snapshot'])
        self._finite_cutoffs = []
        for entry in cutoffs:
            source = entry.get('context_id')
            if not source or len(roots[source]) != 1:
                continue
            snapshot = roots[source][0]
            known = {row['map'] for row in snapshot['nodes']}
            identity = self._namespace(snapshot, source)
            self._finite_cutoffs.append((identity, known, entry.get('anchor'), entry.get('cap')))

    def has_finite_chain_cutoff(self, mol):
        declarations = getattr(self, '_finite_cutoffs', ())
        if not declarations:
            return False
        atoms = {a.GetAtomMapNum(): a for a in mol.GetAtoms() if a.GetAtomicNum() > 1}
        def mapped(identity, known, location):
            if not isinstance(location, dict):
                return None
            if 'map' in location:
                value = location['map']
                return value if type(value) is int and value in known else None
            local = location.get('local_id')
            key = _stable({'type': type(local).__name__, 'value': local})
            entry = self._instance_maps.get((identity, location.get('external_id')), {}).get(key)
            return entry['map'] if entry else None
        for identity, known, a, b in declarations:
            anchor, cap = atoms.get(mapped(identity, known, a)), atoms.get(mapped(identity, known, b))
            if anchor is None or cap is None or cap.GetFormalCharge() or cap.GetNumRadicalElectrons() or cap.GetIsotope():
                continue
            bond = mol.GetBondBetweenAtoms(anchor.GetIdx(), cap.GetIdx())
            if (bond is not None and bond.GetBondType() == Chem.BondType.SINGLE and not bond.IsInRing()
                    and sum(n.GetAtomicNum() > 1 for n in cap.GetNeighbors()) == 1):
                return True
        return False

    def _register_context(self, ctx):
        namespace = ctx.metadata.get('map_namespace')
        if not namespace:
            namespace = self._namespace(ctx.snapshot())
            ctx.metadata['map_namespace'] = namespace
        if not isinstance(namespace, str) or not namespace:
            raise PolymerContextError('Polymer map namespace must be a nonempty string')
        for external, mapping in ctx.instances.items():
            owner = self._instance_identity(ctx, external)
            if len(owner) != 2 or any(not isinstance(x, str) or not x for x in owner):
                raise PolymerContextError('External instance needs a stable namespace and identity')
            entry = self._instance_maps.setdefault(owner, {})
            if getattr(self._instance_maps, '_disk_mapping', False):
                entry = deepcopy(entry)
            for local, atom_map in mapping.items():
                key = _stable({'type': type(local).__name__, 'value': local})
                prior = entry.get(key)
                if prior is not None and prior['map'] != atom_map:
                    raise PolymerContextError('An external-instance atom acquired two global maps')
                claimed = self._map_owners.get(atom_map)
                if claimed is not None and claimed != (owner[0], owner[1], key):
                    raise PolymerContextError('A global map belongs to two external-instance atoms')
                if atom_map in self._feed_maps:
                    raise PolymerContextError('A polymer instance atom collides with an initial feed atom')
                entry[key] = {'local_id': local, 'map': atom_map}
                self._map_owners[atom_map] = (owner[0], owner[1], key)
                attrs = ctx.graph.nodes[atom_map]
                origin = deepcopy(attrs.get('polymer_origin', {}))
                origin.setdefault('namespace', owner[0])
                origin.setdefault('external_id', owner[1])
                origin.setdefault('local_id', local)
                attrs['polymer_origin'] = origin
            if getattr(self._instance_maps, '_disk_mapping', False):
                self._instance_maps[owner] = entry
        self._occupied_maps.update(ctx.graph)
        self._occupied_maps.update(ctx.reserved_maps)
        if hasattr(self, '_disk_store'):
            local = set(ctx.graph) | set(ctx.reserved_maps)
            self._next_map = max(self._next_map, self._polymer_map_max(local) + 1)
        else:
            self._next_map = max(self._next_map, self._polymer_map_max(self._occupied_maps) + 1)

    def export_runtime_state(self):
        """Persist map identities used by every explored branch."""
        rows = []
        for (namespace, external), atoms in sorted(self._instance_maps.items()):
            rows.append({'namespace': namespace, 'external_id': external,
                         'atoms': [deepcopy(atoms[key]) for key in sorted(atoms)]})
        return {'version': 'context-map-registry-v1', 'instances': rows,
                'occupied_maps': sorted(self._occupied_maps), 'feed_maps': sorted(self._feed_maps),
                'next_map': self._next_map}

    def restore_runtime_state(self, value):
        if not value:
            return
        if value.get('version') != 'context-map-registry-v1':
            raise PolymerContextError('Unsupported context map-registry checkpoint')
        self._instance_maps, self._map_owners = {}, {}
        self._occupied_maps = set(value['occupied_maps'])
        self._feed_maps = set(value['feed_maps'])
        self._next_map = value['next_map']
        for row in value['instances']:
            owner = (row['namespace'], row['external_id'])
            if owner in self._instance_maps:
                raise PolymerContextError('Duplicate instance in context map checkpoint')
            self._instance_maps[owner] = {}
            for item in row['atoms']:
                local, mapping = item['local_id'], item['map']
                key = _stable({'type': type(local).__name__, 'value': local})
                if mapping in self._map_owners or mapping in self._feed_maps:
                    raise PolymerContextError('Conflicting map in context map checkpoint')
                self._instance_maps[owner][key] = {'local_id': local, 'map': mapping}
                self._map_owners[mapping] = (owner[0], owner[1], key)
        if (not set(self._map_owners) <= self._occupied_maps or
                not self._feed_maps <= self._occupied_maps or
                self._next_map <= self._polymer_map_max(self._occupied_maps)):
            raise PolymerContextError('Invalid occupied-map ledger in checkpoint')

    def _allocator_transaction(self, ctx):
        if hasattr(self, '_disk_store'):
            instances, owners = {}, {}
            occupied = set(ctx.graph) | set(ctx.reserved_maps)
            cursor = [max(self._next_map, self._polymer_map_max(occupied) + 1)]
            def allocate(external, local_nodes, used):
                owner = self._instance_identity(ctx, external)
                existing = instances.get(owner, self._instance_maps.get(owner))
                if existing is not None:
                    keys = [_stable({'type': type(local).__name__, 'value': local}) for local in local_nodes]
                    if set(keys) != set(existing):
                        raise WindowInsufficient('External instance atom definition differs from prior branch')
                    maps = [existing[key]['map'] for key in keys]
                    if set(maps) & set(used):
                        raise WindowInsufficient('External instance atoms already exist in another current component')
                    return maps
                entry, maps = {}, []
                for local in local_nodes:
                    while cursor[0] in self._occupied_maps or cursor[0] in occupied or cursor[0] in used:
                        cursor[0] += 1
                    if self._oxygen_reservoir and cursor[0] >= OXYGEN_MAP_FLOOR:
                        raise WindowInsufficient('Polymer atom map namespace exhausted')
                    mapping = cursor[0]; cursor[0] += 1
                    key = _stable({'type': type(local).__name__, 'value': local})
                    entry[key] = {'local_id': local, 'map': mapping}
                    owners[mapping] = (owner[0], owner[1], key)
                    occupied.add(mapping); maps.append(mapping)
                instances[owner] = entry
                return maps
            def commit():
                for owner,entry in instances.items():self._instance_maps[owner] = entry
                for mapping,owner in owners.items():self._map_owners[mapping] = owner
                self._occupied_maps.update(occupied)
                self._next_map = max(cursor[0], self._polymer_map_max(occupied) + 1)
            return allocate, commit
        instances = deepcopy(self._instance_maps)
        owners = dict(self._map_owners)
        occupied = set(self._occupied_maps) | set(ctx.graph) | set(ctx.reserved_maps)
        cursor = [max(self._next_map, self._polymer_map_max(occupied) + 1)]
        def allocate(external, local_nodes, used):
            owner = self._instance_identity(ctx, external)
            existing = instances.get(owner)
            if existing is not None:
                keys = [_stable({'type': type(local).__name__, 'value': local}) for local in local_nodes]
                if set(keys) != set(existing):
                    raise WindowInsufficient('External instance atom definition differs from prior branch')
                maps = [existing[key]['map'] for key in keys]
                if set(maps) & set(used):
                    raise WindowInsufficient('External instance atoms already exist in another current component')
                return maps
            entry, maps = {}, []
            for local in local_nodes:
                while cursor[0] in occupied or cursor[0] in used:
                    cursor[0] += 1
                if self._oxygen_reservoir and cursor[0] >= OXYGEN_MAP_FLOOR:
                    raise WindowInsufficient('Polymer atom map namespace exhausted')
                mapping = cursor[0]; cursor[0] += 1
                key = _stable({'type': type(local).__name__, 'value': local})
                entry[key] = {'local_id': local, 'map': mapping}
                owners[mapping] = (owner[0], owner[1], key)
                occupied.add(mapping); maps.append(mapping)
            instances[owner] = entry
            return maps
        def commit():
            self._instance_maps, self._map_owners = instances, owners
            self._occupied_maps = occupied
            self._next_map = max(cursor[0], self._polymer_map_max(occupied) + 1)
        return allocate, commit

    def initial(self, value, oxygen_term='X3Sigma_g-', *, electronic=None):
        if not isinstance(value, PolymerContext):
            token = self.network.initial(value, oxygen_term=oxygen_term)
            maps = _real_maps(parse_molecule(self.network.graph(token)))
            if any(mapping in self._map_owners for mapping in maps):
                raise PolymerContextError('Initial feed maps collide with existing polymer instance atoms')
            self._feed_maps.update(maps)
            self._occupied_maps.update(maps)
            self._next_map = max(self._next_map, max(maps, default=0) + 1)
            return token
        value = value._copy()
        disk = getattr(self, '_disk_store', None)
        if disk is not None:
            previous_next_map = self._next_map
            disk.conn.execute('SAVEPOINT context_registration')
        else:
            original_registry = self.export_runtime_state()
        try:
            self._register_context(value)
            mol = graph_to_mol(value, include_boundary_stubs=True)
            ordinary=not electronic or electronic.get('kind')=='ordinary_polymer'
            paired=normalize_ordinary_pairs(mol,pair_radicals=ordinary)
            if paired['adjustments']:
                mol=paired['mol']
                for atom in mol.GetAtoms():
                    m=atom.GetAtomMapNum()
                    if atom.GetAtomicNum():
                        value.graph.nodes[m]['formal_charge']=atom.GetFormalCharge()
                        value.graph.nodes[m]['radical_electrons']=atom.GetNumRadicalElectrons()
                        value.graph.nodes[m]['chirality']=str(atom.GetChiralTag())
                for bond in mol.GetBonds():
                    a,b=bond.GetBeginAtom(),bond.GetEndAtom()
                    if a.GetAtomicNum() and b.GetAtomicNum():
                        value.graph[a.GetAtomMapNum()][b.GetAtomMapNum()]['order']=bond.GetBondTypeAsDouble()
                value.metadata.setdefault('initial_pairing_normalizations',[]).extend(paired['adjustments'])
            validate_context_molecule(mol, list(value.open_ports.values()), policy=self.policy,
                state_scope='ordinary' if ordinary else 'excited')
            _validate_continuation_radical_limit(value, ordinary=ordinary)
            provider = serialize_provider(value.provider)
            if provider is not None and provider['sha256'] != value.provider_sha256:
                raise PolymerContextError('Context and external provider content differ')
        except Exception:
            if disk is not None:
                disk.conn.execute('ROLLBACK TO context_registration')
                disk.conn.execute('RELEASE context_registration')
                disk.cache.clear()
                self._next_map = previous_next_map
            else:
                self.restore_runtime_state(original_registry)
            raise
        if disk is not None:
            disk.conn.execute('RELEASE context_registration')
        state = deepcopy(electronic or {'kind': 'ordinary_polymer', 'spin': 'unresolved',
                                        'manifold': None})
        snapshot = value.snapshot()
        payload = {'snapshot': _resonance_invariant_snapshot(mol, snapshot),
                   'provider': provider, 'electronic': state}
        key = 'C|' + hashlib.sha256(_stable(payload).encode('ascii')).hexdigest()
        self.descriptors[key] = {'state_key': key, 'kind': state['kind'],
            'spin': state.get('spin'), 'manifold': state.get('manifold'),
            'site_maps': list(state.get('site_maps', [])),
            'snapshot': snapshot, 'provider': provider, 'electronic': state,
            'source_excitation_consumed': bool(state.get('source_excitation_consumed')),
            'electronic_assignment_status': state.get('electronic_assignment_status'),
            'meaning': 'Polymer state; continuation ports are metadata, not atoms.'}
        return key

    def ordinary(self, graph, oxygen_term='unknown'):
        return self.network.ordinary(graph, oxygen_term=oxygen_term)

    def descriptor(self, token):
        if token.startswith('C|'):
            if token not in self.descriptors:
                raise ValueError('Missing polymer state descriptor: ' + token)
            return self.descriptors[token]
        return self.network.descriptor(token)

    def context(self, token):
        state = self.descriptor(token)
        provider = deserialize_provider(state.get('provider'))
        return PolymerContext.from_snapshot(state['snapshot'], provider=provider)

    def _context_view(self, token):
        """Internal read-only cached snapshot; public context() remains a copy."""
        cached = self._context_views.get(token)
        if cached is not None:
            self._context_views.move_to_end(token)
            return cached
        cached = self.context(token)
        self._context_views[token] = cached
        if len(self._context_views) > 8:
            self._context_views.popitem(last=False)
        return cached

    def graph(self, token):
        return (graph_to_mol(self._context_view(token), include_boundary_stubs=True)
                if token.startswith('C|') else self.network.graph(token))

    def potential_model(self, token):
        if token.startswith('C|'):
            return {'potential': None, 'terms': {}, 'state_offset_kJ_mol': None,
                    'state_energy_status': 'pending',
                    'state_energy_pending_reason': 'Open polymer continuation has no whole-species potential'}
        return self.network.potential_model(token)

    def fingerprint(self, token):
        if not token.startswith('C|'):
            return self.network.state_fingerprint(token)
        if token in self._fingerprints:
            return self._fingerprints[token]
        state = self.descriptor(token)
        ctx = self.context(token)
        forms = context_resonance_forms(self.graph(token), list(ctx.open_ports.values()), policy=self.policy)
        snap = deepcopy(state['snapshot'])
        nodes = snap.pop('nodes')
        bonds = snap.pop('bonds')
        snap.pop('expansion_ledger', None)
        snap.get('metadata',{}).pop('initial_pairing_normalizations',None)
        # Physical graph valence/charge drawings are represented by the
        # resonance-normalized key; keep origin and pending-stereo metadata.
        ignored = {'element', 'atom_map', 'isotope', 'formal_charge', 'charge',
                   'radical_electrons', 'aromatic'}
        provenance = [{'map': item['map'], 'attrs': {k: v for k, v in item['attrs'].items() if k not in ignored}}
                      for item in nodes]
        extra_bonds = []
        for item in bonds:
            attrs = {k: v for k, v in item['attrs'].items() if k not in ('order', 'aromatic')}
            if attrs.get('stereo', 'STEREONONE') == 'STEREONONE':
                attrs.pop('stereo', None)
                attrs.pop('stereo_begin', None)
                attrs.pop('stereo_atoms', None)
            extra_bonds.append({'a': item['a'], 'b': item['b'], 'attrs': attrs})
        identity = {'mapped_graph_key': forms['mapped_key'], 'context': snap,
                    'provenance': provenance, 'bond_metadata': extra_bonds,
                    'electronic': state['electronic'], 'provider_sha256': ctx.provider_sha256}
        result = 'C:' + hashlib.sha256(_stable(identity).encode('ascii')).hexdigest()
        if getattr(self.descriptors, '_disk_mapping', False):
            state = deepcopy(state)
        state['resonance_truncated'] = forms['truncated']
        if getattr(self.descriptors, '_disk_mapping', False):
            self.descriptors[token] = state
        if forms['truncated']:
            self.deferred.append({'status': 'resonance_truncated',
                                  'reason': 'Different truncated keys do not prove inequivalent structures',
                                  'token': token})
        self._fingerprints[token] = result
        return result

    state_fingerprint = fingerprint

    def inventory(self, state):
        values = Counter()
        for token in state:
            if token.startswith('C|'):
                ctx = self._context_view(token)
                values.update(context_atom_inventory(self.graph(token), list(ctx.open_ports.values()),
                                                     policy=self.policy))
            else:
                values.update(atom_inventory((self.network.graph(token),)))
        maps = [mapping for (_, _, mapping), count in values.items() for _ in range(count)]
        if any(x <= 0 for x in maps) or len(maps) != len(set(maps)):
            raise ValueError('Mixture requires globally unique positive real atom maps')
        return values

    def expansion(self, token, reserved_maps=(), *, required=None, radius=0, activate=None, failures=None):
        if not token.startswith('C|'):
            return None
        from search_observer import cancelled, enumeration_expired
        if cancelled() or enumeration_expired():
            return None
        ctx = self.context(token)
        reserved = set(reserved_maps)
        if reserved & set(ctx.graph):
            raise PolymerContextError('Other mixture atoms collide with polymer maps')
        ctx.reserved_maps.update(reserved)
        if required is None:
            required = {p['anchor_map'] for p in ctx.open_ports.values()}
        required = set(required)
        if not required:
            return None
        activate = None if activate is None else set(activate)
        if activate is not None and not activate <= required:
            raise PolymerContextError('Activated centers must belong to required support')
        allocator, commit_allocator = self._allocator_transaction(ctx)
        ctx._map_allocator = allocator
        result = ctx.materialize(required, radius=radius, activate=activate)
        if result.get('status') == 'cancelled':
            return None
        if result['status'] != 'ready':
            deferred = {'event_kind': 'context_expansion', 'physical_event': False,
                        'status': 'window_insufficient', 'reason': result['reason'],
                        'token': token, 'required_maps': sorted(required), 'radius': radius}
            self.deferred.append(deferred)
            if failures is not None:
                failures.append(deferred)
            return None
        if not result['added_atoms'] and not result['activated_atoms']:
            return None
        expanded = result['context']
        activated = sorted(set(expanded.active) - set(ctx.active))
        if activated != sorted(result['activated_atoms']) or not set(ctx.active) <= set(expanded.active):
            raise AssertionError('Window expansion must preserve and accurately record active atoms')
        activation_ledger = []
        if activated:
            activation_ledger.append({'event': 'reaction_window_activated',
                'required_atom_maps': sorted(required), 'support_radius': radius,
                'activation_required_atom_maps': None if activate is None else sorted(activate),
                'activated_atom_maps': activated,
                'scope': 'Representation change for subsequent rule enumeration; not a chemical event.'})
            expanded.ledger.extend(deepcopy(activation_ledger))
        original_registry = self.export_runtime_state()
        try:
            commit_allocator()
            expanded._map_allocator = None
            product = self.initial(expanded, electronic=self.descriptor(token)['electronic'])
            expanded = self.context(product)
        except Exception:
            self.restore_runtime_state(original_registry)
            raise
        before, after = _inventory(self.graph(token)), _inventory(self.graph(product))
        delta = after - before
        if before - after or set(result['added_atoms']) != {k[2] for k in delta}:
            raise AssertionError('Continuation expansion must retain old atoms and expose real new atoms')
        materialized = bool(result['added_atoms'])
        if not materialized:
            # No existing mapped chemistry or external connectivity may be
            # rewritten by a pure choice of active region.
            before_snapshot, after_snapshot = self.context(token).snapshot(), expanded.snapshot()
            for field in ('nodes', 'bonds', 'open_ports', 'instances', 'provider_id', 'provider_sha256'):
                if _stable(before_snapshot.get(field)) != _stable(after_snapshot.get(field)):
                    raise AssertionError('Pure window activation changed real topology or continuation identity')
        return {'rule_id': ('polymer.materialize_real_continuation' if materialized else
                             'polymer.activate_materialized_region'), 'rule_version': 1,
                'family': ('real polymer continuation expansion' if materialized else
                           'polymer reaction window activation'), 'event_kind': 'context_expansion',
                'physical_event': False, 'photons': 0, 'reactant_tokens': (token,),
                'product_tokens': (product,), 'reactants': (token,), 'products': (product,),
                'physical_edits': [], 'edits': [], 'source_atom_maps': [],
                'required_maps': sorted(required), 'support_radius': radius,
                'activation_required_maps': None if activate is None else sorted(activate),
                'reserved_maps': sorted(reserved),
                'context_before': self.context(token).snapshot(),
                'context_after': expanded.snapshot(),
                'expansion_delta': [{'element': k[0], 'isotope': k[1], 'map': k[2], 'count': n}
                                    for k, n in sorted(delta.items())],
                'expansion_ledger': result['expansion_ledger'],
                'activated_atom_maps': activated, 'activation_ledger': activation_ledger,
                'energy': _state_energy('Representation expansion is not a chemical reaction'),
                'evidence': {'grade': 'input_topology', 'scope':
                    'Expand real structure and/or activate known support to test a local rule; no reaction asserted.'}}

    def match(self, token, spec):
        """Selector adapter. SMARTS is a local fragment; SMILES is a whole molecule."""
        from .mechanism_search import Selector
        kind = spec.get('kind')
        if kind == 'smarts':
            scope = 'polymer_fragment' if str(token).startswith('C|') else 'fragment'
            return Selector(self).matches(token, {'smarts': spec['value'], 'scope': scope})
        if kind == 'smiles':
            return Selector(self).matches(token, {'smiles': spec['value'], 'scope': 'molecule'})
        raise ValueError('Unknown target kind')

    def _molecules(self, reactants):
        mols, ports, contexts = [], [], []
        for token in reactants:
            if token.startswith('C|'):
                ctx = self._context_view(token)
                contexts.append((len(mols), token, ctx))
                mol = self.graph(token)
                current_ports = list(ctx.open_ports.values())
                validate_context_molecule(mol, current_ports, policy=self.policy, state_scope='representation')
            else:
                mol = parse_molecule(self.network.graph(token))
                for atom in mol.GetAtoms():
                    atom.SetNoImplicit(True)
                current_ports = []
            mols.append(mol)
            ports.extend(current_ports)
        aliases = []
        merged = contexts[0][2] if contexts else None
        if len(contexts) > 1:
            merged, aliases = merge_contexts([entry[2] for entry in contexts])
            for (position, _, _), alias in zip(contexts, aliases):
                for atom in mols[position].GetAtoms():
                    if atom.GetAtomicNum():
                        continue
                    old_port = atom.GetProp('_PolymerBoundaryPort')
                    old_external = atom.GetProp('_PolymerExternalInstance')
                    atom.SetProp('_PolymerBoundaryPort', alias['port_ids'][old_port])
                    atom.SetProp('_PolymerExternalInstance', alias['external_ids'][old_external])
            ports = list(merged.open_ports.values())
        self._current_prepared = {'reactants': tuple(reactants), 'context': merged,
                                  'aliases': aliases,
                                  'context_inputs': [{'token': token, 'snapshot': ctx.snapshot()}
                                                     for _, token, ctx in contexts]}
        source = _join(mols)
        maps = [a.GetAtomMapNum() for a in source.GetAtoms() if a.GetAtomicNum()]
        if not all(maps) or len(set(maps)) != len(maps):
            raise ValueError('Reactants require globally unique positive real atom maps')
        validate_context_molecule(source, ports, policy=self.policy, state_scope='representation')
        return mols, source, ports

    def _ionic_specs(self, source, mols, reactants):
        owners = [owner for owner, mol in enumerate(mols) for _ in mol.GetAtoms()]
        oxygen, offset = set(), 0
        for token, mol in zip(reactants, mols):
            if token.startswith('O|'):
                oxygen.update(range(offset, offset + mol.GetNumAtoms()))
            offset += mol.GetNumAtoms()
        generators = (_proton_transfers(source, oxygen), _carbonyl_additions(source, oxygen),
                      _carbonyl_eliminations(source), _substitutions(source, oxygen),
                      _e2_eliminations(source, oxygen),
                      carbon_halogen_heterolyses(source, polar_medium=bool(
                          getattr(self.network, 'polar_or_protic_medium', False))),
                      halide_beta_abstractions(source), hydride_transfers(source),
                      pi_xy_ionic_specs(source, oxygen))
        maps = [a.GetAtomMapNum() for a in source.GetAtoms()]
        for generator in generators:
            for raw in generator:
                if {owners[i] for i in raw['center']} != set(range(len(mols))):
                    continue
                if any(not source.GetAtomWithIdx(i).GetAtomicNum() for i in raw['center']):
                    continue
                physical = []
                for a, b, after in raw['bond_changes']:
                    bond = source.GetBondBetweenAtoms(a, b)
                    before = bond.GetBondTypeAsDouble() if bond else 0
                    physical.append({'atoms': [a, b], 'before': before, 'after': after})
                charges = [{'atom': i, 'map': maps[i],
                            'before': source.GetAtomWithIdx(i).GetFormalCharge(), 'after': after}
                           for i, after in raw['charge_changes']]
                yield annotate_superoxide(source, {'rule_id': raw['rule_id'], 'rule_version': IONIC_RULE_VERSION,
                    'family': raw['family'], 'event_kind': 'chemical_reaction',
                    'proton_transfer_assessment': raw.get('proton_transfer_assessment'),
                    'substitution_readiness':raw.get('substitution_readiness'),
                    'physical_event': True, 'source_atom_maps': maps,
                    'event_center_atom_indices': sorted(set(raw['center'])),
                    'stereo_center_indices': list(raw.get('stereo_centers', ())),
                    'physical_edits': physical, 'edits': physical, 'charge_edits': charges,
                    'radical_edits': [], 'resonance_edits': [], 'electronic_representation_edits': [],
                    'event_operations': ['local_ionic_bond_and_charge_change'], 'photons': 0,
                    'elementary_status': raw.get('elementary_status') or ('local candidate; ' + raw['note']),
                    'evidence': raw.get('evidence') or {'grade': 'pending',
                        'scope': 'Geometry, surface, barrier and nonbonded environment are not established.'}})

    def _support(self, token, source, spec, reserved_maps, *, ctx=None, cache=None):
        ctx = self._context_view(token) if ctx is None else ctx
        indexes = _rule_center_indices(source, spec)
        required = {source.GetAtomWithIdx(i).GetAtomMapNum() for i in indexes}
        required &= set(ctx.graph)
        if not required:
            return None
        local_active_site = {source.GetAtomWithIdx(i).GetAtomMapNum()
                             for i in _rule_active_indices(source, spec)} & set(ctx.graph)
        cache_key = (token, tuple(sorted(required)), tuple(sorted(local_active_site)),
                     tuple(sorted(reserved_maps)), self.support_radius)
        if cache is not None and cache_key in cache:
            cache['hits'] += 1
            return cache[cache_key]
        from search_observer import cancelled as _search_cancelled, enumeration_expired as _budget_expired
        shell = set(required)
        frontier = set(required)
        for _ in range(self.support_radius):
            if _search_cancelled() or _budget_expired():
                return False
            frontier = {v for u in frontier for v in ctx.graph.neighbors(u)} - shell
            shell.update(frontier)
        needs_activation = bool(local_active_site - ctx.active)
        needs_continuation = any(p['anchor_map'] in shell for p in ctx.open_ports.values())
        if not needs_activation and not needs_continuation:
            result = None
        elif _search_cancelled() or _budget_expired():
            result = False
        else:
            failures = []
            try:
                result = self.expansion(token, reserved_maps, required=required, radius=self.support_radius,
                                        activate=local_active_site, failures=failures)
            except ConnectedRadicalLimit:
                # A six-atom double shift can ask for support on both sides of a
                # short radical repeat. That window is not a legal reactant, so
                # the proposal is dropped. Other rules still raise this limit.
                if spec.get('rule_id') != 'concerted.double_hydrogen_shift':
                    raise
                result = None
            if result is None:
                result = failures[0] if failures else False
        if cache is not None and not _search_cancelled() and not _budget_expired():
            cache[cache_key] = result
        return result

    def _result_context(self, token, source, product, reactants):
        prepared = getattr(self, '_current_prepared', {})
        old = (prepared['context'] if prepared.get('reactants') == tuple(reactants)
               else self.context(token))
        graph = _typed_real_graph(product)
        # Preserve provenance and custom node attributes from the real graph;
        # chemical/electronic attributes come from the validated product.
        for mapping in set(graph) & set(old.graph):
            previous = deepcopy(old.graph.nodes[mapping])
            previous.update(graph.nodes[mapping])
            if (old.graph.nodes[mapping].get('chirality', 'CHI_UNSPECIFIED') != 'CHI_UNSPECIFIED'
                    and graph.nodes[mapping].get('chirality', 'CHI_UNSPECIFIED') == 'CHI_UNSPECIFIED'):
                previous.pop('stereo_neighbors', None)
                previous['stereo_needs_review'] = True
            graph.nodes[mapping].update(previous)
        for a, b, attrs in graph.edges(data=True):
            if old.graph.has_edge(a, b):
                previous = deepcopy(old.graph[a][b])
                previous.update(attrs)
                if (old.graph[a][b].get('stereo', 'STEREONONE') != 'STEREONONE'
                        and attrs.get('stereo', 'STEREONONE') == 'STEREONONE'):
                    previous['stereo_needs_review'] = True
                graph[a][b].update(previous)
        extras = _real_maps(source) - set(old.graph)
        reserved = (set(old.reserved_maps) - set(graph)) | (extras - set(graph))
        state = PolymerContext(graph, (set(old.active) | extras) & set(graph),
            open_ports=list(old.open_ports.values()), provider=old.provider,
            atom_budget=max(old.atom_budget + len(extras), len(graph)), reserved_maps=reserved,
            metadata=old.metadata, instances=old.instances, ledger=old.ledger,
            provider_id=old.provider_id, provider_sha256=old.provider_sha256)
        return state

    def _split(self, ctx, mol, *, pending=False):
        """Release complete components and retain all unresolved continuations."""
        groups = _continuation_groups(ctx)
        port_anchors = {p['anchor_map'] for p in ctx.open_ports.values()}
        retained_groups = [(atoms, status) for atoms, status in groups if atoms & port_anchors]
        free = [atoms for atoms, _ in groups if not atoms & port_anchors]
        products = []
        for retained, status in retained_groups:
            retained_ports = [p for p in ctx.open_ports.values() if p['anchor_map'] in retained]
            instances = {external: {local: mapping for local, mapping in values.items() if mapping in retained}
                         for external, values in ctx.instances.items()}
            retired = set(ctx.metadata.get('retired_instances', ()))
            retired.update(external for external, values in instances.items() if not values)
            instances = {external: values for external, values in instances.items() if values}
            metadata = deepcopy(ctx.metadata)
            metadata['external_connectivity_status'] = status
            if retired:
                metadata['retired_instances'] = sorted(retired)
            detached = set(ctx.graph) - retained
            continuation = PolymerContext(ctx.graph.subgraph(retained).copy(), ctx.active & retained,
                open_ports=retained_ports, provider=ctx.provider, atom_budget=ctx.atom_budget,
                reserved_maps=(ctx.reserved_maps | detached) - retained, metadata=metadata,
                instances=instances, ledger=ctx.ledger, provider_id=ctx.provider_id,
                provider_sha256=ctx.provider_sha256)
            estate = ({'kind': 'separated_fragment_pending', 'spin': 'unknown',
                        'manifold': 'product_surface_pending', 'source_excitation_consumed': True,
                        'electronic_assignment_status': 'pending'} if pending else None)
            products.append(self.initial(continuation, electronic=estate))
        fragments = Chem.GetMolFrags(mol, asMols=True, sanitizeFrags=False)
        by_maps = {frozenset(_real_maps(part)): part for part in fragments}
        for group in free:
            part = by_maps.get(frozenset(group))
            if part is None or any(a.GetAtomicNum() == 0 for a in part.GetAtoms()):
                raise AssertionError('A released component still contains a continuation')
            with rdBase.BlockLogs():
                Chem.SanitizeMol(part)
            graph = Chem.MolToSmiles(part)
            if pending:
                products.append(self.network.register_pending_fragment(graph, origin='polymer_fragment_separation'))
            else:
                products.append(self.network.ordinary(graph))
        return tuple(sorted(products))

    def _emit(self, reactants, mols, source, ports, spec, *, state=None):
        if self._record_stop(reactants):
            return None
        token = next(t for t in reactants if t.startswith('C|'))
        source_maps = [a.GetAtomMapNum() for a in source.GetAtoms()]
        if spec.get('source_atom_maps', source_maps) != source_maps:
            raise ValueError('Event source atom order differs from typed reactants')
        centers = {source_maps[i] for i in _rule_active_indices(source, spec)}
        for current in (t for t in reactants if t.startswith('C|')):
            context = self._context_view(current)
            required = centers & set(context.graph)
            if required - context.active:
                raise ValueError('Every inactive polymer reaction center must be activated first')
        before_inv, before_q, before_e = _inventory(source), _charge(source), _electrons(source)
        product = apply_spec(source, spec)
        try:
            ordinary_product = (spec.get('kind') in ('localized_peroxide_excited', 'direct_halogen_photohomolysis') or
                (not spec.get('photons') and (not spec.get('source_excitation_consumed') or
                 spec.get('product_state_policy') == 'ordinary_products_spin_unresolved')))
            validate_context_molecule(product, ports, policy=self.policy, state_scope='ordinary' if ordinary_product else 'excited')
            with rdBase.BlockLogs():
                Chem.SanitizeMol(product)
        except ConnectedRadicalLimit as exc:
            observe_electronic_limit(exc, spec, source)
            return None
        except (ValueError, RuntimeError):
            return None
        if before_inv != _inventory(product) or before_q != _charge(product) or before_e != _electrons(product):
            raise AssertionError('A chemical event changed atom, total charge or electron inventory')
        # The primary ozonide is three directly connected oxygens. That product is
        # the defined outcome of the dipolar cycloaddition, so the generic
        # oxygen-connectivity gate does not defer it.
        if not admits_connected_oxygen(spec.get('rule_id'),
                                       allow_extended_oxygen=self.network.allow_extended_oxygen):
            oxygen_decision = oxygen_component_policy([product])
            if not oxygen_decision['allowed']:
                self.deferred.append({'status': oxygen_decision['status'],
                                      'reason': oxygen_decision['reason'], 'family': spec['family']})
                return None
        decision = atomic_radical_policy_context([source], [product], reactant_ports=[ports],
            product_ports=[ports], policy=self.policy,
            allow_atomic=self.network.allow_atomic_radical_dissociation,
            documented_photo=bool(spec.get('documented_photo_atomic_channel')))
        if not decision['allowed']:
            self.deferred.append({'status': decision['status'], 'reason': decision['reason'],
                                  'family': spec['family'], 'created': decision['created']})
            return None
        prepared = getattr(self, '_current_prepared', {})
        old_context = (prepared['context'] if prepared.get('reactants') == tuple(reactants)
                       else self.context(token))
        after = self._result_context(token, source, product, reactants)
        try:
            _validate_continuation_radical_limit(after, ordinary=ordinary_product)
        except WindowInsufficient as exc:
            self.deferred.append({'status': 'external_connectivity_unresolved',
                                  'reason': str(exc), 'family': spec['family']})
            return None
        except PolymerContextError as exc:
            if isinstance(exc, ConnectedRadicalLimit):
                observe_electronic_limit(exc, spec, source)
            self.deferred.append({'status': 'radical_limit', 'reason': str(exc),
                                  'family': spec['family']})
            return None
        touched = {source_maps[i] for i in _rule_active_indices(source, spec)}
        after.active.update(touched & set(after.graph))
        if spec.get('photons', 0) and spec.get('kind') in ('localized_peroxide_excited', 'direct_halogen_photohomolysis'):
            products = self._split(after, product)
        elif spec.get('photons', 0):
            estate = {'kind': spec['kind'], 'spin': spec.get('excited_spin', 'S1/T1'),
                      'manifold': spec.get('excited_manifold', 'S1/T1'),
                      'site_maps': list(spec['site_maps']), 'parent_token': token,
                      'source_excitation_consumed': False,
                      'electronic_assignment_status': 'excited-state energy and surface pending',
                      'absorption_spec': {k: deepcopy(spec.get(k, []))
                          for k in ('resonance_edits', 'resonance_charge_edits',
                                    'resonance_radical_edits',
                                    'electronic_representation_edits', 'radical_edits')},
                      'absorption_source_atom_maps': source_maps}
            products = (self.initial(after, electronic=estate),)
        elif spec.get('product_state_policy') == 'ordinary_products_spin_unresolved':
            # Alpha cleavage has already consumed the formal excited pair.
            # Correlation uncertainty is metadata, not an extra relaxation.
            products = self._split(after, product)
        elif spec.get('source_excitation_consumed'):
            kind = ('correlated_fragment_ensemble' if len(Chem.GetMolFrags(product)) > 1
                    else 'separated_fragment_pending')
            estate = {'kind': kind, 'spin': 'unknown', 'manifold': 'product_surface_pending',
                      'source_excitation_consumed': True,
                      'electronic_assignment_status': 'pending after photochemical event'}
            products = (self.initial(after, electronic=estate),)
        else:
            products = self._split(after, product)
        value = {**deepcopy(spec), 'event_kind': spec.get('event_kind', 'chemical_reaction'),
            'physical_event': spec.get('physical_event', True), 'reactant_tokens': tuple(reactants),
            'product_tokens': products, 'reactants': tuple(reactants), 'products': products,
            'source_atom_maps': source_maps, 'edits': deepcopy(spec.get('physical_edits', [])),
            'context_before': self._cached_snapshot(old_context), 'context_after': after.snapshot(),
            'atomic_radical_policy': decision, 'energy': _state_energy(),
            'source_excitation_consumed': bool(spec.get('source_excitation_consumed'))}
        if prepared.get('aliases'):
            value['context_merge_aliases'] = deepcopy(prepared['aliases'])
            value['context_before_states'] = deepcopy(prepared['context_inputs'])
        if self._record_stop(reactants):
            return None
        from .context_energy import reaction as context_energy
        value['energy'] = context_energy(source, product, reactant_tokens=reactants,
                                         product_tokens=products, bridge=self,
                                         photons=spec.get('photons', 0),
                                         product_surface_pending=spec.get('product_surface_pending'),
                                         source_ports=ports,
                                         product_ports=list(after.open_ports.values()))
        if self.inventory(reactants) != self.inventory(products):
            raise AssertionError('Split polymer event changed complete mapped material inventory')
        return annotate_activation(value)

    def _radical_context_specs(self, mols, terms):
        specs = []
        for raw in generate_context_specs(mols, oxygen_terms=terms):
            evidence = raw.get('evidence') or {
                'grade': 'structural_template',
                'scope': 'No polymer-specific transition state or rate is asserted.'}
            specs.append({**raw, 'rule_id': raw.get('rule_id') or ('radical.' + raw['family'].replace(' ', '_')),
                'rule_version': 2, 'event_kind': 'chemical_reaction', 'photons': 0,
                'physical_event': True,
                'elementary_status': 'Local radical topology; substrate surface and barrier pending.',
                'evidence': evidence})
        return specs

    def _record_stop(self, reactants):
        """True when the caller has asked to stop or the time budget is spent."""
        from search_observer import cancelled, enumeration_expired
        if enumeration_expired():
            record = {'status': 'enumeration_time_bound',
                      'reason': 'event enumeration reached the search time bound; later families were not generated',
                      'reactants': reactants, 'proposals_persisted': False}
            if record not in self.deferred:
                self.deferred.append(record)
            return True
        if not cancelled():
            return False
        record = {'status': 'cancelled',
                  'reason': 'stop requested during event enumeration',
                  'reactants': reactants, 'proposals_persisted': False}
        if record not in self.deferred:
            self.deferred.append(record)
        return True

    def _event_specs_raw(self, reactants, mols, source):
        contexts = [self.descriptor(t) for t in reactants if t.startswith('C|')]
        context_state = contexts[0]
        kinds = [c['kind'] for c in contexts]
        kind = context_state['kind']
        if len(contexts) > 1 and any(k != 'ordinary_polymer' for k in kinds):
            self.deferred.append({'status': 'event_scope_pending',
                'reason': 'Cross-polymer events require ordinary, electronically assigned inputs',
                'reactants': reactants})
            return []
        if kind in ('correlated_fragment_ensemble', 'separated_fragment_pending',
                    'post_reaction_closed_shell'):
            # The 1,4-biradical left by excited-state hydrogen transfer is a
            # ground-state species. Its radical steps stay available before a
            # separate electronic-relaxation record, and whether or not the
            # thermal switch is on. Relaxation remains a state channel.
            if kind == 'separated_fragment_pending' and is_biradical(source):
                return self._radical_context_specs(mols, [None] * len(mols))
            return []
        if kind.startswith('localized_'):
            if len(reactants) == 1:
                return photo_chemical_specs(mols[0], context_state['electronic'])
            if len(reactants) == 2 and all(t.startswith(('C|', 'G|')) for t in reactants):
                return photo_chemical_specs(source, context_state['electronic'], reactant_mols=mols)
            else:
                self.deferred.append({'status': 'event_scope_pending',
                    'reason': 'This excited-polymer combination requires a separately evidenced typed photo rule',
                    'reactants': reactants})
                return []
        if kind != 'ordinary_polymer':
            return []
        if any(t.startswith('E|') for t in reactants):
            self.deferred.append({'status': 'event_scope_pending',
                'reason': 'An excited small molecule interacting with polymer is not represented by ground-state rules',
                'reactants': reactants})
            return []
        terms = [self.descriptor(t).get('term') if t.startswith('O|') else None for t in reactants]
        oxygen = [term for term in terms if term is not None]
        builders = []
        if any(term in ('unknown', 'b1Sigma_g+') for term in oxygen):
            self.deferred.append({'status': 'oxygen_surface_pending',
                'reason': 'No chemical rule is authorized for the supplied O2 term',
                'terms': oxygen})
        elif 'a1Delta_g' in oxygen:
            if len(reactants) == 2:
                builders.append(lambda: singlet_oxygen_specs(mols, oxygen_term='a1Delta_g'))
        elif self.network.allow_thermal or is_biradical(source):
            # A biradical may use the ordinary radical rules whether or not
            # the thermal switch is on. Closed-shell thermal chemistry stays
            # behind that switch. Products with three or more radical centres
            # are rejected by the connected-species limit.
            builders.append(lambda: self._radical_context_specs(mols, terms))
            builders.append(lambda: concerted_context_specs(mols, policy=self.policy,
                gas_phase_pyrolysis=getattr(self.network, 'gas_phase_pyrolysis', False)))
        if self.network.enable_ionic and not oxygen:
            builders.append(lambda: self._ionic_specs(source, mols, reactants))
        if self.network.allow_thermal and not oxygen:
            builders.append(lambda: ozonolysis_specs(mols))
        if not oxygen:
            if self.network.allow_thermal:
                builders.append(lambda: ros_continuation_specs(mols, policy=self.policy))
                builders.append(lambda: perepoxide_abstraction_specs(mols))
            if self.network.allow_thermal or self.network.enable_ionic:
                builders.append(lambda: [raw for raw in hetero_context_specs(mols, policy=self.policy)
                             if (self.network.allow_thermal or raw.get('rule_id') in IONIC_SILICON_RULES)
                             and (self.network.enable_ionic or not raw.get('charge_edits'))])
        if getattr(self.network,'custom_rules',None) and not oxygen and not any(t.startswith('E|') for t in reactants):
            from .user_rule_specs import generate
            builders.append(lambda generate=generate: generate(
                mols, self.network.custom_rules, allow_thermal=self.network.allow_thermal,
                enable_ionic=self.network.enable_ionic))
        specs = []
        for build in builders:
            if self._record_stop(reactants):
                return specs
            specs.extend(build())
        return specs

    def _event_specs(self, reactants, mols, source):
        """Candidate specs for these reactants. A second call reuses the first."""
        switches = (bool(self.network.allow_thermal), bool(self.network.enable_ionic),
                    bool(getattr(self.network, 'gas_phase_pyrolysis', False)),
                    bool(self.network.allow_atomic_radical_dissociation))
        key = (tuple(reactants), switches)
        cache = self.__dict__.setdefault('_spec_cache', {})
        from .chemical_state import electronic_limit_sink
        from .photochemical_event_rules import rule_skip_sink
        # A live observer has to see this pass. A cached list would hide
        # rejections and window failures recorded only while generating.
        observing = any(sink.get() is not None for sink in (
            electronic_limit_sink, support_cause_sink, support_failure_sink, rule_skip_sink))
        from .site_focus import focus_active
        if key in cache and not observing and not focus_active():
            return cache[key]
        result = self._build_event_specs(reactants, mols, source)
        from search_observer import enumeration_expired
        if not observing and not enumeration_expired() and not focus_active():
            cache[key] = result
        return result

    def _build_event_specs(self, reactants, mols, source):
        result=[];rejected=Counter()
        for spec in self._event_specs_raw(reactants,mols,source):
            try:
                from .thermal_pi_rules import moves_dienone_ring_hydrogen_to_carbonyl
                if moves_dienone_ring_hydrogen_to_carbonyl(
                        source, spec.get('physical_edits') or spec.get('edits') or []):
                    rejected['dienone rearomatization requires an external proton source'] += 1
                    continue
                if not spec.get('source_excitation_consumed') or spec.get('product_state_policy')=='ordinary_products_spin_unresolved':
                    spec=complete_ordinary_spec(source,spec)
                result.append(_with_stereo_records(source,spec))
            except ConnectedRadicalLimit as exc:
                observe_electronic_limit(exc, spec, source)
                rejected[str(exc)]+=1
            except (ValueError,RuntimeError) as exc:rejected[str(exc)]+=1
        if rejected:self.deferred.append({'status':'ordinary_state_policy_rejected','reactants':reactants,'counts':dict(rejected)})
        return result

    def candidates(self, reactants, *, focus_atom_maps=None, family=None):
        from .site_focus import focus_scope
        with focus_scope(focus_atom_maps, family, support_radius=self.support_radius):
            return self._candidates(reactants)

    def _candidates(self, reactants):
        reactants = tuple(sorted(reactants))
        context_tokens = [t for t in reactants if t.startswith('C|')]
        if not context_tokens:
            return self.network.candidates(reactants)
        mols, source, ports = self._molecules(reactants)
        contexts = {t: self._context_view(t) for t in context_tokens}
        active_atoms = sum(len(contexts[t].active) for t in context_tokens)
        other_atoms = sum(mol.GetNumAtoms() for t, mol in zip(reactants, mols)
                          if not t.startswith('C|'))
        if active_atoms + other_atoms > self.network.atom_limit:
            self.deferred.append({'status': 'window_insufficient', 'reason': 'local atom budget',
                                  'reactants': reactants})
            return []
        raw_specs = self._event_specs(reactants, mols, source)
        source_maps = [a.GetAtomMapNum() for a in source.GetAtoms()]
        reserved = {t: _real_maps(source) - set(contexts[t].graph) for t in context_tokens}
        fields = ('physical_edits', 'resonance_edits', 'electronic_representation_edits',
                  'charge_edits', 'resonance_charge_edits', 'radical_edits',
                  'resonance_radical_edits', 'stereo_center_indices', 'stereo_edits',
                  'stereo_bond_edits', 'stereo_direction_edits')
        groups, signatures = defaultdict(lambda: defaultdict(lambda: defaultdict(deque))), set()
        duplicate_specs, inactive_specs, unrelated_specs = 0, 0, 0
        # Only an exact mapped event is deduplicated. H siblings are put in the
        # same scheduling site, but all mapped/isotopic variants are retained.
        source_pending = (any(a.GetAtomicNum() and (a.GetFormalCharge() or
                             a.GetSymbol() not in {'C', 'H', 'O', 'Cl'}) for a in source.GetAtoms())
                          or any(self.descriptor(t)['kind'] != 'ordinary_polymer' for t in context_tokens))
        from .site_focus import admit_spec
        for spec in raw_specs:
            if not admit_spec(spec, source):
                continue
            indexes = _rule_center_indices(source, spec)
            centers = {source_maps[i] for i in indexes}
            modified = {source_maps[i] for i in _rule_active_indices(source, spec)}
            local_sets = [(modified & set(contexts[t].graph), contexts[t].active) for t in context_tokens]
            if not any(required for required, _ in local_sets):
                unrelated_specs += 1
                continue
            local_regions = [set(contexts[t].active) | {
                neighbor for atom in contexts[t].active
                for neighbor in contexts[t].graph.neighbors(atom)} for t in context_tokens]
            if not any(required & region for (required, _), region in zip(local_sets, local_regions)):
                unrelated_specs += 1
                continue
            needs_activation = any(required - current_active
                                   for required, current_active in local_sets)
            inactive_specs += bool(needs_activation)
            signature = _stable({'rule_id': spec.get('rule_id'), 'rule_version': spec.get('rule_version'),
                                 'family': spec.get('family'), 'kind': spec.get('event_kind'),
                                 'photons': spec.get('photons', 0),
                                 'source_excitation_consumed': spec.get('source_excitation_consumed', False),
                                 'documented_photo_atomic_channel': spec.get('documented_photo_atomic_channel', False),
                                 'site_maps': spec.get('site_maps'),
                                 'oxygen_term': spec.get('oxygen_required_term'),
                                 **{field: spec.get(field, []) for field in fields}})
            if signature in signatures:
                duplicate_specs += 1
                continue
            signatures.add(signature)
            heavy, hydrogen_sites = [], []
            for i in indexes:
                atom = source.GetAtomWithIdx(i)
                if atom.GetSymbol() == 'H':
                    neighbors = tuple(sorted(n.GetAtomMapNum() for n in atom.GetNeighbors() if n.GetAtomicNum()))
                    # Free H has no common local attachment; never merge its identity.
                    hydrogen_sites.append((atom.GetIsotope(), neighbors or (source_maps[i],)))
                else:
                    heavy.append(source_maps[i])
            site = (tuple(sorted(heavy)), tuple(sorted(hydrogen_sites)))
            pending = source_pending or bool(spec.get('charge_edits') or spec.get('resonance_charge_edits'))
            category = ('needs_activation' if needs_activation else 'active') + ':' + (
                'pending' if pending else 'estimate_eligible')
            category += ':barrier_pending' if annotate_activation(spec)['activation']['value_kJ_mol'] is None else ':barrier_reference'
            groups[spec['family']][category][site].append((spec, needs_activation))

        # Round-robin both potential class and site inside each reaction family.
        # Within a family, sites nearest an existing radical or excitation are
        # visited first. The local cap still bounds how many are built; this
        # only chooses which valid sites fit in that cap.
        neighbor_maps = {}
        centers = []
        for atom in source.GetAtoms():
            mapping = atom.GetAtomMapNum()
            if not mapping:
                continue
            neighbor_maps[mapping] = [n.GetAtomMapNum() for n in atom.GetNeighbors() if n.GetAtomMapNum()]
            if atom.GetNumRadicalElectrons():
                centers.append(mapping)
        for token in context_tokens:
            electronic = self.descriptor(token).get('electronic') or {}
            centers.extend(m for m in (electronic.get('site_maps') or []) if m)
        distance = {}
        wave = deque()
        for center in centers:
            if center in neighbor_maps and center not in distance:
                distance[center] = 0
                wave.append(center)
        while wave:
            current = wave.popleft()
            for neighbor in neighbor_maps.get(current, ()):
                if neighbor not in distance:
                    distance[neighbor] = distance[current] + 1
                    wave.append(neighbor)

        def site_order(site):
            # How far the event reaches beyond the radical or excited atom.
            # The minimum is always zero when the event includes that atom,
            # so the local cap uses the farthest participating heavy atom.
            heavy = site[0]
            if not distance or not heavy:
                return (0, site)
            known = [distance[atom] for atom in heavy if atom in distance]
            reach = max(known) if known else 10**6
            return (reach + 1000 * (len(heavy) - len(known)), site)

        family_queues = {}
        for family, classes in sorted(groups.items()):
            class_queues = deque()
            for category, sites in sorted(classes.items()):
                ordered = sorted(sites, key=site_order)
                class_queues.append((category, deque(sites[key] for key in ordered)))
            family_queues[family] = class_queues
        eligible_by_family = Counter({family: sum(len(queue) for sites in classes.values()
                                                 for queue in sites.values())
                                      for family, classes in groups.items()})
        results, seen = [], {}
        support_observer = support_cause_sink.get() if not any(t.startswith('O|') for t in reactants) else None
        failure_observer = support_failure_sink.get()
        attempted, attempted_by_family = 0, Counter()
        activation_attempts, activation_events = 0, 0
        # Every eligible proposal is built. Invalid ones are skipped; exact
        # duplicate signatures are one event. Nothing legal is dropped for width.
        support_cache = {'hits': 0}
        self._snapshot_cache = {}
        while family_queues:
            if self._record_stop(reactants):
                break
            family = next(iter(family_queues))
            classes = family_queues.pop(family)
            category, sites = classes.popleft()
            site_queue = sites.popleft()
            spec, needs_activation = site_queue.popleft()
            if site_queue:
                sites.append(site_queue)
            if sites:
                classes.append((category, sites))
            if classes:
                family_queues[family] = classes
            attempted += 1
            attempted_by_family[family] += 1
            activation_attempts += bool(needs_activation)
            supports = []
            for current in context_tokens:
                if self._record_stop(reactants):
                    supports = None
                    break
                supports.append(self._support(current, source, spec, reserved[current],
                                              ctx=contexts[current], cache=support_cache))
            if supports is None:
                break
            blocked = [s for s in supports if s is False or
                       (isinstance(s, dict) and s.get('status') == 'window_insufficient')]
            if blocked:
                if failure_observer:
                    for failure in blocked:
                        if failure is not False:
                            failure_observer(failure, spec)
                continue
            if self._record_stop(reactants):
                break
            expansions = [s for s in supports if s is not None]
            # A port in the support shell normally offers a wider window
            # instead of the local edit. A biradical is already the reacting
            # species, so its radical step stays enumerable on the atoms in
            # this window. An inactive centre is expanded first.
            keep_local = (not needs_activation and (
                spec.get('rule_id') == 'photo.local_H_atom_abstraction' or is_biradical(source)))
            if expansions and not keep_local:
                generated = expansions
            else:
                edge = None if needs_activation else self._emit(reactants, mols, source, ports, spec)
                generated = [] if edge is None else [edge]
                if expansions:
                    generated = expansions + generated
            for edge in generated:
                key = (edge['family'], tuple(edge['reactant_tokens']), tuple(edge['product_tokens']),
                       _stable(edge.get('physical_edits', [])))
                representative = seen.get(key)
                if support_observer and len(expansions) == 1:
                    support_observer(representative if representative is not None else edge, spec)
                if representative is not None:
                    continue
                seen[key] = edge
                results.append(edge)
                activation_events += bool(needs_activation and edge['event_kind'] == 'context_expansion')
        omitted = eligible_by_family - attempted_by_family
        if omitted:
            self.deferred.append({'status': 'local_proposal_limit',
                'reason': 'Proposal/validated-edge budget exhausted before all local rules were attempted',
                'reactants': reactants, 'not_attempted_by_family': dict(omitted),
                'proposals_persisted': False,
                'recovery': 'Rerun this source state with a larger local limit; omitted proposals were not checkpointed.'})
        self.generation_trace.append({'reactants': reactants, 'generated': len(results),
            'kept': len(results), 'families': dict(Counter(e['family'] for e in results)),
            'kept_families': dict(Counter(e['family'] for e in results)),
            'proposals_raw': len(raw_specs), 'proposals_eligible_by_family': dict(eligible_by_family),
            'proposals_attempted_by_family': dict(attempted_by_family),
            'proposals_not_attempted_by_family': dict(omitted),
            'duplicate_mapped_proposals': duplicate_specs, 'inactive_proposals': inactive_specs,
            'unrelated_polymer_proposals': unrelated_specs,
            'activation_proposals_attempted': activation_attempts,
            'activation_representation_events_kept': activation_events,
            'inactive_proposal_policy': 'Generate a nonchemical window activation first; re-enumerate before reaction.',
            'proposal_attempt_limit': None, 'support_cache_hits': support_cache['hits'],
            'hydrogen_variants': 'same site scheduled together; distinct mapped/isotopic atoms retained',
            'limit': None, 'backend': 'typed_polymer_context'})
        self._snapshot_cache = None
        return results

    def _cached_snapshot(self, context):
        """Reuse one reactant snapshot across every candidate built from it."""
        cache = getattr(self, '_snapshot_cache', None)
        if cache is None:
            return context.snapshot()
        key = id(context)
        if key not in cache:
            cache[key] = context.snapshot()
        return cache[key]

    def candidate_combinations(self, state):
        """Unary and binary combinations, including polymer context tokens."""
        unique = sorted(set(state))
        for arity in getattr(self.network, 'reaction_orders', (1, 2)):
            for tokens in combinations_with_replacement(unique, arity):
                if Counter(tokens) - Counter(state):
                    continue
                yield tokens

    def excitation(self, token, *, focus_atom_maps=None, family=None):
        from .site_focus import current, event_retained, focus_scope, generator_relevant
        with focus_scope(focus_atom_maps, family, support_radius=self.support_radius):
            if not generator_relevant('excitation'):
                return []
            events = self._excitation(token)
            state = current()
            if state is not None and (state.maps or state.family):
                events = [edge for edge in events if event_retained(edge, state.maps, state.family)]
            return events

    def _excitation(self, token):
        if not token.startswith('C|'):
            return self.network.excitation(token)
        if self.descriptor(token)['kind'] != 'ordinary_polymer':
            return []
        mols, source, ports = self._molecules((token,))
        ctx = self._context_view(token)
        raw = photo_absorption_specs(source)
        families = defaultdict(lambda: defaultdict(deque))
        ineligible = 0
        for spec in raw:
            if not _connected_polymer_can_absorb(ctx, spec['site_maps']):
                ineligible += 1
                continue
            center = {source.GetAtomWithIdx(i).GetAtomMapNum() for i in _rule_active_indices(source, spec)}
            category = 'active' if center <= ctx.active else 'needs_activation'
            families[spec['family']][category].append(spec)
        groups = {family: deque((category, values) for category, values in sorted(classes.items()))
                  for family, classes in sorted(families.items())}
        eligible = Counter({family: sum(len(queue) for queue in classes.values())
                            for family, classes in families.items()})
        results, seen = [], set()
        attempted, by_family, activation_attempts, activation_events = 0, Counter(), 0, 0
        support_cache = {'hits': 0}
        while groups:
            if self._record_stop((token,)):
                break
            family = next(iter(groups))
            classes = groups.pop(family)
            category, queue = classes.popleft()
            spec = queue.popleft()
            if queue:
                classes.append((category, queue))
            if classes:
                groups[family] = classes
            attempted += 1
            by_family[family] += 1
            activation_attempts += category == 'needs_activation'
            if self._record_stop((token,)):
                break
            support = self._support(token, source, spec, (), ctx=ctx, cache=support_cache)
            if support is False:
                continue
            if self._record_stop((token,)):
                break
            edge = support if support is not None else self._emit((token,), mols, source, ports, spec)
            if edge is None:
                continue
            key = (edge['family'], tuple(edge['product_tokens']))
            if key not in seen:
                seen.add(key)
                results.append(edge)
                activation_events += bool(category == 'needs_activation' and edge['event_kind'] == 'context_expansion')
        omitted = eligible - by_family
        if omitted:
            self.deferred.append({'status': 'local_photo_proposal_limit',
                'reason': 'Photo-site/representation budget exhausted before every eligible site was attempted',
                'reactants': (token,), 'not_attempted_by_family': dict(omitted),
                'proposals_persisted': False,
                'recovery': 'Rerun this source state with a larger local limit; omitted proposals were not checkpointed.'})
        self.generation_trace.append({'reactants': (token,), 'generation_mode': 'photo_excitation',
            'generated': len(results), 'kept': len(results), 'proposals_raw': len(raw),
            'proposals_eligible_by_family': dict(eligible), 'proposals_attempted_by_family': dict(by_family),
            'proposals_not_attempted_by_family': dict(omitted), 'ineligible_photo_sites': ineligible,
            'activation_proposals_attempted': activation_attempts,
            'activation_representation_events_kept': activation_events,
            'proposal_attempt_limit': None, 'support_cache_hits': support_cache['hits'],
            'limit': None, 'backend': 'typed_polymer_context'})
        return results

    def _electronic_edge(self, reactants, products, family, kind, **details):
        edge = {'rule_id': 'polymer_state.' + family.replace(' ', '_'), 'rule_version': 1,
                'family': family, 'event_kind': kind, 'physical_event': True,
                'reactant_tokens': tuple(reactants), 'product_tokens': tuple(sorted(products)),
                'reactants': tuple(reactants), 'products': tuple(sorted(products)),
                'source_atom_maps': [], 'physical_edits': [], 'edits': [],
                'resonance_edits': [], 'electronic_representation_edits': [],
                'charge_edits': [], 'radical_edits': [], 'photons': 0,
                'event_operations': [kind], 'energy': _state_energy('Electronic state energy is pending'),
                'evidence': {'grade': 'pending', 'scope': 'State or fragment assignment, not a calculated minimum or rate.'},
                **details}
        if self.inventory(reactants) != self.inventory(products):
            raise AssertionError('Electronic transition changed materialized atom inventory')
        if any(t.startswith('C|') for t in tuple(reactants) + tuple(products)):
            from .context_energy import reaction as context_energy
            _, source, source_ports = self._molecules(tuple(reactants))
            _, product, product_ports = self._molecules(tuple(products))
            edge['energy'] = context_energy(source, product, reactant_tokens=reactants,
                                             product_tokens=products, bridge=self, photons=0,
                                             source_ports=source_ports, product_ports=product_ports)
        return edge

    def _ground_state_spec(self, token):
        """Describe the inverse drawing without registering a reaction product."""
        source = self.graph(token)
        state = self.descriptor(token)['electronic']
        original_maps = state.get('absorption_source_atom_maps', [])
        reverse = state.get('absorption_spec', {})
        indices = {a.GetAtomMapNum(): a.GetIdx() for a in source.GetAtoms() if a.GetAtomicNum()}
        def remap_bonds(edits):
            return [{'atoms': [indices[original_maps[i]] for i in edit['atoms']],
                     'before': edit['after'], 'after': edit['before']}
                    for edit in reversed(edits)]
        def remap_radicals(edits):
            return [{'atom': indices[e['map']], 'map': e['map'],
                     'before': e['after'], 'after': e['before']} for e in edits]
        electronic = remap_bonds(reverse.get('electronic_representation_edits', ()))
        resonance = remap_bonds(reverse.get('resonance_edits', ()))
        # The context serializer may already have restored aromatic bond
        # notation since absorption. Do not redraw an aromatic bond that is
        # already in the recorded parent representation.
        resonance = [edit for edit in resonance if not (
            edit['after'] == 1.5 and
            source.GetBondBetweenAtoms(*edit['atoms']).GetBondTypeAsDouble() == 1.5)]
        radicals = remap_radicals(reverse.get('radical_edits', ()))
        resonance_charges = remap_radicals(reverse.get('resonance_charge_edits', ()))
        resonance_radicals = remap_radicals(reverse.get('resonance_radical_edits', ()))
        return {'event_kind': 'electronic_transition', 'site_maps': list(state.get('site_maps', ())),
            'source_atom_maps': [a.GetAtomMapNum() for a in source.GetAtoms()],
            'electronic_representation_edits': electronic, 'resonance_edits': resonance,
            'radical_edits': radicals, 'resonance_charge_edits': resonance_charges,
            'resonance_radical_edits': resonance_radicals,
            'operations_order': ['electronic_representation_edits', 'resonance_edits']}

    def _ground_state(self, token):
        """Reverse only the recorded absorption drawing on the current window."""
        ctx = self.context(token)
        source = self.graph(token)
        notation = self._ground_state_spec(token)
        electronic = notation['electronic_representation_edits']
        resonance = notation['resonance_edits']
        radicals = notation['radical_edits']
        resonance_charges = notation['resonance_charge_edits']
        resonance_radicals = notation['resonance_radical_edits']
        restored = apply_spec(source, {'physical_edits': electronic, 'radical_edits': radicals})
        restored = apply_spec(restored, {'resonance_edits': resonance,
                                          'resonance_charge_edits': resonance_charges,
                                          'resonance_radical_edits': resonance_radicals})
        validate_context_molecule(restored, list(ctx.open_ports.values()), policy=self.policy)
        after = self._result_context(token, source, restored, (token,))
        notation.pop('event_kind')
        return self.initial(after), {**notation, 'context_before': ctx.snapshot(),
                                     'context_after': after.snapshot()}

    def state_channels(self, reactants, *, focus_atom_maps=None, family=None):
        from .site_focus import current, event_retained, focus_scope, generator_relevant
        with focus_scope(focus_atom_maps, family, support_radius=self.support_radius):
            if not generator_relevant('state'):
                return []
            events = self._state_channels(reactants)
            state = current()
            if state is not None and (state.maps or state.family):
                events = [edge for edge in events if event_retained(edge, state.maps, state.family)]
            return events

    def _state_channels(self, reactants):
        reactants = tuple(sorted(reactants))
        contexts = [t for t in reactants if t.startswith('C|')]
        if not contexts:
            return self.network.state_channels(reactants)
        if len(contexts) != 1:
            return []
        token = contexts[0]
        desc, ctx = self.descriptor(token), self.context(token)
        kind, state = desc['kind'], desc['electronic']
        oxygen = next((t for t in reactants if t.startswith('O|')), None)
        transfer_possible = (len(reactants) == 2 and oxygen and kind.startswith('localized_')
                             and desc.get('manifold') == 'S1/T1' and desc.get('spin') == 'S1/T1'
                             and self.descriptor(oxygen).get('term') == 'X3Sigma_g-')
        if kind.startswith('localized_') and (len(reactants) == 1 or transfer_possible):
            # A resumed/imported localized state can have its site in F even
            # if normal absorption always makes it active. State conversion,
            # deactivation and energy transfer obey the same public policy.
            source = self.graph(token)
            notation = self._ground_state_spec(token)
            centers = {source.GetAtomWithIdx(i).GetAtomMapNum()
                       for i in _rule_active_indices(source, notation)}
            if centers - ctx.active:
                reserved = {key[2] for key in self.inventory(reactants)} - set(ctx.graph)
                support = self._support(token, source, notation, reserved, ctx=ctx)
                return [support] if support else []
        from .photo_state_channels import channel_kind, channel_name, plan
        channels = plan(profile='polymer', kind=kind, manifold=desc.get('manifold'), spin=desc.get('spin'),
                        n_reactants=len(reactants), oxygen_term=self.descriptor(oxygen).get('term') if oxygen else None,
                        has_parent=True)
        if 'energy_transfer' in channels:
            ground, notation = self._ground_state(token)
            singlet = self.network.ordinary(self.network.graph(oxygen), oxygen_term='a1Delta_g')
            # The deactivation edits are indexed into the polymer graph.
            # Sorted reactants put C| before O|, so those indices remain
            # valid in the joined source; record the O2 atoms as well for
            # independent whole-mixture mapped replay.
            _, joined, _ = self._molecules(reactants)
            joined_maps = [atom.GetAtomMapNum() for atom in joined.GetAtoms()]
            polymer_maps = notation['source_atom_maps']
            if joined_maps[:len(polymer_maps)] != polymer_maps:
                raise ValueError('Energy-transfer source ordering differs from its polymer edits')
            notation['source_atom_maps'] = joined_maps
            return [self._electronic_edge(reactants, (ground, singlet),
                channel_name('energy_transfer'), channel_kind('energy_transfer'), **notation,
                oxygen_state_evidence={'term': 'a1Delta_g', 'conditional': True,
                                       'reason': 'Donor triplet energy and transfer surface pending'})]
        if len(reactants) != 1:
            return []
        if 'fragment_release' in channels:
            mol = self.graph(token)
            products = self._split(ctx, mol, pending=True)
            return [self._electronic_edge((token,), products, channel_name('fragment_release'),
                channel_kind('fragment_release'), context_before=ctx.snapshot(),
                stable_cage_minimum_asserted=False, spin_correlation='pending')]
        if 'relax' in channels:
            source = self.graph(token)
            try:
                paired = normalize_ordinary_pairs(source)
            except ChemicalStateError as exc:
                self.deferred.append({'status': 'ordinary_state_policy_rejected',
                    'family': channel_name('relax'), 'reason': str(exc),
                    'reactants': (token,)})
                return []
            notation = {}
            if paired['adjustments']:
                final = paired['mol']
                electronic = []
                for bond in source.GetBonds():
                    a, b = bond.GetBeginAtomIdx(), bond.GetEndAtomIdx()
                    after = final.GetBondBetweenAtoms(a, b).GetBondTypeAsDouble()
                    if bond.GetBondTypeAsDouble() != after:
                        electronic.append({'atoms': [a, b], 'before': bond.GetBondTypeAsDouble(),
                                           'after': after})
                maps = [atom.GetAtomMapNum() for atom in source.GetAtoms()]
                def atomic_changes(method):
                    return [{'atom': i, 'map': maps[i], 'before': getattr(atom, method)(),
                             'after': getattr(final.GetAtomWithIdx(i), method)()}
                            for i, atom in enumerate(source.GetAtoms())
                            if getattr(atom, method)() != getattr(final.GetAtomWithIdx(i), method)()]
                notation = {'source_atom_maps': maps, 'electronic_representation_edits': electronic,
                            'radical_edits': atomic_changes('GetNumRadicalElectrons'),
                            'resonance_charge_edits': atomic_changes('GetFormalCharge'),
                            'ordinary_pairing_adjustments': paired['adjustments'],
                            'ordinary_state_policy': paired['policy'],
                            **stereo_edits_for(source, electronic)}
                centers = {maps[i] for i in _rule_active_indices(source, notation)}
                if centers - ctx.active:
                    support = self._support(token, source, notation, (), ctx=ctx)
                    return [support] if support else []
            try:
                product = self.initial(ctx)
            except ChemicalStateError as exc:
                self.deferred.append({'status': 'ordinary_state_policy_rejected',
                    'family': channel_name('relax'), 'reason': str(exc),
                    'reactants': (token,)})
                return []
            return [self._electronic_edge((token,), (product,), channel_name('relax'),
                channel_kind('relax'), context_before=ctx.snapshot(),
                context_after=self.context(product).snapshot(), **notation)]
        if 'deactivation' not in channels:
            return []
        out = []
        if 'deactivation' in channels:
            ground, notation = self._ground_state(token)
            out.append(self._electronic_edge((token,), (ground,), channel_name('deactivation'),
                                             channel_kind('deactivation'), **notation))
        return out

    def validate_event(self, edge):
        """Independently replay a saved mapped context event and its products."""
        reactants = tuple(edge.get('reactant_tokens', ()))
        products = tuple(edge.get('product_tokens', ()))
        if not any(t.startswith('C|') for t in reactants + products):
            return self.network.validate_event(edge)
        if not reactants or not products:
            raise ValueError('A context event requires reactant and product tokens')
        for token in set(reactants + products):
            if token.startswith('C|'):
                descriptor = self.descriptor(token)
                context = self.context(token)
                molecule = graph_to_mol(context, include_boundary_stubs=True)
                payload = {'snapshot': _resonance_invariant_snapshot(molecule, descriptor['snapshot']),
                           'provider': descriptor['provider'], 'electronic': descriptor['electronic']}
                expected = 'C|' + hashlib.sha256(_stable(payload).encode('ascii')).hexdigest()
                if expected != token:
                    raise ValueError('Polymer state token does not match its serialized context')
        if edge.get('event_kind') == 'context_expansion':
            if len(reactants) != 1 or len(products) != 1 or not reactants[0].startswith('C|'):
                raise ValueError('Expansion must map one polymer context to one expanded context')
            if edge.get('physical_event') is not False or edge.get('photons', 0):
                raise ValueError('Real continuation materialization is not a photon or chemical event')
            if any(edge.get(k) for k in ('physical_edits', 'charge_edits', 'radical_edits',
                                         'resonance_edits', 'resonance_charge_edits',
                                         'resonance_radical_edits', 'electronic_representation_edits',
                                         'stereo_edits', 'stereo_bond_edits', 'stereo_direction_edits')):
                raise ValueError('Context expansion cannot include chemical atom/bond edits')
            if _stable(self.context(reactants[0]).snapshot()) != _stable(edge.get('context_before')):
                raise ValueError('Expansion source snapshot differs from its reactant')
            claimed = {e['map'] for e in edge.get('expansion_delta', [])}
            if any(mapping not in self._map_owners for mapping in claimed):
                raise ValueError('Expansion origin is absent from the global atom-map registry')
            before_context = self.context(reactants[0])
            after_context = self.context(products[0])
            gained = sorted(after_context.active - before_context.active)
            if not set(before_context.active) <= set(after_context.active):
                raise ValueError('A context expansion cannot silently deactivate existing atoms')
            if gained != edge.get('activated_atom_maps'):
                raise ValueError('Context activation ledger differs from the actual active-region change')
            if not claimed and not gained:
                raise ValueError('An empty expansion must actually activate new existing atoms')
            if not claimed:
                before_snapshot, after_snapshot = before_context.snapshot(), after_context.snapshot()
                for field in ('nodes', 'bonds', 'open_ports', 'instances', 'provider_id', 'provider_sha256'):
                    if _stable(before_snapshot.get(field)) != _stable(after_snapshot.get(field)):
                        raise ValueError('Pure activation changed real topology or continuation identity')
                if self.inventory(reactants) != self.inventory(products):
                    raise ValueError('Pure activation changed the real material inventory')
            replay = self.expansion(reactants[0], edge.get('reserved_maps', ()),
                required=edge.get('required_maps'), radius=edge.get('support_radius', 0),
                activate=edge.get('activation_required_maps'))
            if (replay is None or tuple(replay['product_tokens']) != products or
                    replay['rule_id'] != edge.get('rule_id') or replay['family'] != edge.get('family') or
                    replay['expansion_delta'] != edge.get('expansion_delta') or
                    replay['expansion_ledger'] != edge.get('expansion_ledger') or
                    replay['activated_atom_maps'] != edge.get('activated_atom_maps') or
                    replay['activation_ledger'] != edge.get('activation_ledger') or
                    replay['context_after'] != edge.get('context_after')):
                raise ValueError('Real continuation expansion failed provider/ledger replay')
            if _registered_event_signature(replay) != _registered_event_signature(edge):
                raise ValueError('Context expansion metadata differs from the registered provider replay')
            return {'valid': True, 'kind': 'context_expansion', 'provider_replay': True,
                    'old_atoms_retained': True, 'mapped_provenance': True}

        mols, source, source_ports = self._molecules(reactants)
        prepared = self._current_prepared
        source_context = prepared['context']
        if source_context is not None:
            if edge.get('context_before') is None:
                raise ValueError('A polymer event must record its source context')
            if _stable(source_context.snapshot()) != _stable(edge['context_before']):
                raise ValueError('Recorded source context differs from the current reactants')
        if edge.get('context_merge_aliases') is not None and edge['context_merge_aliases'] != prepared['aliases']:
            raise ValueError('Polymer merge port aliases differ from their source contexts')
        maps = [a.GetAtomMapNum() for a in source.GetAtoms()]
        fields = ('resonance_edits', 'electronic_representation_edits', 'physical_edits',
                  'resonance_charge_edits', 'charge_edits', 'resonance_radical_edits', 'radical_edits',
                  'stereo_edits', 'stereo_bond_edits', 'stereo_direction_edits')
        if any(edge.get(name) for name in fields) and list(edge.get('source_atom_maps', ())) != maps:
            raise ValueError('Mapped event source order differs from its real reactants')
        if edge.get('event_kind') in ('photon_absorption', 'chemical_reaction', 'bond_reaction',
                                      'electronic_transition', 'energy_transfer'):
            centers = {maps[i] for i in _rule_active_indices(source, edge)}
            for token in (t for t in reactants if t.startswith('C|')):
                context = self._context_view(token)
                required = centers & set(context.graph)
                state = self.descriptor(token).get('electronic', {})
                if (edge.get('event_kind') in ('electronic_transition', 'energy_transfer')
                        and self.descriptor(token)['kind'].startswith('localized_')):
                    required |= set(state.get('site_maps', ())) & set(context.graph)
                if required - context.active:
                    raise ValueError('Every inactive polymer reaction center must be activated first')
        needed_stereo = stereo_edits_for(source,
            [edit for name in ('initial_representation_edits', 'resonance_edits',
                               'electronic_representation_edits', 'physical_edits')
             for edit in edge.get(name, ())])
        recorded_atoms = {e.get('atom', e.get('source_index')) for e in edge.get('stereo_edits', ())}
        recorded_atoms.update(edge.get('stereo_center_indices', ()))
        if any(e['atom'] not in recorded_atoms for e in needed_stereo['stereo_edits']):
            raise ValueError('An edited tetrahedral center has no recorded stereo invalidation')
        for field in ('stereo_bond_edits', 'stereo_direction_edits'):
            recorded = {tuple(sorted(e['atoms'])) for e in edge.get(field, ())}
            if any(tuple(sorted(e['atoms'])) not in recorded for e in needed_stereo[field]):
                raise ValueError((field, 'edited E/Z geometry has no recorded stereo invalidation'))
        if edge.get('operations_order') == ['electronic_representation_edits', 'resonance_edits']:
            replayed = apply_spec(source, {'physical_edits': edge.get('electronic_representation_edits', []),
                                           'radical_edits': edge.get('radical_edits', [])})
            replayed = apply_spec(replayed, {'resonance_edits': edge.get('resonance_edits', []),
                'resonance_charge_edits': edge.get('resonance_charge_edits', []),
                'resonance_radical_edits': edge.get('resonance_radical_edits', [])})
        else:
            replayed = apply_spec(source, edge)
        validate_context_molecule(replayed, source_ports, policy=self.policy, state_scope='representation')
        with rdBase.BlockLogs():
            Chem.SanitizeMol(replayed)
        if (_inventory(source) != _inventory(replayed) or _charge(source) != _charge(replayed)
                or _electrons(source) != _electrons(replayed)):
            raise ValueError('Event replay changed material, charge or electron inventory')

        after_snapshot = edge.get('context_after')
        if after_snapshot is not None:
            if source_context is None:
                raise ValueError('A polymer product snapshot has no source context')
            expected = PolymerContext.from_snapshot(after_snapshot, provider=source_context.provider)
            expected_mol = graph_to_mol(expected, include_boundary_stubs=True)
            validate_context_molecule(expected_mol, list(expected.open_ports.values()), policy=self.policy, state_scope='representation')
            if sorted(_logical_port_aliases(source_context).values()) != sorted(_logical_port_aliases(expected).values()):
                raise ValueError('Chemical event changed a polymer continuation identity')
            expected_maps = _real_maps(expected_mol)
            replayed_context = replayed
            if expected_maps != _real_maps(replayed):
                # A context snapshot may cover only the polymer component of a
                # multicomponent state event (for example energy transfer to
                # O2). Compare its real connected components here; the complete
                # mixture and every mapped atom are checked again below.
                fragments = Chem.GetMolFrags(replayed, asMols=True, sanitizeFrags=False)
                selected = [part for part in fragments if _real_maps(part) & expected_maps]
                if (not selected or set().union(*(_real_maps(part) for part in selected)) != expected_maps):
                    raise ValueError('Recorded context does not match complete replayed components')
                replayed_context = _join(selected)
            if (_mapped_view_key(replayed_context, _logical_port_aliases(source_context)) !=
                    _mapped_view_key(expected_mol, _logical_port_aliases(expected))):
                raise ValueError('Mapped event replay differs from the recorded context product')
        _, target, target_ports = self._molecules(products)
        target_context = self._current_prepared['context']
        source_alias = _logical_port_aliases(source_context) if source_context else {}
        target_alias = _logical_port_aliases(target_context) if target_context else {}
        if sorted(source_alias.values()) != sorted(target_alias.values()):
            raise ValueError('Product tokens changed a polymer continuation identity')
        if _mapped_view_key(replayed, source_alias) != _mapped_view_key(target, target_alias):
            raise ValueError('Mapped product tokens differ from the independently replayed full product')
        if self.inventory(reactants) != self.inventory(products):
            raise ValueError('A saved event changed the whole materialized mixture')

        decision = atomic_radical_policy_context([source], [replayed],
            reactant_ports=[source_ports], product_ports=[source_ports], policy=self.policy,
            allow_atomic=self.network.allow_atomic_radical_dissociation,
            documented_photo=bool(edge.get('documented_photo_atomic_channel')))
        if not decision['allowed']:
            raise ValueError('Saved event violates the shared atomic-radical policy')
        kind = edge.get('event_kind')
        if kind in ('photon_absorption', 'chemical_reaction', 'bond_reaction'):
            # Re-enumerate the declared local template separately from merely
            # replaying its graph edits; no goal/intermediate is supplied.
            candidates = (photo_absorption_specs(source) if kind == 'photon_absorption'
                          else self._event_specs(reactants, mols, source))
            def signature(spec):
                values = []
                for field in fields:
                    entries = []
                    for e in spec.get(field, ()):
                        if 'atoms' in e:
                            ids = tuple(sorted(maps[i] for i in e['atoms']))
                        else:
                            idx = e.get('atom', e.get('source_index'))
                            mapping = e.get('map')
                            ids = (mapping if mapping is not None else maps[idx],)
                        entries.append((ids, e['before'], e['after']))
                    values.append((field, tuple(sorted(entries))))
                # Peroxide absorption can leave the formal graph unchanged;
                # different mapped chromophores are still different events.
                return canonical_rule_id(spec.get('rule_id')), tuple(sorted(spec.get('site_maps', ()))), tuple(values)
            target_signature = signature(edge)
            matching = [candidate for candidate in candidates
                        if signature(candidate) == target_signature
                        and canonical_family(candidate.get('family')) == canonical_family(edge.get('family'))]
            if not matching:
                raise ValueError('Saved mapped edits are not generated by the declared local rule')
            # Recreate the product state as well as its graph: a forged token
            # cannot turn an absorption into an already-relaxed molecule or
            # change the spin/excitation assignment without a state event.
            self._current_prepared = prepared
            expected = [self._emit(reactants, mols, source, source_ports, candidate)
                        for candidate in matching]
            if not any(item is not None and
                       _registered_event_signature(item) == _registered_event_signature(edge)
                       for item in expected):
                raise ValueError('Context event metadata differs from the registered local rule')
            if kind == 'photon_absorption':
                if edge.get('photons') != 1 or len(reactants) != 1:
                    raise ValueError('Absorption must consume one photon at an eligible ordinary molecule')
                if (self.descriptor(reactants[0]).get('kind') != 'ordinary_polymer' or
                        not _connected_polymer_can_absorb(self._context_view(reactants[0]), edge.get('site_maps', []))):
                    raise ValueError('The connected polymer species is not neutral and closed-shell')
            elif edge.get('photons', 0):
                raise ValueError('A separate chemical event cannot acquire an implicit photon')
        elif kind in ('electronic_transition', 'fragment_separation', 'energy_transfer'):
            if edge.get('photons', 0) or edge.get('physical_edits'):
                raise ValueError('State/fragment assignment cannot contain an unrecorded chemical event')
            context_tokens = [t for t in reactants if t.startswith('C|')]
            state_kind = self.descriptor(context_tokens[0])['kind'] if context_tokens else None
            family = edge.get('family')
            if family == 'fragment correlation release' and state_kind != 'correlated_fragment_ensemble':
                raise ValueError('Only a correlated ensemble can undergo fragment release')
            if family == 'product electronic relaxation' and state_kind not in ('separated_fragment_pending', 'post_reaction_closed_shell'):
                raise ValueError('Only a pending fragment can be electronically assigned')
            if family.startswith('conditional ') and state_kind and not state_kind.startswith('localized_'):
                raise ValueError('Conditional photo-state transition requires an excited polymer')
            legal = self.state_channels(reactants)
            if not any(_registered_event_signature(item) == _registered_event_signature(edge)
                       for item in legal):
                raise ValueError('Electronic-state event metadata differs from the registered channel')
        else:
            raise ValueError('Unknown context event kind: ' + str(kind))
        return {'valid': True, 'atom_inventory': True, 'charge_electrons': True,
                'mapped_replay': True, 'port_identity': True,
                'rule_reenumeration': kind in ('photon_absorption', 'chemical_reaction', 'bond_reaction'),
                'policy': self.policy}

    def capability_report(self):
        return {**self.network.capability_report(),
                'polymer_context': 'typed continuation ports; real expansion and re-enumeration',
                'polymer_activity_policy': 'Every polymer atom actually changed or in a photon site must '
                    'first be active; unchanged read-support and resonance redraw may remain frozen. '
                    'Activation is a separate nonchemical context-expansion event.',
                'context_provider_checkpoint': 'content-addressed built-in provider definitions',
                'context_support_radius': self.support_radius,
                'local_proposal_selection': 'exact mapped deduplication; round-robin reaction family, '
                    'energy eligibility and site; bounded attempts and emitted edges',
                'local_proposal_truncation': 'recorded by family in generation_trace/deferred; '
                    'unattempted proposals are not checkpointed and require rerunning the source',
                'hydrogen_variant_policy': 'site-grouped for scheduling; all distinct mapped/isotopic variants retained'}
