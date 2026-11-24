"""ROS identity, mapped elementary events and state-specific negative controls."""
import sys, unittest
from pathlib import Path
sys.path.insert(0, str((Path(__file__).resolve().parents[1] / 'mechanism')))
from rdkit import Chem, RDLogger
from disk_backend.src.reaction_engine import UnifiedReactionNetwork
from disk_backend.src.context_event_bridge import ContextEventBridge
from disk_backend.src.polymer_context import context_from_repeat_smiles
from disk_backend.src.chemical_state import validate_molecule, ChemicalStateError
from disk_backend.src.ros_state import ros_identity
RDLogger.DisableLog('rdApp.warning')


class ROSChecks(unittest.TestCase):
    def network(self):
        return UnifiedReactionNetwork(limit=128, atom_limit=180)

    def edges(self, graph, term='a1Delta_g'):
        n = self.network()
        a, b = n.initial(graph), n.initial('[18O]=[16O]', oxygen_term=term)
        return n, n.candidates((a, b))

    def test_identity(self):
        n = self.network()
        for raw, expected in [('[O-][O]', 'superoxide'), ('[O]O', 'hydroperoxyl'),
                              ('OO', 'hydrogen_peroxide'), ('CO[O]', 'organic_peroxyl'),
                              ('COO', 'organic_hydroperoxide')]:
            t = n.initial(raw)
            self.assertEqual(n.descriptor(t)['reactive_oxygen'][0]['identity'], expected)
        t = n.initial('[CH2]COO')
        self.assertEqual(n.descriptor(t)['reactive_oxygen'][0]['identity'],'organic_hydroperoxide')

    def test_superoxide_protonation(self):
        n = self.network()
        a, b = n.initial('[18O-][16O]'), n.initial('[OH3+]')
        es = [e for e in n.candidates((a,b)) if e['family'] == 'proton transfer']
        self.assertTrue(es)
        for e in es:
            n.validate_event(e)
            self.assertEqual(e['reactive_oxygen_identity'], 'superoxide')

    def test_superoxide_substitution(self):
        for raw in ('CC(=O)OCC', 'CCOC(=O)OCC'):
            n = self.network()
            es = [e for e in n.candidates((n.initial(raw),n.initial('[18O-][16O]')))
                  if e['family'] == 'nucleophilic substitution']
            self.assertTrue(es)
            for e in es:
                n.validate_event(e)
                self.assertIn('10.1021/jp2073914',e['evidence']['doi'])

    def test_ether_amide_controls(self):
        for raw in ('CCOCC','CC(=O)N(C)C'):
            n = self.network()
            es = n.candidates((n.initial(raw),n.initial('[O-][O]')))
            self.assertFalse(any(e['family']=='nucleophilic substitution' for e in es))

    def test_hydroperoxyl_is_not_superoxide(self):
        n = self.network()
        es = n.candidates((n.initial('CC(=O)OCC'),n.initial('[O]O')))
        self.assertFalse(any(e.get('reactive_oxygen_identity')=='superoxide' for e in es))

    def test_ester_evidence_is_not_attached_to_halide_substitution(self):
        n = self.network()
        es = n.candidates((n.initial('CBr'),n.initial('[O-][O]')))
        substitution = [e for e in es if e['family']=='nucleophilic substitution']
        self.assertTrue(substitution)
        self.assertFalse(any('10.1021/jp2073914' in e.get('evidence',{}).get('doi',[]) for e in substitution))

    def test_ene_and_spin_controls(self):
        n, es = self.edges('CC=CC')
        self.assertFalse(any('ene hydroperoxide' in e['family'] for e in es))
        additions = [e for e in es if e['rule_id'] == 'singlet_oxygen_perepoxide_addition']
        self.assertTrue(additions)
        for e in additions:
            n.validate_event(e)
            self.assertEqual(e['process_classification'], 'elementary_candidate')
            abstractions = [x for x in n.candidates((e['product_tokens'][0],))
                            if x['rule_id'] == 'perepoxide_allylic_hydrogen_abstraction']
            self.assertTrue(abstractions)
            for step in abstractions:
                n.validate_event(step)
        _, triplet = self.edges('CC=CC', 'X3Sigma_g-')
        self.assertFalse(any(e['rule_id'] == 'singlet_oxygen_perepoxide_addition' for e in triplet))

    def test_diene_two_steps(self):
        n, es = self.edges('C1=CC=CCC1')
        additions = [e for e in es if 'diene diradical' in e['family']]
        self.assertTrue(additions)
        closures = []
        for e in additions:
            n.validate_event(e)
            closures += [x for x in n.candidates(e['product_tokens']) if 'diradical ring closure' in x['family']]
        self.assertTrue(closures)
        for e in closures:
            n.validate_event(e)

    def test_nonconjugated_control(self):
        _, es = self.edges('CC=CCC=CC')
        self.assertFalse(any('diene diradical' in e['family'] for e in es))

    def test_persulfoxide_and_solvent(self):
        n, es = self.edges('CSC')
        es = [e for e in es if 'persulfoxide addition' in e['family']]
        self.assertTrue(es)
        for e in es:
            n.validate_event(e)
            self.assertFalse(any(x['family'] == 'persulfoxide protic solvent addition'
                                 for x in n.candidates((e['product_tokens'][0], n.initial('CO')))))
            for raw in ('O','CO'):
                transfers = [x for x in n.candidates((e['product_tokens'][0], n.initial(raw)))
                             if x['rule_id'] == 'proton_transfer_hetero']
                self.assertTrue(transfers, raw)
                for transfer in transfers:
                    n.validate_event(transfer)
                    sulfonium = next(token for token in transfer['product_tokens']
                                     if 'S' in n.graph(token))
                    anion = next(token for token in transfer['product_tokens'] if token != sulfonium)
                    additions = [x for x in n.candidates((sulfonium, anion))
                                 if x['rule_id'] == 'hydroperoxysulfonium_alkoxide_addition']
                    self.assertTrue(additions, raw)
                    for addition in additions:
                        n.validate_event(addition)
            cs = [x for x in n.candidates((e['product_tokens'][0],n.initial('CSC')))
                  if x['family']=='persulfoxide outer oxygen transfer']
            self.assertTrue(cs)
            for x in cs:
                n.validate_event(x)

    def test_charge_exception_is_local(self):
        validate_molecule('C[S+](C)O[O-]')
        for raw in ('[NH3+]CC(=O)[O-]','C[S+](C)O[O-].C[NH2+]C[O-]'):
            with self.assertRaises(ChemicalStateError):
                validate_molecule(raw)

    def test_generated_oxygen_is_not_assigned_triplet(self):
        n = self.network()
        es = n.candidates((n.initial('[O]O'),n.initial('[O]O')))
        disprop = [e for e in es if e['family'].startswith('disproportionation')]
        self.assertTrue(disprop)
        for e in disprop:
            n.validate_event(e)
            oxygen = [n.descriptor(t) for t in e['product_tokens'] if t.startswith('O|')]
            self.assertEqual([o['term'] for o in oxygen],['unknown'])

    def test_polymer_dispatch(self):
        for repeat, keyword in [('[*:1]CC=CC[*:2]','perepoxide addition'),
                                 ('[*:1]CC=CC=CC[*:2]','diene diradical'),
                                 ('[*:1]CCSCC[*:2]','persulfoxide addition')]:
            b = ContextEventBridge(self.network())
            o = b.initial('[18O]=[16O]',oxygen_term='a1Delta_g')
            a = b.initial(context_from_repeat_smiles(repeat,minimum_repeats=1,atom_budget=180,
                reserved_maps=b.network.initial_maps))
            es = [e for e in b.candidates((a,o)) if keyword in e['family']]
            frontier = [a]
            for _ in range(2):
                if es:
                    break
                following = []
                for current in frontier:
                    for edge in b.candidates((current,o)):
                        if edge.get('event_kind') == 'context_expansion':
                            for t in edge['product_tokens']:
                                if t.startswith('C|'):
                                    following.append(t)
                                    es.extend(e for e in b.candidates((t,o)) if keyword in e['family'])
                frontier = following
            self.assertTrue(es,repeat)
            for e in es:
                b.validate_event(e)


if __name__ == '__main__':
    unittest.main(verbosity=2)
