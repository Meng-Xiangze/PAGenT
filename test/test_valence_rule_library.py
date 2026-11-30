"""The rule list matches the active valence model."""
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "workbench"))
sys.path.insert(0, str(ROOT / "mechanism"))

from polymer_pathway_ui.rule_documentation import enrich
from polymer_pathway_ui.rules import catalog
from disk_backend.src.reaction_engine import UnifiedReactionNetwork


class ValenceRuleLibrary(unittest.TestCase):
    def test_current_photochemistry_and_historical_lookup(self):
        rows = catalog()
        families = {row.get("family") for row in rows}
        self.assertIn("carbonyl electronic excitation", families)
        self.assertIn("peroxide photodissociation", families)
        self.assertIn("disulfide photohomolysis", families)
        self.assertIn("alkene electronic excitation", families)
        self.assertIn("excited carbonyl alpha cleavage", families)
        self.assertIn("excited carbonyl beta cleavage", families)
        self.assertFalse(families & {
            "aromatic electronic excitation",
            "peroxide electronic excitation", "excited peroxide O-O cleavage",
        })
        peroxide = next(row for row in rows if row.get("family") == "peroxide photodissociation")
        self.assertEqual(peroxide["scheme"]["products"], "RO· + R′O·")
        self.assertEqual(peroxide["scheme"]["condition"]["zh"], "hν")
        self.assertEqual(len(peroxide["references"]), 3)
        for language in ("zh", "en"):
            self.assertTrue(peroxide["human"][language]["applicability"])

        old = enrich([{"rule_id": "photo.peroxide_cleavage",
                       "family": "excited peroxide O-O cleavage"}])[0]
        self.assertEqual(old["human"]["zh"]["name"], "过氧键光解")

    def test_real_absorption_events_resolve_to_their_library_entries(self):
        for smiles, expected in (
            ("COOC", "peroxide photodissociation"),
            ("CSSC", "disulfide photohomolysis"),
            ("CC(=O)C", "carbonyl electronic excitation"),
        ):
            network = UnifiedReactionNetwork(limit=128, atom_limit=100)
            token = network.initial(smiles)
            event = next(e for e in network.excitation(token) if e.get("photons"))
            documented = enrich([{"rule_id": event["rule_id"], "family": event["family"]}])[0]
            self.assertEqual(documented["documentation_id"], expected)
            self.assertTrue(documented["references"])

    def test_radical_entries_describe_the_actual_rules(self):
        rows = catalog()
        by_family = {row.get("family"): row for row in rows}
        atom = by_family["atom abstraction"]
        hydrogen = by_family["H atom abstraction"]
        homolysis = by_family["sigma homolysis"]
        self.assertEqual(atom["scheme"]["products"], "X—A + R·")
        self.assertIn("1,3", hydrogen["human"]["zh"]["applicability"])
        self.assertIn("1,5", hydrogen["human"]["en"]["applicability"])
        tautomer = by_family["1,3-hydrogen tautomerization"]
        self.assertIn("10.1021/ja00017a015", {ref.get("doi") for ref in tautomer["references"]})
        scission = by_family["beta scission"]
        self.assertIn("10.1021/ar50041a002", {ref.get("doi") for ref in scission["references"]})
        self.assertNotEqual(scission["references"][-1]["doi"], "10.1021/ar50041a002")
        self.assertIn("biradical", scission["human"]["en"]["applicability"])
        self.assertIn("enol", tautomer["human"]["en"]["applicability"])
        self.assertIn("反应焓", homolysis["human"]["zh"]["notes"])
        self.assertIn("Activation energy", homolysis["human"]["en"]["notes"])
        excited_beta = enrich([{"rule_id": "photo.local_beta_scission",
                                 "family": "beta scission"}])[0]
        self.assertEqual(excited_beta["documentation_id"], "beta scission")
        for language in ("zh", "en"):
            self.assertTrue(excited_beta["human"][language]["notes"])


if __name__ == "__main__":
    unittest.main()
