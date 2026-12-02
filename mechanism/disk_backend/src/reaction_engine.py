"""Unified state-aware event network for polymer pathway generation.

The neutral bond-order enumerator is retained as one registered domain.
Explicit ionic and wider-element radical events use the same mapped state,
conservation, electronic-state and unknown-energy services. No quantum job,
solvation, kinetics, lifetime or property calculation is performed here.
"""
from collections import Counter, defaultdict
from copy import deepcopy
from functools import lru_cache
from itertools import combinations_with_replacement
import json

from rdkit import Chem,rdBase

from .chemical_state import (SUPPORTED_ELEMENTS, assign_global_maps, atom_inventory, canonical_key,
    connected_metadata, electron_inventory, parse_molecule, validate_molecule, normalize_ordinary_pairs, ChemicalStateError,
    is_biradical)
from .elementary_event_network import ElementaryBondNetwork, is_oxygen
from .generic_radical_rules import generate as radical_events
from .ionic_event_rules import generate as ionic_events
from .screening_energy import ScreeningEnergy
from .event_policy import (admits_connected_oxygen, atomic_radical_policy, canonical_rule_fields,
                           oxygen_component_policy, validate_event as replay_event)
from .photochemical_event_rules import (photo_absorption_specs, photo_chemical_specs,
                                       apply_spec, photo_state, complete_ordinary_spec)
from .singlet_oxygen_rules import (perepoxide_abstraction_specs, singlet_oxygen_deactivation_details,
                                    singlet_oxygen_specs)
from .ros_rules import ros_continuation_specs, ros_disproportionation_specs
from .ros_state import ros_identity
from .activation_reference import annotate_activation, activation_rank
from .concerted_event_rules import generate_context_specs as concerted_specs
from .ozonolysis_rules import ozonolysis_specs
from .stereo_policy import stereo_edits_for, apply_bond_stereo_edits
try:
    from .hetero_event_rules import IONIC_SILICON_RULES, generate as hetero_events
except ImportError:
    hetero_events = None
    IONIC_SILICON_RULES = frozenset()


ENGINE_POLICY = {
    'version': 'unified_main_group_events_v2',
    'elements': sorted(SUPPORTED_ELEMENTS),
    'ionic_generation': 'explicit local rules and supplied reactants; no arbitrary heterolysis',
    'direct_excitation': 'neutral closed-shell parents only; no existing radical or O2 excitation',
    'solvent': 'explicit reacting molecules only; no nonbonded solvation model',
    'missing_energy': 'unknown with reason, not zero and not automatic rejection',
    'ordinary_state_policy': 'adjacent pairing; no intramolecular opposite charges; isolated CO, ozone, carbonyl oxide, persulfoxide, perepoxide and pentacoordinate-silicon Lewis exceptions',
    'no_DFT': True,
}


@lru_cache(maxsize=128)
def _ordinary_metadata(graph, policy):
    info = validate_molecule(graph, policy=policy)
    identity = canonical_key(graph)
    return {'graph': graph, 'kind': 'ordinary_graph',
            'spin': 'unresolved_for_radicals', 'components': connected_metadata(graph),
            'reactive_oxygen': ros_identity(parse_molecule(graph)),
            'chemical_key': identity['key'], 'mapped_graph_key': identity['mapped_key'],
            'resonance_truncated': identity['resonance_truncated'],
            'total_charge': sum(a.GetFormalCharge() for a in parse_molecule(graph).GetAtoms()),
            'validation': info}


def _bond_changes(edge):
    maps = edge.get('source_atom_maps') or []
    changes = []
    for edit in edge.get('physical_edits') or edge.get('edits') or []:
        atoms = edit.get('atoms') or []
        if len(atoms) == 2 and maps and all(isinstance(i, int) and 0 <= i < len(maps) for i in atoms):
            changes.append({'atom_maps': [maps[i] for i in atoms],
                            'before': edit.get('before'), 'after': edit.get('after')})
    return changes


def _legacy_eligible(graphs):
    """Any element set may enter the neutral bond-order enumerator.

    The check is the ordinary validator, not an element list. A graph with an
    unsupported element, a formal charge this enumerator cannot bookkeep, or
    inconsistent electrons is not a neutral representation, so the enumerator
    does not run. Inside the enumerator, an atom's maximum bond-order sum is
    its valence-electron count when that count is at most two, and eight
    minus that count otherwise.
    """
    for graph in graphs:
        mol = parse_molecule(graph)
        try:
            validate_molecule(mol, policy='neutral_only', state_scope='representation')
        except ValueError:
            return False
    return True


_LEGACY_RADICAL_FAMILIES = frozenset((
    'radical recombination',
    'photo-Fries radical-pair recombination',
))
# Ground-state radical steps the current rules own. The bond-order enumerator
# is not asked for these; a second implementation would record a legacy id.
_CURRENT_RADICAL_FAMILIES = (
    'radical recombination',
    'photo-Fries radical-pair recombination',
    'acyl radical decarbonylation',
    'alkoxy radical beta-scission',
    'acyloxy radical decarboxylation',
)


def _enumeration_expired():
    from search_observer import enumeration_expired
    return enumeration_expired()


def _event_site(edge):
    maps = edge['source_atom_maps']
    return tuple(sorted({maps[i] for edit in edge.get('physical_edits', edge.get('edits', ()))
                         for i in edit['atoms']}))


