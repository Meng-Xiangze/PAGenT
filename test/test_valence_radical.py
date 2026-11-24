"""Examples of the common radical rules through both real search backends."""
import sys
import unittest
from pathlib import Path

from rdkit import Chem, RDLogger

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "mechanism"))
from disk_backend.src.chemical_state import assign_global_maps, parse_molecule
from disk_backend.src.context_event_bridge import ContextEventBridge
from disk_backend.src.generic_radical_rules import generate, generate_context_specs
from disk_backend.src.polymer_context import context_from_repeat_smiles
from disk_backend.src.reaction_engine import UnifiedReactionNetwork

RDLogger.DisableLog("rdApp.error")
RDLogger.DisableLog("rdApp.warning")


def candidates(*smiles):
    network = UnifiedReactionNetwork(limit=512, atom_limit=80, enable_ionic=False)
    tokens = tuple(network.initial(value) for value in smiles)
    return network, network.candidates(tokens)


class RadicalValenceRules(unittest.TestCase):
    def test_single_bond_homolysis_has_bond_energy_not_a_barrier(self):
        network, edges = candidates("CC")
        edge = next(e for e in edges if e["family"] == "sigma homolysis")
        self.assertEqual(edge["energy"]["dH_bond_kJ_mol"], 348.0)
        self.assertIsNone(edge["activation"]["value_kJ_mol"])
        self.assertTrue(network.validate_event(edge)["valid"])
        self.assertEqual(len(edge["products"]), 2)

    def test_polymer_single_bond_uses_the_same_bond_energy(self):
        bridge = ContextEventBridge(UnifiedReactionNetwork(
            limit=128, atom_limit=150, enable_ionic=False
        ))
        token = bridge.initial(context_from_repeat_smiles(
            "[*:1]CC[*:2]", minimum_repeats=3
        ))
        activation = next(e for e in bridge.candidates((token,))
                          if e["family"] == "polymer reaction window activation")
        token = activation["product_tokens"][0]
        edge = next(e for e in bridge.candidates((token,)) if e["family"] == "sigma homolysis")
        self.assertEqual(edge["energy"]["dH_bond_kJ_mol"], 348.0)
        self.assertIsNone(edge["activation"]["value_kJ_mol"])
        self.assertTrue(bridge.validate_event(edge)["valid"])

    def test_direct_cleavage_excludes_double_and_triple_bonds(self):
        for value in ("C=C", "C#C"):
            _, edges = candidates(value)
            self.assertFalse(any(
                len(edge["physical_edits"]) == 1
                and edge["physical_edits"][0]["before"] > 1
                and edge["physical_edits"][0]["after"] < edge["physical_edits"][0]["before"]
                for edge in edges
            ))
            molecule = parse_molecule(assign_global_maps([value])[0])
            specs = generate_context_specs([molecule])
            self.assertFalse(any(
                len(spec["physical_edits"]) == 1
                and spec["physical_edits"][0]["before"] > 1
                and spec["physical_edits"][0]["after"] < spec["physical_edits"][0]["before"]
                for spec in specs
            ))

    def test_aromatic_bonds_are_not_ordinary_single_bonds(self):
        for smiles in ("c1ccccc1", "Cc1ccccc1"):
            network = UnifiedReactionNetwork(limit=512, atom_limit=80, enable_ionic=False,
                                             allow_atomic_radical_dissociation=True)
            token = network.initial(smiles)
            source = parse_molecule(network.graph(token))
            atom_by_map = {a.GetAtomMapNum(): a for a in source.GetAtoms()}
            aromatic_pairs = {
                frozenset((bond.GetBeginAtom().GetAtomMapNum(), bond.GetEndAtom().GetAtomMapNum()))
                for bond in source.GetBonds() if bond.GetIsAromatic()
            }
            edges = [e for e in network.candidates((token,)) if e["family"] == "sigma homolysis"]
            for edge in edges:
                for edit in edge["physical_edits"]:
                    changed = frozenset(edge["source_atom_maps"][i] for i in edit["atoms"])
                    self.assertNotIn(changed, aromatic_pairs)
            if smiles.startswith("C"):
                self.assertTrue(any(
                    all(atom_by_map[edge["source_atom_maps"][i]].GetSymbol() == "C"
                        for i in edge["physical_edits"][0]["atoms"])
                    for edge in edges
                ))

    def test_biradical_uses_radical_rules_without_the_thermal_switch(self):
        net = UnifiedReactionNetwork(limit=256, atom_limit=80, enable_ionic=False, allow_thermal=False)
        token = net.initial('C[C](O)CC[CH2]')
        events = net.candidates((token,))
        families = {event['family'] for event in events}
        self.assertIn('beta scission', families)
        self.assertIn('H atom abstraction', families)
        self.assertIn('radical recombination', families)
        scission = next(event for event in events if event['family'] == 'beta scission'
                        and '10.1021/ar50014a003' in event['evidence']['doi'])
        products = [Chem.MolFromSmiles(smiles) for smiles in scission['products']]
        self.assertTrue(all(sum(atom.GetNumRadicalElectrons() for atom in mol.GetAtoms()) == 0
                            for mol in products))
        self.assertTrue(any(
            bond.GetBondType() == Chem.BondType.DOUBLE
            and {bond.GetBeginAtom().GetSymbol(), bond.GetEndAtom().GetSymbol()} == {'C'}
            for mol in products for bond in mol.GetBonds()))
        self.assertTrue(any(atom.GetSymbol() == 'O' and atom.GetTotalNumHs() == 1
                            for mol in products for atom in mol.GetAtoms()))

    def test_recombination_addition_and_beta_scission(self):
        for inputs, family in (
            (("[CH3]", "[CH3]"), "radical recombination"),
            (("[CH3]", "C=C"), "radical addition to pi bond"),
            (("[CH2]CC",), "beta scission"),
        ):
            network, edges = candidates(*inputs)
            edge = next(e for e in edges if e["family"] == family)
            self.assertTrue(network.validate_event(edge)["valid"])
            if family in ("radical recombination", "radical addition to pi bond"):
                self.assertEqual(edge["activation"]["screening_class"], "low_barrier_candidate")
                self.assertIsNone(edge["activation"]["value_kJ_mol"])

    def test_halogen_transfer_and_intramolecular_hydrogen_geometry(self):
        for inputs in (("[CH3]", "CCl"), ("[CH3]", "CBr")):
            network, edges = candidates(*inputs)
            edge = next(e for e in edges if e["family"] == "atom abstraction")
            self.assertTrue(network.validate_event(edge)["valid"])

        network, edges = candidates("[CH3]", "CF")
        fluoride = next(e for e in edges if e["family"] == "atom abstraction")
        self.assertIsNone(fluoride["energy"]["dH_bond_kJ_mol"])
        self.assertIsNone(fluoride["activation"]["value_kJ_mol"])
        self.assertTrue(network.validate_event(fluoride)["valid"])

        network, edges = candidates("[O]OCCCC")
        migrations = [e for e in edges if e["family"] == "intramolecular H migration"]
        self.assertTrue(migrations)
        self.assertTrue(any(
            shift["intramolecular"] and shift["transition_cycle_size"] == 6
            for edge in migrations for shift in edge["H_transfers"]
        ))
        for edge in migrations:
            self.assertTrue(network.validate_event(edge)["valid"])

        mapped = assign_global_maps(["[O]OCCCC"])[0]
        source = parse_molecule(mapped)
        transfers = [e for e in generate([mapped]) if e["family"] == "H atom abstraction"]
        distances = []
        for edge in transfers:
            broken = next(x for x in edge["physical_edits"] if x["after"] == 0)
            formed = next(x for x in edge["physical_edits"] if x["before"] == 0)
            shared = set(broken["atoms"]) & set(formed["atoms"])
            self.assertEqual(len(shared), 1)
            donor = next(i for i in broken["atoms"] if i not in shared)
            acceptor = next(i for i in formed["atoms"] if i not in shared)
            distances.append(len(Chem.GetShortestPath(source, donor, acceptor)) - 1)
        self.assertIn(4, distances)
        self.assertTrue(any(distance < 4 for distance in distances))

    def test_enol_enumerates_ketone_tautomerization(self):
        network, edges = candidates("C=C(O)CCCCC")
        hits = [edge for edge in edges if edge["family"] == "1,3-hydrogen tautomerization"]
        self.assertTrue(hits)
        ketone = None
        for edge in hits:
            self.assertTrue(network.validate_event(edge)["valid"])
            self.assertIn("hydrogen_transfer", edge["event_operations"])
            self.assertIn("10.1021/ja00017a015", edge["evidence"]["doi"])
            orders = sorted((edit["before"], edit["after"]) for edit in edge["physical_edits"])
            self.assertIn((1, 2), orders)
            self.assertIn((2, 1), orders)
            self.assertFalse(any(edit.get("after") for edit in edge.get("radical_edits") or []))
            for product in edge["products"]:
                bare = Chem.MolFromSmiles(product)
                if bare is None:
                    continue
                for atom in bare.GetAtoms():
                    atom.SetAtomMapNum(0)
                bare = Chem.RemoveHs(bare)
                if Chem.MolToSmiles(bare) == "CCCCCC(C)=O":
                    ketone = edge
        self.assertIsNotNone(ketone)

        _, imine_edges = candidates("C=CN")
        self.assertTrue(any(edge["family"] == "1,3-hydrogen tautomerization" for edge in imine_edges))


if __name__ == "__main__":
    unittest.main()
