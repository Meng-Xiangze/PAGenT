"""A blocked exact-site proposal is evidence about this model, not chemistry."""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'mechanism'))
from disk_backend.src.chemical_state import (ChemicalStateError, ConnectedRadicalLimit,
    electronic_limit_sink, parse_molecule, assign_global_maps, validate_molecule)
from disk_backend.src.context_event_bridge import ContextEventBridge
from disk_backend.src.polymer_context import PolymerContext, graph_from_mol
from disk_backend.src.reaction_engine import UnifiedReactionNetwork

CHAIN='[CH2:1][CH2:2][CH:3][CH2:4][CH2:86][CH3:87]'
EXPECTED=[{'atom_maps': [86, 87], 'before': 1, 'after': 0}]


class ElectronicLimitDiagnostics(unittest.TestCase):
    def exact_site(self, network, token):
        before=network.candidates((token,))  # Warm any ordinary candidates cache.
        rows=[]
        observer=electronic_limit_sink.set(rows.append)
        try:
            after=network.candidates((token,))
        finally:
            electronic_limit_sink.reset(observer)
        self.assertEqual(before,after)
        self.assertFalse(any(e.get('family')=='sigma homolysis' and
            any({e['source_atom_maps'][i] for i in edit['atoms']}=={86,87}
                for edit in e.get('physical_edits',[])) for e in after))
        pair=[row for row in rows if row['bond_changes']==EXPECTED]
        self.assertTrue(pair)
        fact=pair[0]
        self.assertEqual(fact['code'],'connected_radical_limit')
        self.assertEqual(fact['limit'],2)
        self.assertEqual(fact['family'],'sigma homolysis')
        self.assertEqual(fact['rule_id'],'radical.sigma_homolysis')
        self.assertEqual(fact['photons'],0)
        self.assertFalse(fact['consumes_oxygen'])
        self.assertEqual(sorted(c['formal_unpaired_electrons'] for c in fact['components']),[1,3])
        offender=next(c for c in fact['components'] if c['offending'])
        self.assertEqual(offender['radical_atom_maps'],[1,3,86])
        self.assertTrue(set(offender['radical_atom_maps'])<=set(offender['atom_maps']))
        self.assertIsNone(electronic_limit_sink.get())

    def test_typed_context_exact_site_keeps_rule_behavior(self):
        network=ContextEventBridge(UnifiedReactionNetwork())
        graph=graph_from_mol(parse_molecule(assign_global_maps([CHAIN])[0]))
        token=network.initial(PolymerContext(graph,set(graph),atom_budget=64))
        self.exact_site(network,token)

    def test_generic_ordinary_exact_site_survives_cache_warmup(self):
        network=UnifiedReactionNetwork()
        # A supported Br substituent selects the actual generic ordinary engine
        # instead of the separate neutral CHOCl legacy implementation.
        token=network.initial(CHAIN.replace('[CH3:87]','[CH2:87]Br'))
        self.exact_site(network,token)

    def test_direct_validation_error_preserves_message_and_value_error_contract(self):
        invalid=CHAIN.replace('[CH2:86][CH3:87]','[CH2:86].[CH3:87]')
        with self.assertRaises(ChemicalStateError) as raised:
            validate_molecule(invalid)
        result=raised.exception
        self.assertIsInstance(result,ConnectedRadicalLimit)
        self.assertEqual(str(result),'More than two formal unpaired electrons in one connected component')
        self.assertEqual(sorted(c['formal_unpaired_electrons'] for c in result.components),[1,3])


if __name__=='__main__':
    unittest.main()
