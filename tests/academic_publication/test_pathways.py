"""Chemical outcomes from PAGenT's mechanism kernel, starting from reactants."""

import json
import sys
from pathlib import Path

import pytest
from rdkit import Chem

KERNEL = Path(__file__).resolve().parents[2] / "mechanism"
sys.path.insert(0, str(KERNEL))

from mechanism_api import run_task
from disk_backend.src.chemical_state import assign_global_maps
from disk_backend.src.reaction_engine import UnifiedReactionNetwork


def example(name):
    job = json.loads((KERNEL / "examples" / name).read_text(encoding="utf-8"))
    job["search"]["time_budget_seconds"] = None
    return job


def unmapped_smiles(smiles):
    molecule = Chem.MolFromSmiles(smiles)
    for atom in molecule.GetAtoms():
        atom.SetAtomMapNum(0)
    return Chem.MolToSmiles(Chem.RemoveHs(molecule))


def test_pmma_releases_free_mma_in_the_dark():
    job = example("current_typical_sweep/pmma_dark_mma.job.json")
    assert not job["reactants"] and job["conditions"]["max_photons"] == 0
    assert not job["constraints"]["via"] and not job["constraints"]["ordered"]
    result = run_task(job)
    path = result["paths"][0]
    species = path["target_token"]
    assert species.startswith("G|") and species in path["final_tokens"]
    assert species not in result["initial_tokens"]
    assert unmapped_smiles(species[2:]) == unmapped_smiles("C=C(C)C(=O)OC")
    assert path["photons"] == 0
    reactions = [s["rule_id"] for s in path["steps"] if s["event_kind"] == "chemical_reaction"]
    assert reactions == ["radical.sigma_homolysis", "radical.beta_scission"]


@pytest.mark.parametrize(
    ("oxygen_term", "expect_ene"),
    [("a1Delta_g", True), ("X3Sigma_g-", False)],
    ids=["singlet-oxygen", "triplet-oxygen"],
)
def test_polybutadiene_ene_reaction_depends_on_oxygen_state(oxygen_term, expect_ene):
    job = example("ros_academic/pb_singlet_ene.job.json")
    job["reactants"][0]["oxygen_term"] = oxygen_term
    job["search"]["budget"] = 8
    result = run_task(job)
    events = result["network"]["events"].values()
    assert result["expanded"] > 0 and events
    rule = "singlet_oxygen.singlet_O2_ene_hydroperoxide_candidate"
    assert any(e["rule_id"] == rule for e in events) == expect_ene
    if expect_ene:
        path = result["paths"][0]
        assert path["target_token"].startswith("C|") and path["photons"] == 0
        assert any(s["rule_id"] == rule for s in path["steps"])


def test_adjacent_radicals_pair_when_a_fragment_enters_the_ordinary_state():
    network = UnifiedReactionNetwork()
    graph = assign_global_maps(["[CH2:1][O:2]"])[0]
    fragment = network.register_pending_fragment(graph)
    event, = network.state_channels((fragment,))
    product, = event["product_tokens"]
    assert unmapped_smiles(network.graph(product)) == "C=O"
    assert event["physical_edits"] == [] and event["photons"] == 0
    assert [e["after"] for e in event["electronic_representation_edits"]] == [2]
    assert network.validate_event(event)["valid"]
