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
    def test_current_photochemistry_and_retired_lookup(self):
        rows = catalog()
        ids = {row.get("rule_id") for row in rows} | {row.get("documentation_id") for row in rows}
        for rid in (
            "photo.absorption.carbonyl", "photo.absorption.peroxide",
            "photo.absorption.disulfide", "photo.absorption.alkene",
            "photo.excited_carbonyl_alpha_cleavage", "photo.excited_carbonyl_beta_cleavage",
        ):
            self.assertIn(rid, ids)
        self.assertFalse(ids & {
            "aromatic electronic excitation",
            "peroxide electronic excitation", "excited peroxide O-O cleavage",
        })
        peroxide = next(row for row in rows if row.get("rule_id") == "photo.absorption.peroxide")
        self.assertEqual(peroxide["scheme"]["products"], "RO· + R′O·")
        self.assertEqual(peroxide["scheme"]["condition"]["zh"], "hν")
        self.assertNotIn("structural_edits", peroxide)

        old = enrich([{"rule_id": "photo.peroxide_cleavage",
                       "family": "excited peroxide O-O cleavage"}])[0]
        self.assertIsNone(old.get("documentation_id"))

    def test_real_absorption_events_resolve_to_their_library_entries(self):
        for smiles, expected in (
            ("COOC", "photo.absorption.peroxide"),
            ("CSSC", "photo.absorption.disulfide"),
            ("CC(=O)C", "photo.absorption.carbonyl"),
        ):
            network = UnifiedReactionNetwork(limit=128, atom_limit=100)
            token = network.initial(smiles)
            event = next(e for e in network.excitation(token) if e.get("photons"))
            documented = enrich([{"rule_id": event["rule_id"], "family": event["family"]}])[0]
            self.assertEqual(documented["documentation_id"], expected)
            self.assertTrue(documented["scheme"]["reactants"] and documented["scheme"]["products"])

    def test_radical_entries_describe_the_actual_rules(self):
        rows = catalog()
        by_id = {row.get("rule_id"): row for row in rows if row.get("rule_id")}
        atom = by_id["radical.atom_abstraction"]
        hydrogen = by_id["radical.H_atom_abstraction"]
        self.assertTrue(hydrogen["scheme"]["reactants"] and hydrogen["scheme"]["products"])
        self.assertEqual(atom["scheme"]["products"], "X—A + R·")
        sigma = by_id["radical.sigma_homolysis"]
        self.assertIn("反应焓", sigma["human"]["zh"]["notes"])
        self.assertIn("Activation energy", sigma["human"]["en"]["notes"])
        tautomer = by_id["legacy.1,3-hydrogen_tautomerization"]
        scission = by_id["radical.beta_scission"]
        self.assertIn("biradical", scission["human"]["en"]["notes"].lower())
        self.assertIn("乙烯醇", tautomer["human"]["zh"]["notes"])
        for language in ("zh", "en"):
            self.assertTrue(scission["human"][language]["notes"])
            self.assertTrue(tautomer["human"][language]["notes"])
        excited_beta = enrich([{"rule_id": "photo.local_beta_scission",
                                 "family": "beta scission"}])[0]
        self.assertEqual(excited_beta["documentation_id"], "radical.beta_scission")
        for language in ("zh", "en"):
            self.assertTrue(excited_beta["human"][language]["notes"])


if __name__ == "__main__":
    unittest.main()
