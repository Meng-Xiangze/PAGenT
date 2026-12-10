"""Photo-Fries coupling, dienone proton transfers, HF elimination, and ester beta cleavage."""
import json
import sys
from pathlib import Path

from rdkit import Chem

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "mechanism"))

from disk_backend.src.chemical_state import assign_global_maps, parse_molecule
from disk_backend.src.generic_radical_rules import generate as radical_generate
from disk_backend.src.reaction_engine import UnifiedReactionNetwork

ORTHO = "CC(=O)C1C=CC=CC1=O"
PARA = "CC(=O)C1C=CC(=O)C=C1"
ORTHO_PHENOL = "CC(=O)c1ccccc1O"
PARA_PHENOL = "CC(=O)c1ccc(O)cc1"


def _plain(network, token, *, keep_hydrogens=False):
    mol = parse_molecule(network.graph(token))
    for atom in mol.GetAtoms():
        atom.SetAtomMapNum(0)
    if not keep_hydrogens:
        mol = Chem.RemoveHs(mol)
    return Chem.MolToSmiles(mol)


def _products(network, event, **kwargs):
    return tuple(_plain(network, token, **kwargs) for token in event["product_tokens"])


def test_vinyl_alcohol_tautomerizes_to_acetaldehyde():
    network = UnifiedReactionNetwork(limit=80, atom_limit=200, allow_thermal=True)
    vinyl = network.candidates((network.initial("C=CO"),))
    assert any(event["family"] == "1,3-hydrogen tautomerization" and "CC=O" in _products(network, event)
               for event in vinyl)


def test_phenoxy_abstracts_hydrogen_from_methane():
    mixed = radical_generate(assign_global_maps(["[O]c1ccccc1", "C"]))
    assert any(event["family"] == "H atom abstraction" for event in mixed)


def test_excited_ester_and_carbonate_enumerate_alpha_and_beta_together():
    network = UnifiedReactionNetwork(limit=80, allow_thermal=False)
    for smiles in ("CC(=O)Oc1ccccc1", "c1ccccc1OC(=O)Oc2ccccc2"):
        parent = network.initial(smiles)
        excited = next(event["product_tokens"][0] for event in network.excitation(parent)
                       if event["rule_id"] == "photo.absorption.carbonyl")
        events = network.candidates((excited,))
        ids = {event["rule_id"] for event in events}
        assert "photo.excited_carbonyl_alpha_cleavage" in ids
        assert "photo.excited_carbonyl_beta_cleavage" in ids
        beta = [event for event in events if event["rule_id"] == "photo.excited_carbonyl_beta_cleavage"]
        assert any("[c]1ccccc1" in _products(network, event) for event in beta)
        ground = network.candidates((parent,))
        assert not [event for event in ground if "excited_carbonyl" in event["rule_id"]]
    library = json.loads((Path(__file__).resolve().parents[1]
                          / "workbench/polymer_pathway_ui/rule_library.json").read_text())
    for entry in library["entries"]:
        if entry["rule_id"] in {"photo.excited_carbonyl_alpha_cleavage", "photo.excited_carbonyl_beta_cleavage"}:
            text = json.dumps(entry["display"], ensure_ascii=False) + json.dumps(entry["model_description"], ensure_ascii=False)
            assert "favour" not in text.lower()
            assert "有利" not in text
