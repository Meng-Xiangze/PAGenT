"""End-to-end checks of real polymer continuations and typed reaction events.

Run: python outputs/check_context_event_bridge.py
Rule fixtures do not assert that any candidate is a PES minimum or a rate.
"""
from copy import deepcopy
import json
import unittest

from rdkit import Chem, RDLogger

from chemical_state import assign_global_maps
from context_event_bridge import ContextEventBridge, context_resonance_forms
from polymer_context import PolymerContext, StaticBlockProvider, context_from_repeat_smiles, graph_from_mol
from reaction_engine import UnifiedReactionNetwork
from check_context_merge import radical_chain, shared_fragment
from context_merge import merge_contexts
from check_polymer_context import two_port_fragment

RDLogger.DisableLog('rdApp.error')
RDLogger.DisableLog('rdApp.warning')


def bridge(**kwargs):
    return ContextEventBridge(UnifiedReactionNetwork(limit=128, atom_limit=200, **kwargs))


def grow(b, token, port_id):
    port = b.context(token).open_ports[port_id]
    edge = b.expansion(token, required={port['anchor_map']})
    if edge is None:
        raise AssertionError('Real continuation could not be materialized')
    return edge


class ContextEventBridgeChecks(unittest.TestCase):
    def test_repeat_view_contains_no_caps_and_target_scope_is_distinct(self):
        for repeat in ('[*:1]CC[*:2]', '[*:1]OCCOC(=O)c1ccc(C(=O)[*:2])cc1'):
            b = bridge()
            token = b.initial(context_from_repeat_smiles(repeat, minimum_repeats=3))
            ctx = b.context(token)
            graph = b.graph(token)
            stubs = [a for a in graph.GetAtoms() if a.GetSymbol() == '*']
            self.assertEqual(len(stubs), 2)
            self.assertTrue(all(a.GetAtomMapNum() == 0 and a.HasProp('_PolymerBoundaryPort') for a in stubs))
            self.assertEqual(sum(b.inventory((token,)).values()), len(ctx.graph))
            self.assertTrue(b.match(token, {'kind': 'smarts', 'value': '[C]'}))
            self.assertFalse(b.match(token, {'kind': 'smiles', 'value': 'CC'}))

    def test_shared_ring_expands_once_with_two_attachments(self):
        _, full, partial, ports, provider, _, hidden = two_port_fragment()
        state = PolymerContext(partial, {ports[0]['anchor_map']}, open_ports=ports,
                               provider=provider, atom_budget=len(full))
        b = bridge()
        token = b.initial(state)
        event = b.expansion(token, required={ports[0]['anchor_map']})
        self.assertEqual(len(event['expansion_delta']), len(hidden))
        self.assertEqual(len(event['expansion_ledger']), 1)
        self.assertEqual(len(event['expansion_ledger'][0]['attachments']), 2)
        self.assertEqual(len(b.context(event['product_tokens'][0]).open_ports), 0)
        self.assertTrue(b.validate_event(json.loads(json.dumps(event)))['valid'])

    def test_radical_limit_counts_known_external_reconnection(self):
        fragments = shared_fragment()
        for context, radical_count in zip(fragments, (2, 1)):
            carbon = next(m for m, a in context.graph.nodes(data=True) if a['element'] == 'C')
            hydrogens = [m for m in context.graph.neighbors(carbon)
                         if context.graph.nodes[m]['element'] == 'H']
            context.graph.remove_nodes_from(hydrogens[:radical_count])
            context.active.difference_update(hydrogens[:radical_count])
            context.graph.nodes[carbon]['radical_electrons'] = radical_count
        merged, _ = merge_contexts(fragments)
        # Each displayed fragment has <=2 radicals, but the shared real
        # external fragment proves that together they form one species.
        with self.assertRaisesRegex(ValueError, 'two formal unpaired'):
            bridge().initial(merged)

    def test_registry_survives_branch_order_and_checkpoint(self):
        b = bridge()
        token = b.initial(context_from_repeat_smiles('[*:1]CC[*:2]', minimum_repeats=3, atom_budget=120))
        ports = list(b.context(token).open_ports.values())
        left = next(p for p in ports if p['id'].endswith(':left'))['id']
        right = next(p for p in ports if p['id'].endswith(':right'))['id']
        left_first = grow(b, token, left)['product_tokens'][0]
        right_first = grow(b, token, right)['product_tokens'][0]
        lr = grow(b, left_first, right)['product_tokens'][0]
        rl = grow(b, right_first, left)['product_tokens'][0]
        self.assertEqual(b.context(lr).instances, b.context(rl).instances)
        instances = b.context(lr).instances.values()
        maps = [m for instance in instances for m in instance.values()]
        self.assertEqual(len(maps), len(set(maps)))
        state = json.loads(json.dumps(b.export_runtime_state()))
        recovered = bridge()
        recovered.descriptors.update(deepcopy(b.descriptors))
        recovered.restore_runtime_state(state)
        self.assertEqual(recovered.export_runtime_state(), state)
        self.assertEqual(recovered.fingerprint(lr), b.fingerprint(lr))

    def test_unsatisfied_expansion_does_not_mutate_registry_or_context(self):
        state = context_from_repeat_smiles('[*:1]CC[*:2]', minimum_repeats=1)
        state.atom_budget = len(state.graph)
        b = bridge()
        token = b.initial(state)
        before = b.context(token).snapshot()
        registry = b.export_runtime_state()
        port = next(iter(b.context(token).open_ports.values()))
        self.assertIsNone(b.expansion(token, required={port['anchor_map']}))
        self.assertEqual(b.context(token).snapshot(), before)
        self.assertEqual(b.export_runtime_state(), registry)
        self.assertTrue(any(x['status'] == 'window_insufficient' for x in b.deferred))

    def test_cleaved_long_chain_splits_recombines_and_keeps_formal_energy(self):
        b = bridge()
        context = context_from_repeat_smiles('[*:1]CC[*:2]', minimum_repeats=5, atom_budget=180)
        # This test isolates splitting/recombination, not window scheduling;
        # a separate regression requires an F center to activate first.
        context.active = set(context.graph)
        token = b.initial(context)
        split = next(e for e in b.candidates((token,)) if e['family'] == 'sigma homolysis'
                     and len(e['product_tokens']) == 2 and all(t.startswith('C|') for t in e['product_tokens']))
        self.assertEqual(split['energy']['dH_bond_kJ_mol'], 348.0)
        self.assertTrue(b.validate_event(json.loads(json.dumps(split)))['valid'])
        left, right = split['product_tokens']
        self.assertEqual([len(b.context(t).open_ports) for t in (left, right)], [1, 1])
        event = next(e for e in b.candidates((left, right)) if e['family'] == 'radical recombination'
                     and len(e['product_tokens']) == 1 and e['product_tokens'][0].startswith('C|'))
        self.assertEqual(b.inventory((left, right)), b.inventory(event['product_tokens']))
        self.assertEqual(event['energy']['dH_bond_kJ_mol'], -348.0)
        self.assertTrue(b.validate_event(json.loads(json.dumps(event)))['valid'])
        self.assertEqual(len(b.context(event['product_tokens'][0]).components()), 1)
        grown = grow(b, left, next(iter(b.context(left).open_ports)))
        self.assertTrue(b.validate_event(json.loads(json.dumps(grown)))['valid'])
        old = b.context(left)
        new = b.context(grown['product_tokens'][0])
        self.assertEqual({m for m in old.graph if old.graph.nodes[m].get('radical_electrons')},
                         {m for m in old.graph if new.graph.nodes[m].get('radical_electrons')})
        tampered = deepcopy(split)
        tampered['physical_edits'][0]['after'] = 2
        with self.assertRaises(ValueError):
            b.validate_event(tampered)
        tampered = deepcopy(split)
        tampered['context_after']['open_ports'][0]['external_id'] = 'forged-external-block'
        with self.assertRaises(ValueError):
            b.validate_event(tampered)
        saved = deepcopy(b.descriptors[left])
        try:
            b.descriptors[left]['snapshot']['open_ports'][0]['id'] = 'forged-port'
            with self.assertRaisesRegex(ValueError, 'token does not match'):
                b.validate_event(split)
        finally:
            b.descriptors[left] = saved

    def test_distinct_polymer_radicals_form_one_real_crosslink(self):
        first, _ = radical_chain()
        second, _ = radical_chain(set(first.graph) | first.reserved_maps)
        b = bridge()
        pair = (b.initial(first), b.initial(second))
        join = None
        for _ in range(8):
            candidates = b.candidates(pair)
            join = next((e for e in candidates if e['family'] == 'radical recombination'
                         and len(e['product_tokens']) == 1 and e['product_tokens'][0].startswith('C|')), None)
            if join:
                break
            expansion = next(e for e in candidates if e['event_kind'] == 'context_expansion')
            pair = tuple(t for t in pair if t != expansion['reactant_tokens'][0]) + tuple(expansion['product_tokens'])
        self.assertIsNotNone(join)
        self.assertEqual(len({x['namespace'] for x in join['context_merge_aliases']}), 2)
        self.assertEqual(b.inventory(pair), b.inventory(join['product_tokens']))
        self.assertTrue(b.validate_event(json.loads(json.dumps(join)))['valid'])
        joined = join['product_tokens'][0]
        self.assertEqual(len(b.context(joined).components()), 1)
        for alias in join['context_merge_aliases']:
            port = next(p for p in b.context(joined).open_ports.values()
                        if p['id'].startswith(alias['namespace'] + '::'))
            grown = grow(b, joined, port['id'])
            self.assertTrue(b.validate_event(json.loads(json.dumps(grown)))['valid'])

    def test_actual_hydronium_transfers_mapped_proton_to_polyester(self):
        acid = assign_global_maps(['[OH3+]'])[0]
        b = bridge()
        acid_token = b.initial(acid)
        reserved = {k[2] for k in b.inventory((acid_token,))}
        polymer = b.initial(context_from_repeat_smiles('[*:1]OC(=O)CC[*:2]', minimum_repeats=3,
                                                       atom_budget=180, reserved_maps=reserved))
        events = b.candidates((polymer, acid_token))
        transfer = next(e for e in events if e['family'] == 'proton transfer'
                        and any(t.startswith('C|') and sum(a['attrs'].get('formal_charge', 0)
                            for a in b.context(t).snapshot()['nodes']) == 1 for t in e['product_tokens']))
        self.assertEqual(b.inventory((polymer, acid_token)), b.inventory(transfer['product_tokens']))
        self.assertIsNone(transfer['energy']['dH_state_aware_kJ_mol'])
        self.assertTrue(b.validate_event(json.loads(json.dumps(transfer)))['valid'])

    def test_photo_states_cleavage_and_charge_redraw_reverse(self):
        b = bridge()
        source = b.initial(context_from_repeat_smiles('[*:1]O[C+]([O-])CC[*:2]', minimum_repeats=3,
                                                       atom_budget=180))
        self.assertTrue(b.context(source).metadata.get('initial_pairing_normalizations'))
        absorption = next(e for e in b.excitation(source) if e.get('photons'))
        self.assertEqual(absorption['photons'], 1)
        self.assertIsNone(absorption['energy']['dH_state_aware_kJ_mol'])
        self.assertTrue(b.validate_event(json.loads(json.dumps(absorption)))['valid'])
        excited = absorption['product_tokens'][0]
        self.assertEqual(b.excitation(excited), [])
        channels = b.state_channels((excited,))
        deactivation = next(e for e in channels if e['family'] == 'conditional electronic deactivation')
        self.assertFalse(deactivation.get('resonance_charge_edits'))
        self.assertTrue(b.validate_event(json.loads(json.dumps(deactivation)))['valid'])
        self.assertEqual(b.fingerprint(source), b.fingerprint(deactivation['product_tokens'][0]))
        alpha = next(e for e in b.candidates((excited,)) if e['family'] == 'excited carbonyl alpha cleavage')
        self.assertEqual(alpha['photons'], 0)
        self.assertTrue(b.validate_event(json.loads(json.dumps(alpha)))['valid'])
        self.assertEqual(alpha['product_state_policy'], 'ordinary_products_spin_unresolved')
        self.assertEqual(b.state_channels(alpha['product_tokens']), [])
        for item in alpha['product_tokens']:
            self.assertIn(b.descriptor(item)['kind'], ('ordinary_polymer', 'ordinary_graph'))
            self.assertEqual(b.excitation(item), [])

    def test_context_alkene_photo_records_invalidated_ez_and_rejects_omission(self):
        b = bridge()
        source = b.initial(context_from_repeat_smiles('[*:1]CC/C=C/CC[*:2]', minimum_repeats=3,
                                                       atom_budget=180))
        absorption = next(e for e in b.excitation(source) if e.get('photons')
                          and e.get('stereo_bond_edits'))
        self.assertTrue(absorption['stereo_direction_edits'])
        self.assertTrue(b.validate_event(json.loads(json.dumps(absorption)))['valid'])
        excited = absorption['product_tokens'][0]
        relaxation = next(e for e in b.state_channels((excited,))
                          if e['family'] == 'conditional electronic deactivation')
        self.assertTrue(b.validate_event(json.loads(json.dumps(relaxation)))['valid'])
        relaxed = b.graph(relaxation['product_tokens'][0])
        site = set(absorption['site_maps'])
        stereos = [(set((bond.GetBeginAtom().GetAtomMapNum(), bond.GetEndAtom().GetAtomMapNum())),
                    bond.GetStereo()) for bond in relaxed.GetBonds()]
        self.assertFalse(any(pair == site and stereo != Chem.BondStereo.STEREONONE
                             for pair, stereo in stereos))
        self.assertTrue(any(pair != site and stereo != Chem.BondStereo.STEREONONE
                            for pair, stereo in stereos))
        for field in ('stereo_bond_edits', 'stereo_direction_edits'):
            tampered = json.loads(json.dumps(absorption))
            tampered.pop(field)
            with self.assertRaises(ValueError):
                b.validate_event(tampered)

    def test_excited_polymer_reacts_with_labeled_alcohol_and_alkene(self):
        b = bridge()
        donor = b.initial('[2H]OC')
        alkene = b.initial('C=C')
        feed_maps = {k[2] for k in b.inventory((donor, alkene))}
        polymer = b.initial(context_from_repeat_smiles('[*:1]OC(=O)CC[*:2]', minimum_repeats=3,
                                                       reserved_maps=feed_maps))
        absorption = next(e for e in b.excitation(polymer) if e.get('photons'))
        excited = absorption['product_tokens'][0]
        self.assertEqual(absorption['photons'], 1)
        self.assertFalse(b.excitation(excited))
        donor_maps = {k[2] for k in b.inventory((donor,))}
        isotope_map = next(k[2] for k in b.inventory((donor,)) if k[0] == 'H' and k[1] == 2)
        candidates = b.candidates((excited, donor))
        hat = next(e for e in candidates if e['family'] == 'H atom abstraction' and
                   any(isotope_map in [e['source_atom_maps'][i] for i in x['atoms']]
                       for x in e['physical_edits']))
        additions = b.candidates((excited, alkene))
        addition = next(e for e in additions if e['family'] == 'radical addition to pi bond')
        for event, partner_maps in ((hat, donor_maps), (addition, {k[2] for k in b.inventory((alkene,))})):
            changed = {event['source_atom_maps'][i] for edit in event['physical_edits'] for i in edit['atoms']}
            self.assertTrue(changed & partner_maps)
            self.assertTrue(changed & {k[2] for k in b.inventory((excited,))})
            self.assertEqual(event['photons'], 0)
            self.assertTrue(event['source_excitation_consumed'])
            self.assertEqual(b.inventory(event['reactant_tokens']), b.inventory(event['product_tokens']))
            self.assertTrue(b.validate_event(json.loads(json.dumps(event)))['valid'])
            for separate in b.state_channels(event['product_tokens']):
                self.assertTrue(b.validate_event(json.loads(json.dumps(separate)))['valid'])

    def test_neutral_co_oxygen_transfer_is_not_suppressed_as_ionic(self):
        b = ContextEventBridge(UnifiedReactionNetwork(limit=128, atom_limit=200,
                                policy='neutral_only', enable_ionic=False))
        carbon_monoxide = b.initial('[C-]#[O+]')
        reserved = {k[2] for k in b.inventory((carbon_monoxide,))}
        # One local peroxy defect on a closed-shell repeating chain; the
        # continuation template must not copy a radical into every unit.
        context = context_from_repeat_smiles('[*:1]CC(OO)CC[*:2]', minimum_repeats=1,
                                             reserved_maps=reserved)
        for terminal, atom in context.graph.nodes(data=True):
            neighbors = list(context.graph.neighbors(terminal))
            if (atom['element'] == 'O' and
                    any(context.graph.nodes[n]['element'] == 'O' for n in neighbors) and
                    any(context.graph.nodes[n]['element'] == 'H' for n in neighbors)):
                hydrogen = next(n for n in neighbors if context.graph.nodes[n]['element'] == 'H')
                break
        else:
            self.fail('Hydroperoxide terminal O-H fixture is missing')
        context.graph.remove_node(hydrogen)
        context.active.discard(hydrogen)
        for mapping in context.instances.values():
            for key, value in list(mapping.items()):
                if value == hydrogen:
                    del mapping[key]
        context.graph.nodes[terminal]['radical_electrons'] = 1
        peroxy = b.initial(context)
        events = b.candidates((peroxy, carbon_monoxide))
        self.assertFalse(any(e['family'] == 'CO peroxide oxygen transfer' for e in events))
        event = next(e for e in events if e.get('rule_id') == 'radical.CO_peroxy_addition')
        self.assertFalse(event['requires_ionic'])
        self.assertEqual(event['charge_edit_semantics'], 'neutral_CO_Lewis_reencoding')
        self.assertEqual(b.inventory(event['reactant_tokens']), b.inventory(event['product_tokens']))
        self.assertTrue(b.validate_event(json.loads(json.dumps(event)))['valid'])

        expansion = next(e for e in b.candidates(event['product_tokens'])
                         if e.get('event_kind') == 'context_expansion')
        self.assertEqual(expansion['rule_id'], 'polymer.materialize_real_continuation')
        expanded_check = b.validate_event(json.loads(json.dumps(expansion)))
        self.assertTrue(expanded_check['valid'])
        for field in ('provider_replay', 'old_atoms_retained', 'mapped_provenance'):
            self.assertTrue(expanded_check[field])
        def product_mol(token):
            graph = b.graph(token)
            return Chem.MolFromSmiles(graph) if isinstance(graph, str) else graph
        second = next(e for e in b.candidates(expansion['product_tokens'])
                      if e.get('rule_id') == 'radical.beta_scission' and any(
                          product_mol(t).GetNumAtoms() == 3 and
                          {a.GetSymbol() for a in product_mol(t).GetAtoms()} == {'C', 'O'}
                          for t in e['product_tokens']))
        self.assertIsNot(second.get('requires_ionic'), True)
        self.assertEqual(b.inventory(second['reactant_tokens']), b.inventory(second['product_tokens']))
        self.assertTrue(b.validate_event(json.loads(json.dumps(second)))['valid'])
        co2 = next(product_mol(t) for t in second['product_tokens']
                   if product_mol(t).GetNumAtoms() == 3 and
                   {a.GetSymbol() for a in product_mol(t).GetAtoms()} == {'C', 'O'})
        self.assertIn(terminal, [a.GetAtomMapNum() for a in co2.GetAtoms()])

    def test_radical_resonance_is_single_context_state(self):
        b = bridge()
        token = b.initial(context_from_repeat_smiles('[*:1]C[CH]C(=O)C[*:2]', minimum_repeats=1))
        source = b.graph(token)
        old_radicals = {a.GetAtomMapNum() for a in source.GetAtoms() if a.GetNumRadicalElectrons()}
        forms = context_resonance_forms(source, list(b.context(token).open_ports.values()))
        alternate = next(m for m in forms['forms'] if
                         {a.GetAtomMapNum() for a in m.GetAtoms() if a.GetNumRadicalElectrons()} != old_radicals)
        other = b.initial(b._result_context(token, source, alternate, (token,)))
        self.assertEqual(b.fingerprint(token), b.fingerprint(other))
        self.assertEqual(b.excitation(token), [])

    def test_remote_radical_on_same_hidden_network_forbids_absorption(self):
        import networkx as nx
        mol = Chem.AddHs(Chem.MolFromSmiles('CCCCCC=O.C'))
        for mapping, atom in enumerate(mol.GetAtoms(), 1):
            atom.SetAtomMapNum(mapping)
        graph = graph_from_mol(mol)
        chain_anchor = mol.GetAtomWithIdx(0).GetAtomMapNum()
        methane = next(a for a in mol.GetAtoms() if a.GetSymbol() == 'C' and
                       sum(n.GetSymbol() == 'H' for n in a.GetNeighbors()) == 4)
        radical_anchor = methane.GetAtomMapNum()
        remove = [next(n.GetAtomMapNum() for n in mol.GetAtomWithIdx(0).GetNeighbors()
                       if n.GetSymbol() == 'H')]
        remove += [n.GetAtomMapNum() for n in methane.GetNeighbors() if n.GetSymbol() == 'H'][:2]
        graph.remove_nodes_from(remove)
        graph.nodes[radical_anchor]['radical_electrons'] = 1
        hidden = nx.Graph()
        hidden.add_node('a', element='O', formal_charge=0, radical_electrons=0)
        hidden.add_node('b', element='O', formal_charge=0, radical_electrons=0)
        hidden.add_edge('a', 'b', order=1)
        provider = StaticBlockProvider({'shared': {'graph': hidden,
            'connections': {'left': 'a', 'right': 'b'}}})
        ports = [{'id': 'left', 'anchor_map': chain_anchor, 'external_id': 'shared', 'bond_order': 1},
                 {'id': 'right', 'anchor_map': radical_anchor, 'external_id': 'shared', 'bond_order': 1}]
        state = PolymerContext(graph, set(graph), open_ports=ports, provider=provider, atom_budget=120)
        b = bridge()
        token = b.initial(state)
        self.assertFalse(any(e.get('photons') for e in b.excitation(token)))

    def test_neutral_and_polar_carbonyl_are_same_context_identity(self):
        b = bridge()
        token = b.initial(context_from_repeat_smiles('[*:1]OC(=O)CC[*:2]', minimum_repeats=3))
        polar = b.context(token)
        carbon, oxygen = next((a, c) for a, c, data in polar.graph.edges(data=True)
                              if data['order'] == 2 and
                              {polar.graph.nodes[a]['element'], polar.graph.nodes[c]['element']} == {'C', 'O'})
        if polar.graph.nodes[carbon]['element'] == 'O':
            carbon, oxygen = oxygen, carbon
        polar.graph[carbon][oxygen]['order'] = 1
        polar.graph.nodes[carbon]['formal_charge'] = 1
        polar.graph.nodes[oxygen]['formal_charge'] = -1
        alternative = b.initial(polar)
        self.assertEqual(b.fingerprint(token), b.fingerprint(alternative))
        forms = context_resonance_forms(b.graph(alternative), list(polar.open_ports.values()))
        self.assertFalse(forms['truncated'])

    def test_proposal_limit_is_early_fair_and_traceable(self):
        b = ContextEventBridge(UnifiedReactionNetwork(limit=2, atom_limit=200))
        token = b.initial(context_from_repeat_smiles('[*:1]OC(=O)CC[*:2]', minimum_repeats=3))
        events = b.candidates((token,))
        self.assertLessEqual(len(events), 2)
        trace = b.generation_trace[-1]
        self.assertGreater(trace['proposals_raw'], trace['kept'])
        self.assertTrue(trace['proposals_not_attempted_by_family'])
        self.assertEqual(sum(trace['proposals_eligible_by_family'].values()),
                         sum(trace['proposals_attempted_by_family'].values()) +
                         sum(trace['proposals_not_attempted_by_family'].values()))
        self.assertTrue(any(x['status'] == 'local_proposal_limit' and not x['proposals_persisted']
                            for x in b.deferred))

    def test_singlet_oxygen_chemistry_requires_explicit_term(self):
        b = bridge(allow_thermal=False)
        ctx = context_from_repeat_smiles('[*:1]CC=CC[*:2]', minimum_repeats=3, atom_budget=180)
        ctx.active = set(ctx.graph)
        polymer = b.initial(ctx)
        graph = assign_global_maps(['O=O'], reserved_maps=set(ctx.graph))[0]
        singlet = b.initial(graph, oxygen_term='a1Delta_g')
        events = b.candidates((polymer, singlet))
        event = next(e for e in events if e['family'] == 'singlet O2 ene hydroperoxide candidate')
        self.assertEqual(event['oxygen_required_term'], 'a1Delta_g')
        self.assertTrue(b.validate_event(json.loads(json.dumps(event)))['valid'])
        triplet = b.network.ordinary(graph, oxygen_term='X3Sigma_g-')
        unknown = b.network.ordinary(graph, oxygen_term='unknown')
        for oxygen in (triplet, unknown):
            self.assertFalse(any(e['family'].startswith('singlet O2') for e in b.candidates((polymer, oxygen))))

    def test_search_checkpoint_and_independent_result_replay(self):
        from mechanism_search import run_job, resume_job
        from mechanism_io import verify_result
        job = {'mode': 'network', 'polymer': {'repeat_smiles': '[*:1]CC[*:2]',
                     'minimum_repeats': 3, 'atom_budget': 100}, 'reactants': ['O'],
               'search': {'depth': 1, 'budget': 2, 'beam': 4, 'local': 6, 'atom_limit': 100}}
        continuous = run_job(job)
        self.assertGreater(len(continuous['network']['events']), 0)
        self.assertEqual(verify_result(json.loads(json.dumps(continuous)))['status'], 'passed')
        cut = run_job(job, stop_after_combinations=1)
        self.assertEqual(cut['stop_reason'], 'combination_slice')
        resumed = resume_job(json.loads(json.dumps(cut['checkpoint'])))
        for key in ('species', 'events', 'mixtures', 'transitions'):
            self.assertEqual(json.loads(json.dumps(resumed['network'][key])),
                             json.loads(json.dumps(continuous['network'][key])))
        self.assertEqual(verify_result(json.loads(json.dumps(resumed)))['status'], 'passed')


if __name__ == '__main__':
    unittest.main(verbosity=2)