class UnifiedReactionNetwork:
    def __init__(self, limit=64, atom_limit=128, *, policy='restricted_ions',
                 guard_maps=(), allow_thermal=True, enable_ionic=True,
                 allow_atomic_radical_dissociation=False, allow_extended_oxygen=False,
                 gas_phase_pyrolysis=False):
        if policy not in ('neutral_only', 'restricted_ions'):
            raise ValueError('Unknown chemical-state policy')
        self.limit, self.atom_limit = int(limit), int(atom_limit)
        self.policy, self.allow_thermal = policy, bool(allow_thermal)
        self.enable_ionic = bool(enable_ionic) and policy == 'restricted_ions'
        self.allow_atomic_radical_dissociation = bool(allow_atomic_radical_dissociation)
        self.allow_extended_oxygen = bool(allow_extended_oxygen)
        self.gas_phase_pyrolysis = bool(gas_phase_pyrolysis)
        self.polar_or_protic_medium = False
        self.guard_maps = set(guard_maps)
        self.legacy = ElementaryBondNetwork(max(self.limit, 64), atom_limit=atom_limit,
                                            guard_maps=guard_maps)
        self.legacy.gas_phase_pyrolysis = self.gas_phase_pyrolysis
        self.descriptors = self.legacy.descriptors
        self.energy = ScreeningEnergy()
        self.deferred = []
        self.cache = {}
        self.generation_trace = []
        self.initial_maps = set()
        self.reaction_orders = (1, 2)

    def initial(self, graph, oxygen_term='X3Sigma_g-'):
        mapped = assign_global_maps([graph], reserved_maps=self.initial_maps)[0]
        paired=normalize_ordinary_pairs(parse_molecule(mapped))
        mapped=Chem.MolToSmiles(paired['mol'])
        self.initial_maps.update(a.GetAtomMapNum() for a in parse_molecule(mapped).GetAtoms())
        # Normalize an explicitly supplied O2 drawing before the initial
        # state is registered.  Reaction products must retain the exact
        # graph produced by their recorded edits for independent replay.
        original_oxygen = None
        oxygen = parse_molecule(mapped)
        if (is_oxygen(mapped) and not any(a.GetFormalCharge() for a in oxygen.GetAtoms())
                and oxygen.GetBondWithIdx(0).GetBondTypeAsDouble() == 1):
            original_oxygen = mapped
            rw = Chem.RWMol(oxygen)
            rw.GetBondWithIdx(0).SetBondType(Chem.BondType.DOUBLE)
            for atom in rw.GetAtoms():
                atom.SetNumRadicalElectrons(0)
                atom.SetNoImplicit(True)
            oxygen = rw.GetMol()
            Chem.SanitizeMol(oxygen)
            mapped = Chem.MolToSmiles(oxygen)
        token=self.ordinary(mapped, oxygen_term=oxygen_term)
        if paired['adjustments']:
            self.descriptor(token)['input_pairing_normalizations']=paired['adjustments']
        if original_oxygen is not None:
            self.descriptor(token)['input_oxygen_representation'] = {
                'original_graph': original_oxygen,
                'canonical_graph': mapped,
                'change': 'oxygen_Lewis_drawing',
            }
        return token

    def ordinary(self, graph, oxygen_term='unknown'):
        validate_molecule(graph, policy=self.policy)
        mol = parse_molecule(graph)
        if len(Chem.GetMolFrags(mol)) != 1:
            raise ValueError('Each ordinary state token must be one connected species')
        graph = Chem.MolToSmiles(mol)
        if is_oxygen(graph) and sum(a.GetFormalCharge() for a in mol.GetAtoms()) == 0:
            if any(a.GetFormalCharge() for a in mol.GetAtoms()):
                raise ValueError('This neutral O2 Lewis drawing is not supported by the oxygen-state service; '
                                 'use O=O with an explicit oxygen term')
            return self.legacy.ordinary(graph, oxygen_term)
        return 'G|' + graph

    def descriptor(self, token):
        if token.startswith('G|'):
            # Keep a network-local copy: checkpoint/resume can reuse immutable
            # ordinary-molecule metadata without exposing the shared LRU's
            # mutable nested structures to callers or other network instances.
            if token not in self.descriptors:
                self.descriptors[token] = deepcopy(_ordinary_metadata(token[2:], self.policy))
            return self.descriptors[token]
        return self.legacy.descriptor(token)

    def graph(self, token):
        return token[2:] if token.startswith('G|') else self.descriptor(token)['graph']

    def potential_model(self, token):
        return (self.energy.species(self.graph(token)) if token.startswith('G|') else
                self.energy.electronic_species(self.descriptor(token)))

    def state_fingerprint(self, token):
        d = self.descriptor(token)
        if token.startswith('G|'):
            mapped_key, truncated = d['mapped_graph_key'], d['resonance_truncated']
        else:
            identity = canonical_key(d['graph'])
            mapped_key, truncated = identity['mapped_key'], identity['resonance_truncated']
        # A truncated resonance traversal cannot prove two distinct drawings
        # inequivalent or safely merge them. Keep the exact mapped drawing.
        key = mapped_key if not truncated else d['graph']
        sites = tuple(sorted(d.get('site_maps') or d.get('excitation_site', {}).get('atom_maps', ())))
        return (key, d['kind'], d.get('spin'), d.get('term'), d.get('manifold'), sites,
                bool(truncated))

    def candidate_combinations(self, state):
        """Sparse combinations actually supported by the registered rules.

        Registered chemistry is unary or binary. Higher arities are not invented.
        """
        unique = sorted(set(state))
        for arity in self.reaction_orders:
            for tokens in combinations_with_replacement(unique, arity):
                if any(state.count(t) < tokens.count(t) for t in tokens):
                    continue
                yield tokens

    def _validate_edge(self, edge):
        rr, pp = edge['reactants'], edge['products']
        for t,graph in zip(edge['product_tokens'],pp):
            validate_molecule(graph, policy=self.policy,state_scope='excited' if t.startswith('E|') else 'ordinary')
        if atom_inventory(rr) != atom_inventory(pp):
            raise AssertionError(('Atom/isotope/map inventory changed', edge['family']))
        if electron_inventory(rr) != electron_inventory(pp):
            raise AssertionError(('Charge/electron inventory changed', edge['family']))
        edge['validation'] = replay_event(edge, policy=self.policy)
        return annotate_activation(edge)

    def validate_event(self, edge):
        checked = replay_event(edge, policy=self.policy)
        reactants = tuple(edge.get('reactant_tokens', ()))
        if not reactants:
            raise ValueError('Registered event validation requires explicit reactant state tokens')
        allowed = self.candidates(reactants) + self.state_channels(reactants)
        if len(reactants) == 1:
            allowed = allowed + self.excitation(reactants[0])
        def signature(value):
            value = canonical_rule_fields(value)
            return json.dumps({k: v for k, v in value.items()
                if k not in ('validation', 'external_assessment_ids')},
                sort_keys=True, separators=(',', ':'))
        if signature(edge) not in {signature(candidate) for candidate in allowed}:
            if getattr(self, 'enumeration_truncated', False):
                from search_observer import EnumerationBudgetReached, truncation_note
                raise EnumerationBudgetReached(truncation_note())
            raise ValueError('Event is not registered for the supplied states, rules and condition switches')
        return checked

    def _wrap_local(self, reactants, edge):
        products = tuple(sorted(self.ordinary(g) for g in edge['products']))
        rr = tuple(self.graph(t) for t in reactants)
        pp = tuple(self.graph(t) for t in products)
        source = Chem.Mol(parse_molecule(rr[0]))
        for graph in rr[1:]:
            source = Chem.CombineMols(source, parse_molecule(graph))
        edits = [edit for field in ('resonance_edits', 'electronic_representation_edits',
                                    'physical_edits') for edit in edge.get(field, ())]
        value = {**edge, **stereo_edits_for(source, edits), 'reactants': rr, 'products': pp,
                 'reactant_tokens': tuple(reactants), 'product_tokens': products,
                 'reactant_states': [self.descriptor(t) for t in reactants],
                 'product_states': [self.descriptor(t) for t in products],
                 'energy': self.energy.reaction(rr, pp, edge.get('photons', 0),
                     [self.potential_model(t) for t in reactants],
                     [self.potential_model(t) for t in products])}
        return self._validate_edge(value)

    def _register_local(self, state):
        return self.legacy.register(state)

    def register_pending_fragment(self, graph, *, origin=None, spin='unknown'):
        """Register a separated fragment whose electronic assignment is pending."""
        state = photo_state(graph, kind='localized_pending_fragment', site_maps=[],
                            parent=None, spin=spin, manifold='product_surface_pending', origin=origin)
        state['source_excitation_consumed'] = True
        return self._register_local(state)

    def register_correlated(self, graphs, *, origin=None, spin='unknown'):
        state = photo_state('.'.join(sorted(graphs)), kind='localized_correlated_ensemble',
                            site_maps=[], parent=None, spin=spin,
                            manifold='product_surface_pending', origin=origin)
        state['source_excitation_consumed'] = True
        state['stable_cage_minimum_asserted'] = False
        return self._register_local(state)

    def _record_state_event(self, reactants, products, edge):
        rr = tuple(self.graph(t) for t in reactants)
        pp = tuple(self.graph(t) for t in products)
        product_models = [self.potential_model(t) for t in products]
        if edge.get('product_surface_pending'):
            product_models = [{**m, 'state_offset_kJ_mol': None,
                               'state_energy_pending_reason': edge['product_surface_pending']}
                              for m in product_models]
        event = {**edge, 'reactants': rr, 'products': pp,
                 'reactant_tokens': tuple(reactants), 'product_tokens': tuple(products),
                 'reactant_states': [self.descriptor(t) for t in reactants],
                 'product_states': [self.descriptor(t) for t in products],
                 'energy': self.energy.reaction(rr, pp, edge.get('photons', 0),
                     [self.potential_model(t) for t in reactants],
                     product_models)}
        event.setdefault('physical_edits', [])
        event.setdefault('electronic_representation_edits', [])
        event.setdefault('resonance_edits', [])
        event['edits'] = self._net_edits(event)
        return self._validate_edge(event)

    @staticmethod
    def _net_edits(edge):
        values = {}
        for field in ('initial_representation_edits', 'resonance_edits',
                      'electronic_representation_edits', 'physical_edits'):
            for edit in edge.get(field, []):
                key = tuple(sorted(edit['atoms']))
                if key not in values:
                    values[key] = [edit['before'], edit['after']]
                else:
                    values[key][1] = edit['after']
        return [{'atoms': list(k), 'before': v[0], 'after': v[1]}
                for k, v in sorted(values.items()) if v[0] != v[1]]

    def _local_chemical_event(self, reactants, spec):
        mols = [parse_molecule(self.graph(t)) for t in reactants]
        source = Chem.Mol(mols[0])
        for mol in mols[1:]:
            source = Chem.CombineMols(source, mol)
        from .site_focus import admit_spec
        if not admit_spec(spec, source):
            return None
        edits = [edit for field in ('resonance_edits', 'electronic_representation_edits',
                                    'physical_edits') for edit in spec.get(field, ())]
        spec = {**spec, **stereo_edits_for(source, edits)}
        try:
            ordinary_product=not any(t.startswith('E|') for t in reactants) or spec.get('product_state_policy')=='ordinary_products_spin_unresolved'
            if ordinary_product:spec=complete_ordinary_spec(source,spec)
            result = apply_spec(source, spec)
            Chem.SanitizeMol(result)
            validate_molecule(result, policy=self.policy,state_scope='ordinary' if ordinary_product else 'excited')
        except (ValueError, RuntimeError):
            return None
        graphs = tuple(sorted(Chem.MolToSmiles(m) for m in Chem.GetMolFrags(result, asMols=True)))
        if spec.get('product_state_policy') == 'ordinary_products_spin_unresolved':
            products = tuple(sorted(self._product_token(g, spec) for g in graphs))
        elif any(t.startswith('E|') for t in reactants):
            if len(graphs) > 1:
                products = (self.register_correlated(graphs, origin=spec['family']),)
            else:
                products = (self.register_pending_fragment(graphs[0], origin=spec['family']),)
        else:
            products = tuple(sorted(self._product_token(g, spec) for g in graphs))
        return self._record_state_event(reactants, products, spec)

    def _product_token(self, graph, spec):
        """Register one product graph. An explicit dioxygen term stays on that fragment only."""
        term = spec.get('product_oxygen_term')
        if term:
            mol = parse_molecule(graph)
            if (is_oxygen(graph) and not any(atom.GetFormalCharge() for atom in mol.GetAtoms())
                    and not any(atom.GetNumRadicalElectrons() for atom in mol.GetAtoms())):
                return self.ordinary(graph, oxygen_term=term)
        return self.ordinary(graph)

    def _notation_transition(self, reactants, products, family, kind, **extra):
        """Calculate graph-display edits between electronic states by mapped atoms."""
        before_mols = [parse_molecule(self.graph(t)) for t in reactants]
        after_mols = [parse_molecule(self.graph(t)) for t in products]
        before = Chem.Mol(before_mols[0])
        for mol in before_mols[1:]:
            before = Chem.CombineMols(before, mol)
        after = Chem.Mol(after_mols[0])
        for mol in after_mols[1:]:
            after = Chem.CombineMols(after, mol)
        maps = [a.GetAtomMapNum() for a in before.GetAtoms()]
        if not all(maps) or len(set(maps)) != len(maps):
            raise ValueError('Electronic state transitions require unique atom maps')
        target = {a.GetAtomMapNum(): a for a in after.GetAtoms()}
        edits = []
        for bond in before.GetBonds():
            i, j = bond.GetBeginAtomIdx(), bond.GetEndAtomIdx()
            a, b = target[maps[i]], target[maps[j]]
            other = after.GetBondBetweenAtoms(a.GetIdx(), b.GetIdx())
            if other is None:
                raise ValueError('Electronic state transition changed sigma connectivity')
            if bond.GetBondTypeAsDouble() != other.GetBondTypeAsDouble():
                edits.append({'atoms': [i, j], 'before': bond.GetBondTypeAsDouble(),
                              'after': other.GetBondTypeAsDouble()})
        radicals = [{'atom': i, 'map': maps[i], 'before': a.GetNumRadicalElectrons(),
                     'after': target[maps[i]].GetNumRadicalElectrons()}
                    for i, a in enumerate(before.GetAtoms())
                    if a.GetNumRadicalElectrons() != target[maps[i]].GetNumRadicalElectrons()]
        charges = [{'atom': i, 'map': maps[i], 'before': a.GetFormalCharge(),
                    'after': target[maps[i]].GetFormalCharge()}
                   for i, a in enumerate(before.GetAtoms())
                   if a.GetFormalCharge() != target[maps[i]].GetFormalCharge()]
        edge = {'rule_id': 'photo.' + family.replace(' ', '_'), 'rule_version': 1,
                'family': family, 'event_kind': kind, 'source_atom_maps': maps,
                'physical_edits': [], 'resonance_edits': [],
                'electronic_representation_edits': edits, 'radical_edits': radicals,
                'resonance_charge_edits': charges, 'charge_edits': [],
                'photons': 0, 'event_operations': [kind],
                'elementary_status': 'conditional electronic/fragment bookkeeping; surface pending',
                'evidence': {'grade': 'pending', 'scope': 'Electronic-state assignment, lifetime and energy pending.'},
                **extra}
        return self._record_state_event(reactants, products, edge)

    def _annotate_legacy(self, edge):
        value = dict(edge)
        value.setdefault('rule_id', 'legacy.' + edge['family'].replace(' ', '_'))
        value.setdefault('rule_version', 1)
        if value['family']=='peroxy radical addition to CO':
            value.update(rule_id='radical.CO_peroxy_addition',rule_version=2,
                charge_edit_semantics='neutral_CO_Lewis_reencoding',
                elementary_status='radical addition; subsequent O-O beta scission is a separate event',
                evidence={'grade':'model_quantum_chemistry','doi':['10.1134/S0023158408010011','10.1021/jp067597a'],
                          'scope':'ROO radical addition to CO; O-O bond retained in RO-O-C(radical)=O.'})
        value.setdefault('evidence', {'grade': 'legacy_structural_template',
                                    'scope': 'See recorded rule and its specific evidence limits.'})
        value['backend'] = 'legacy_CHOCl_neutral'
        # Legacy graph rules operate on a Kekule drawing. Make the source
        # aromatic-to-Kekule alignment explicit before any recorded edits.
        graphs = [parse_molecule(g) for g in value['reactants']]
        combined = Chem.Mol(graphs[0])
        for mol in graphs[1:]:
            combined = Chem.CombineMols(combined, mol)
        if any(b.GetIsAromatic() for b in combined.GetBonds()):
            kekule = Chem.Mol(combined)
            Chem.Kekulize(kekule, clearAromaticFlags=True)
            alignment = []
            for bond in combined.GetBonds():
                a, b = bond.GetBeginAtomIdx(), bond.GetEndAtomIdx()
                actual = kekule.GetBondBetweenAtoms(a, b).GetBondTypeAsDouble()
                if bond.GetBondTypeAsDouble() != actual:
                    alignment.append({'atoms': [a, b], 'before': bond.GetBondTypeAsDouble(),
                                      'after': actual})
            value['initial_representation_edits'] = alignment
            value['edits'] = self._net_edits(value)
        graph_edits = [edit for field in ('resonance_edits', 'electronic_representation_edits',
                                          'physical_edits') for edit in value.get(field, ())]
        value.update(stereo_edits_for(combined, graph_edits))
        # The legacy search canonicalizes its *product* through its own
        # resonance enumerator. That choice is not a physical bond edit and
        # can even move two separated radicals onto one atom. Keep the raw
        # result of the recorded bond operations as the actual product. This
        # avoids silently appending an unrecorded representation change.
        if value.get('physical_edits') and value.get('event_kind') in ('bond_reaction', 'hydrogen_transfer'):
            reactants = tuple(value['reactant_tokens'])
            rule = self.legacy._rule(reactants)
            if list(rule.atom_maps) != list(value['source_atom_maps']):
                raise ValueError('Legacy source atom order changed during event adaptation')
            target = list(rule.initial)
            # Legacy initial state is already Kekule, unlike the input graph.
            # The original net edits are indexed against that state.
            for edit in edge.get('edits', ()):
                index = rule.ix(*edit['atoms'])
                if target[index] != edit['before']:
                    raise ValueError('Legacy net edit does not match its source representation')
                target[index] = edit['after']
            raw = rule.raw(tuple(target))
            if raw is None:
                raise ValueError('Legacy physical product has an invalid graph')
            raw_graphs = tuple(sorted(raw['key'].split('.')))
            carbonyl_cleavage = value['family'] in (
                'excited carbonyl alpha cleavage', 'excited carbonyl beta cleavage')
            if not any(t.startswith('E|') for t in reactants) or carbonyl_cleavage:
                actual=parse_molecule(raw['key'])
                by_map={a.GetAtomMapNum():a for a in actual.GetAtoms()}
                notation={k:value.get(k,[]) for k in ('initial_representation_edits','resonance_edits',
                    'resonance_charge_edits','resonance_radical_edits','electronic_representation_edits')}
                baseline=apply_spec(combined,notation)
                for field,method in [('charge_edits','GetFormalCharge'),('radical_edits','GetNumRadicalElectrons')]:
                    value[field]=[{'atom':i,'map':a.GetAtomMapNum(),'before':getattr(a,method)(),
                        'after':getattr(by_map[a.GetAtomMapNum()],method)()} for i,a in enumerate(baseline.GetAtoms())
                        if getattr(a,method)()!=getattr(by_map[a.GetAtomMapNum()],method)()]
                value=complete_ordinary_spec(combined,value)
                finished=apply_spec(combined,value)
                with rdBase.BlockLogs():Chem.SanitizeMol(finished)
                raw_graphs=tuple(sorted(Chem.MolToSmiles(part) for part in Chem.GetMolFrags(finished,asMols=True)))
                value['edits']=self._net_edits(value)
            old_graphs = tuple(value['products'])
            if raw_graphs != tuple(sorted(old_graphs)) or value['family'] in (
                    'excited carbonyl alpha cleavage', 'excited carbonyl beta cleavage'):
                if value['family'] in ('excited carbonyl alpha cleavage', 'excited carbonyl beta cleavage'):
                    value['product_state_policy'] = 'ordinary_products_spin_unresolved'
                    value['product_spin_correlation'] = 'unresolved; no separate relaxation or cage minimum asserted'
                    products = tuple(sorted(self.ordinary(g) for g in raw_graphs))
                elif any(t.startswith('E|') for t in reactants):
                    products = ((self.register_correlated(raw_graphs, origin=value['family']),)
                                if len(raw_graphs) > 1 else
                                (self.register_pending_fragment(raw_graphs[0], origin=value['family']),))
                else:
                    products = tuple(sorted(self.ordinary(g) for g in raw_graphs))
                rr = tuple(self.graph(t) for t in reactants)
                pp = tuple(self.graph(t) for t in products)
                value.update({'products': pp, 'product_tokens': products,
                    'product_states': [self.descriptor(t) for t in products],
                    'legacy_normalized_product_graphs': old_graphs,
                    'product_representation_selection': 'direct result of recorded edits',
                    'energy': self.energy.reaction(rr, pp, value.get('photons', 0),
                        [self.potential_model(t) for t in reactants],
                        [self.potential_model(t) for t in products])})
        quenched = [edit for edit in value.get('radical_edits', ())
                    if edit.get('before') == 1 and edit.get('after') == 0]
        if value.get('family') == 'beta scission' and len(quenched) >= 2:
            value['evidence'] = {'grade': 'structural_template', 'doi': ['10.1021/ar50041a002'],
                'scope': ('Norrish type II fragmentation of 1,4-biradicals, '
                          'e.g. Wagner, Acc. Chem. Res. 1971, 4, 168.')}
        return self._validate_edge(value)

    def candidates(self, reactants, *, focus_atom_maps=None, family=None):
        from .site_focus import focus_scope
        with focus_scope(focus_atom_maps, family):
            return self._candidates(tuple(reactants))

    def _candidates(self, reactants):
        from .site_focus import focus_active
        reactants = tuple(sorted(reactants))
        cache_key = (reactants, bool(self.polar_or_protic_medium))
        focused = focus_active()
        if not focused and cache_key in self.cache:
            self.enumeration_truncated = False
            return self.cache[cache_key]
        graphs = tuple(self.graph(t) for t in reactants)
        size = sum(parse_molecule(g).GetNumAtoms() for g in graphs)
        if size > self.atom_limit:
            self.deferred.append({'reactants': reactants, 'status': 'window_insufficient',
                                  'reason': 'local atom budget', 'atoms': size})
            self.cache[cache_key] = []
            return []
        ordinary = all(t.startswith('G|') for t in reactants)
        local_excited = [t for t in reactants if t.startswith('E|') and
                         self.descriptor(t).get('kind', '').startswith('localized_')]
        legacy = _legacy_eligible(graphs)
        out = []
        bounded = False
        if local_excited:
            if (len(local_excited) == 1 and len(reactants) <= 2 and
                    all(t.startswith(('G|', 'E|')) for t in reactants)):
                state = self.descriptor(local_excited[0])
                if state.get('kind') not in ('localized_correlated_ensemble', 'localized_pending_fragment'):
                    mols = [parse_molecule(g) for g in graphs]
                    source = Chem.Mol(mols[0])
                    for mol in mols[1:]:
                        source = Chem.CombineMols(source, mol)
                    for spec in photo_chemical_specs(source, state, reactant_mols=mols):
                        event = self._local_chemical_event(reactants, spec)
                        if event is not None:
                            out.append(event)
                elif (state.get('kind') == 'localized_pending_fragment'
                      and any(is_biradical(g) for g in graphs)):
                    # Excitation was already consumed. The biradical is a
                    # ground-state reactant; radical steps do not wait on the
                    # thermal switch or on a separate relaxation record.
                    for edge in radical_events(graphs, policy=self.policy,
                            allow_atomic_radical_dissociation=self.allow_atomic_radical_dissociation):
                        out.append(self._wrap_local(reactants, edge))
        elif any(t.startswith('O|') for t in reactants):
            oxygen = [t for t in reactants if t.startswith('O|')]
            if (self.allow_thermal and len(oxygen) == 1 and
                    all(t.startswith(('G|', 'O|')) for t in reactants) and
                    self.descriptor(oxygen[0]).get('term') == 'X3Sigma_g-'):
                terms = [self.descriptor(t).get('term') if t.startswith('O|') else None
                         for t in reactants]
                for edge in radical_events(graphs, policy=self.policy, oxygen_terms=terms,
                        allow_atomic_radical_dissociation=self.allow_atomic_radical_dissociation,
                        families=('triplet O2 radical capture', 'triplet O2 H abstraction')):
                    out.append(self._wrap_local(reactants, edge))
        elif legacy and not _enumeration_expired():
            # A ground-state biradical keeps the radical rules whether or not
            # the thermal switch is on. Closed-shell thermal chemistry does not.
            biradical = any(is_biradical(g) for g in graphs)
            if self.allow_thermal or any(t.startswith('E|') for t in reactants):
                for edge in self.legacy.candidates(reactants):
                    if edge.get('family') in _LEGACY_RADICAL_FAMILIES:
                        continue
                    if _enumeration_expired():
                        break
                    try:out.append(self._annotate_legacy(edge))
                    except ChemicalStateError as exc:
                        self.deferred.append({'status': 'ordinary_state_policy_rejected',
                            'reason': str(exc), 'bond_changes': _bond_changes(edge)})
            elif biradical and ordinary:
                for edge in radical_events(graphs, policy=self.policy,
                        allow_atomic_radical_dissociation=self.allow_atomic_radical_dissociation):
                    out.append(self._wrap_local(reactants, edge))
        elif ((self.allow_thermal or any(is_biradical(g) for g in graphs))
              and all(t.startswith(('G|', 'O|')) for t in reactants)):
            terms = [self.descriptor(t).get('term') for t in reactants]
            if not any(t.startswith('O|') and self.descriptor(t).get('term') != 'X3Sigma_g-'
                       for t in reactants):
                for edge in radical_events(graphs, policy=self.policy, oxygen_terms=terms,
                        allow_atomic_radical_dissociation=self.allow_atomic_radical_dissociation):
                    out.append(self._wrap_local(reactants, edge))
        if legacy and ordinary and self.allow_thermal and not _enumeration_expired():
            for edge in radical_events(graphs, policy=self.policy,
                    allow_atomic_radical_dissociation=self.allow_atomic_radical_dissociation,
                    families=_CURRENT_RADICAL_FAMILIES):
                out.append(self._wrap_local(reactants, edge))
            # The bond-order enumerator does not record every radical step it
            # can reach, including an H abstraction whose product is diradical
            # O2. Ask the radical rules for that family when this call has not
            # already recorded it. Element identity does not decide.
            if not any(edge.get('family') == 'H atom abstraction' for edge in out):
                for edge in radical_events(graphs, policy=self.policy,
                        allow_atomic_radical_dissociation=self.allow_atomic_radical_dissociation,
                        families=('H atom abstraction',)):
                    out.append(self._wrap_local(reactants, edge))
        # Element identity does not choose this generator. A neutral graph the
        # bond-order enumerator can bookkeep still gets these concerted steps.
        if ordinary and len(reactants) <= 2 and self.allow_thermal:
            for spec in concerted_specs([parse_molecule(g) for g in graphs], policy=self.policy,
                                         gas_phase_pyrolysis=self.gas_phase_pyrolysis):
                if (spec.get('charge_edits') and not self.enable_ionic and
                        spec.get('requires_ionic') is not False):
                    continue
                event = self._local_chemical_event(reactants, spec)
                if event is not None:
                    out.append(event)
        from search_observer import cancelled as _search_cancelled
        if ordinary and self.enable_ionic and not _search_cancelled():
            for edge in ionic_events(graphs, policy=self.policy,
                                     allow_atomic_radical_dissociation=self.allow_atomic_radical_dissociation,
                                     polar_medium=self.polar_or_protic_medium):
                out.append(self._wrap_local(reactants, edge))
        if (ordinary and self.allow_thermal and len(reactants) <= 2
                and not _search_cancelled()):
            for spec in ozonolysis_specs([parse_molecule(g) for g in graphs]):
                event = self._local_chemical_event(reactants, spec)
                if event is not None:
                    out.append(event)
        if ordinary and self.allow_thermal and not _search_cancelled():
            parsed = [parse_molecule(g) for g in graphs]
            for spec in ros_continuation_specs(parsed, policy=self.policy):
                event = self._local_chemical_event(reactants, spec)
                if event is not None:
                    out.append(event)
            for spec in perepoxide_abstraction_specs(parsed):
                event = self._local_chemical_event(reactants, spec)
                if event is not None:
                    out.append(event)
        if ordinary and not _search_cancelled() and (self.allow_thermal or self.enable_ionic):
            for spec in ros_disproportionation_specs([parse_molecule(g) for g in graphs],
                    allow_h_atom=self.allow_thermal, allow_electron_transfer=self.enable_ionic):
                event = self._local_chemical_event(reactants, spec)
                if event is not None:
                    out.append(event)
        if not _search_cancelled() and ordinary and (self.allow_thermal or self.enable_ionic) and hetero_events is not None and any(
                a.GetSymbol() in ('S', 'Si') for g in graphs for a in parse_molecule(g).GetAtoms()):
            for edge in hetero_events(graphs, policy=self.policy,
                                      allow_atomic_radical_dissociation=self.allow_atomic_radical_dissociation):
                if (self.allow_thermal or edge.get('rule_id') in IONIC_SILICON_RULES) and (
                        self.enable_ionic or not edge.get('charge_edits')):
                    out.append(self._wrap_local(reactants, edge))
        if not _search_cancelled() and len(reactants) == 2 and all(t.startswith(('G|', 'O|')) for t in reactants):
            oxygen = [t for t in reactants if t.startswith('O|')]
            if len(oxygen) == 1 and self.descriptor(oxygen[0]).get('term') == 'a1Delta_g':
                for spec in singlet_oxygen_specs([parse_molecule(g) for g in graphs],
                                                oxygen_term='a1Delta_g'):
                    event = self._local_chemical_event(reactants, spec)
                    if event is not None:
                        out.append(event)
        if _enumeration_expired():
            bounded = True
            self.enumeration_truncated = True
            self.deferred.append({'reactants': reactants, 'status': 'enumeration_time_bound',
                'reason': 'event enumeration reached the search time bound; later families were not generated',
                'kept': len(out)})
        else:
            self.enumeration_truncated = False
        valid = {}
        if getattr(self,'custom_rules',None) and ordinary and not any(t.startswith(('E|','O|')) for t in reactants):
            from .user_rule_specs import generate
            for spec in generate([parse_molecule(g) for g in graphs],self.custom_rules,allow_thermal=self.allow_thermal,enable_ionic=self.enable_ionic):
                event=self._local_chemical_event(reactants,spec)
                if event is not None:out.append(event)
        for edge in out:
            dienone_edits = edge.get('physical_edits') or edge.get('edits') or []
            if dienone_edits:
                from .thermal_pi_rules import moves_dienone_ring_hydrogen_to_carbonyl
                dienone_mol = parse_molecule(graphs[0])
                for graph in graphs[1:]:
                    dienone_mol = Chem.CombineMols(dienone_mol, parse_molecule(graph))
                if moves_dienone_ring_hydrogen_to_carbonyl(dienone_mol, dienone_edits):
                    self.deferred.append({
                        'rule_id': edge.get('rule_id'), 'family': edge.get('family'),
                        'status': 'dienone_rearomatization_requires_external_proton_transfer',
                        'reason': 'dienone rearomatization requires an external proton source',
                        'bond_changes': _bond_changes(edge)})
                    continue
            if not admits_connected_oxygen(edge.get('rule_id'),
                                           allow_extended_oxygen=self.allow_extended_oxygen):
                oxygen_decision = oxygen_component_policy(edge['products'])
                if not oxygen_decision['allowed']:
                    self.deferred.append({
                        'rule_id': edge.get('rule_id'), 'family': edge['family'],
                        'status': oxygen_decision['status'], 'reason': oxygen_decision['reason'],
                        'bond_changes': _bond_changes(edge)})
                    continue
            dedicated_photo = (edge.get('documented_photo_atomic_channel', False) or
                (edge['family'] == 'excited carbonyl alpha cleavage' and
                 any(t.startswith('E|') for t in reactants)))
            decision = atomic_radical_policy(edge['reactants'], edge['products'],
                allow_atomic=self.allow_atomic_radical_dissociation,
                documented_photo=dedicated_photo)
            if not decision['allowed']:
                self.deferred.append({
                    'rule_id': edge.get('rule_id'), 'family': edge['family'],
                    'status': decision['status'], 'reason': decision['reason'],
                    'bond_changes': _bond_changes(edge), 'created': decision['created']})
                continue
            edge['atomic_radical_policy'] = decision
            maps = edge['source_atom_maps']
            affected = {maps[i] for e in edge.get('physical_edits', edge.get('edits', ()))
                        for i in e['atoms']}
            affected.update(e.get('map') for e in edge.get('charge_edits', ()))
            if affected & self.guard_maps:
                continue
            if tuple(sorted(edge['product_tokens'])) == reactants:
                continue
            signature = (edge['family'], tuple(sorted(edge['product_tokens'])), _event_site(edge))
            valid.setdefault(signature, edge)
        groups = defaultdict(list)
        for edge in valid.values():
            # Unknown energies are a distinct population, not zero or an
            # automatic reason to lose every local slot within a family.
            stratum = 'unknown' if edge['energy'].get('dH_bond_kJ_mol') is None else 'estimated'
            groups[(edge['family'], stratum, edge['activation']['value_kJ_mol'] is None)].append(edge)
        def rank(e):
            h = e['energy'].get('dH_bond_kJ_mol')
            atomic = sum(parse_molecule(g).GetNumAtoms() == 1 for g in e['products'])
            return (atomic, activation_rank(e), h is None, max(0, h) if h is not None else 0, _event_site(e))
        for group in groups.values():
            group.sort(key=rank)
        kept = []
        level = 0
        while True:
            row = [groups[k][level] for k in sorted(groups) if level < len(groups[k])]
            if not row:
                break
            kept.extend(row)
            level += 1
        self.generation_trace.append({'reactants': reactants,
            'generated': len(valid), 'kept': len(kept),
            'families': dict(Counter(e['family'] for e in valid.values())),
            'kept_families': dict(Counter(e['family'] for e in kept)),
            'energy_strata': dict(Counter('unknown' if e['energy'].get('dH_bond_kJ_mol') is None
                                          else 'estimated' for e in valid.values())),
            'kept_energy_strata': dict(Counter('unknown' if e['energy'].get('dH_bond_kJ_mol') is None
                                               else 'estimated' for e in kept)),
            'discarded_families': sorted(set(e['family'] for e in valid.values()) -
                                         set(e['family'] for e in kept)),
            'limit': self.limit})
        from search_observer import cancelled as _search_cancelled
        if focused:
            from .site_focus import current, event_retained
            state = current()
            kept = [edge for edge in kept if event_retained(edge, state.maps, state.family)]
        if _search_cancelled() or bounded or focused:
            return kept
        self.cache[cache_key] = kept
        return kept

    def state_channels(self, reactants, *, focus_atom_maps=None, family=None):
        from .site_focus import current, event_retained, focus_scope, generator_relevant
        with focus_scope(focus_atom_maps, family):
            if not generator_relevant('state'):
                return []
            events = self._state_channels(reactants)
            state = current()
            if state is not None and (state.maps or state.family):
                events = [edge for edge in events if event_retained(edge, state.maps, state.family)]
            return events

    def _state_channels(self, reactants):
        from .photo_state_channels import channel_kind, channel_name, plan
        reactants = tuple(sorted(reactants))
        local = [t for t in reactants if t.startswith('E|') and
                 self.descriptor(t).get('kind', '').startswith('localized_')]
        if local:
            out = []
            if len(reactants) == 1:
                token = local[0]; state = self.descriptor(token); kind = state['kind']
                channels = plan(profile='molecule', kind=kind, manifold=state.get('manifold'),
                                spin=state.get('spin'), n_reactants=1,
                                has_parent=bool(state.get('parent_ground_species')))
                if 'fragment_release' in channels:
                    graphs = self.graph(token).split('.')
                    products = tuple(sorted(self.register_pending_fragment(g, origin=state.get('origin_event_family'))
                                            for g in graphs))
                    out.append(self._notation_transition((token,), products,
                        channel_name('fragment_release'), channel_kind('fragment_release'),
                        stable_cage_minimum_asserted=False, spin_correlation='pending'))
                elif 'relax' in channels:
                    source = parse_molecule(self.graph(token))
                    try:
                        paired = normalize_ordinary_pairs(source)
                        products = (self.ordinary(Chem.MolToSmiles(paired['mol'])),)
                    except ChemicalStateError as exc:
                        self.deferred.append({'status': 'ordinary_state_policy_rejected',
                            'reason': str(exc), 'reactants': (token,)})
                        return out
                    details = ({'ordinary_pairing_adjustments': paired['adjustments'],
                                'ordinary_state_policy': paired['policy']}
                               if paired['adjustments'] else {})
                    out.append(self._notation_transition((token,), products,
                        channel_name('relax'), channel_kind('relax'), **details))
                else:
                    if 'deactivation' in channels:
                        out.append(self._notation_transition((token,),
                            (self.ordinary(state['parent_ground_species']),),
                            channel_name('deactivation'), channel_kind('deactivation')))
            elif len(reactants) == 2:
                oxygen = [t for t in reactants if t.startswith('O|') and
                          self.descriptor(t).get('term') == 'X3Sigma_g-']
                for donor in local:
                    state = self.descriptor(donor)
                    channels = plan(profile='molecule', kind=state.get('kind'), manifold=state.get('manifold'),
                                    spin=state.get('spin'), n_reactants=2, oxygen_term='X3Sigma_g-' if oxygen else None,
                                    has_parent=bool(state.get('parent_ground_species')))
                    if 'energy_transfer' not in channels:
                        continue
                    for token in oxygen:
                        parent = self.ordinary(state['parent_ground_species'])
                        excited_o2 = self.ordinary(self.graph(token), oxygen_term='a1Delta_g')
                        out.append(self._notation_transition(reactants, (parent, excited_o2),
                            channel_name('energy_transfer'), channel_kind('energy_transfer'),
                            energetic_feasibility='pending donor S1/T1 energy',
                            oxygen_state_evidence={'term': 'a1Delta_g', 'conditional': True}))
            return out
        deactivation = self._singlet_oxygen_deactivation(reactants, plan, channel_name, channel_kind)
        if not _legacy_eligible(tuple(self.graph(t) for t in reactants)):
            return deactivation
        return deactivation + [self._annotate_legacy(e) for e in self.legacy.state_channels(reactants)]

    def _singlet_oxygen_deactivation(self, reactants, plan, channel_name, channel_kind):
        """a¹Δg O=O → X³Σg− with the oxygen graph held fixed."""
        if len(reactants) != 1 or not reactants[0].startswith('O|'):
            return []
        token = reactants[0]
        state = self.descriptor(token)
        mol = parse_molecule(self.graph(token))
        channels = plan(profile='molecule', kind=state.get('kind'), manifold=state.get('manifold'),
                        spin=state.get('spin'), n_reactants=1, oxygen_term=state.get('term'),
                        oxygen_is_double=mol.GetNumBonds() == 1 and mol.GetBondWithIdx(0).GetBondTypeAsDouble() == 2)
        if 'singlet_deactivation' not in channels:
            return []
        details = singlet_oxygen_deactivation_details(mol, oxygen_term=state.get('term'))
        if not details:
            return []
        ground = self.ordinary(self.graph(token), oxygen_term=details['product_oxygen_term'])
        return [self._notation_transition((token,), (ground,),
            channel_name('singlet_deactivation'), channel_kind('singlet_deactivation'), **details)]

    def excitation(self, token, *, focus_atom_maps=None, family=None):
        from .site_focus import current, event_retained, focus_scope, generator_relevant
        with focus_scope(focus_atom_maps, family):
            if not generator_relevant('excitation'):
                return []
            events = self._excitation(token)
            state = current()
            if state is not None and (state.maps or state.family):
                events = [edge for edge in events if event_retained(edge, state.maps, state.family)]
            return events

    def _excitation(self, token):
        if not token.startswith('G|'):
            return []
        graph = self.graph(token)
        out = []
        mol = parse_molecule(graph)
        for spec in photo_absorption_specs(mol):
            from .site_focus import admit_spec
            if not admit_spec(spec, mol):
                continue
            if set(spec['site_maps']) & self.guard_maps:
                continue
            try:
                excited = apply_spec(mol, spec)
                Chem.SanitizeMol(excited)
                validate_molecule(excited, policy=self.policy,state_scope='excited')
            except (ValueError, RuntimeError):
                continue
            if spec['kind'] in ('localized_peroxide_excited', 'localized_disulfide_excited',
                                 'direct_halogen_photohomolysis'):
                graphs = [Chem.MolToSmiles(part) for part in Chem.GetMolFrags(excited, asMols=True)]
                products = tuple(sorted(self.ordinary(item) for item in graphs))
                out.append(self._record_state_event((token,), products, spec))
                continue
            # A formal pi excitation can remove the graph basis for E/Z.
            # Deactivation then returns an explicitly unassigned ground graph,
            # not an invented restoration of the input geometry.
            parent = graph
            if spec.get('stereo_edits') or spec.get('stereo_bond_edits'):
                restored = Chem.RWMol(mol)
                apply_bond_stereo_edits(restored, spec)
                for edit in spec.get('stereo_edits', ()):
                    restored.GetAtomWithIdx(edit['atom']).SetChiralTag(Chem.ChiralType.CHI_UNSPECIFIED)
                parent = Chem.MolToSmiles(restored.GetMol())
            state = photo_state(Chem.MolToSmiles(excited), kind=spec['kind'],
                site_maps=spec['site_maps'], parent=parent,
                spin=spec.get('excited_spin', 'S1/T1'),
                manifold=spec.get('excited_manifold', 'S1/T1'))
            if parent != graph:
                state['input_parent_ground_species'] = graph
                state['parent_stereo_assignment'] = 'unassigned after formal excitation'
            product = self._register_local(state)
            out.append(self._record_state_event((token,), (product,), spec))
        return out

    def capability_report(self):
        return {'policy': ENGINE_POLICY, 'state_policy': self.policy,
                'thermal_channels': self.allow_thermal, 'ionic_channels': self.enable_ionic,
                'photo_scope': 'neutral closed-shell carbonyl, peroxide, disulfide, and supported halogen bonds; wavelength, surface and energy pending',
                'oxygen_scope': 'X3 radical/H abstraction; a1 perepoxide addition then allylic abstraction, diene diradical addition/closure, concerted diene [4+2] endoperoxide when s-cis is accessible, sulfide persulfoxide then proton transfer and sulfurane addition; a1 physical deactivation to X3; HO2 H-atom and HO2/superoxide electron-transfer disproportionation to X3 O2; superoxide explicit protonation and O-alkyl substitution; b1 and unrestricted electron transfer not implemented',
                'atomic_radical_dissociation': self.allow_atomic_radical_dissociation,
                'allow_extended_oxygen': self.allow_extended_oxygen,
                'generation_trace': self.generation_trace,
                'deferred': self.deferred + self.legacy.deferred}
