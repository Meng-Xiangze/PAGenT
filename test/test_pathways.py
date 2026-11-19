"""Chemical outcomes from PAGenT's mechanism kernel, starting from reactants."""

import json
import sys
from pathlib import Path

import pytest
from rdkit import Chem

KERNEL = Path(__file__).resolve().parents[1] / "mechanism"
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


def test_mapped_free_product_matches_despite_atom_order():
    from disk_backend.src.context_event_bridge import ContextEventBridge
    from disk_backend.src.mechanism_dependency import matched_atom_sets, same_molecule
    from disk_backend.src.mechanism_search import Selector
    from disk_backend.src.polymer_context import context_from_repeat_smiles

    target = {"smiles": "O=C(O)c1ccc(C(=O)O)cc1", "scope": "molecule"}
    product = ("[c:2]1([C:3]([O:4][H:59])=[O:51])"
               "[c:5]([H:14])[c:6]([H:15])[c:20]"
               "([C:18](=[O:17])[O:19][H:7])[c:21]([H:11])[c:22]1[H:13]")
    network = UnifiedReactionNetwork(limit=16, atom_limit=180)
    token = network.initial(product)
    selector = Selector(network)
    assert selector.matches(token, target)
    assert matched_atom_sets(network, token, target)
    other = network.initial("[OH2:201]")
    assert selector.matches_new(token, target, {"reactant_tokens": [other]})
    assert not selector.matches_new(token, target, {"reactant_tokens": [token]})

    for smiles in ("O=C([O-])c1ccc(C(=O)O)cc1",
                   "O=C(O)c1cc(C(=O)O)ccc1",
                   "O=[13C](O)c1ccc(C(=O)O)cc1"):
        different = network.initial(smiles)
        assert not selector.matches(different, target)
        assert not matched_atom_sets(network, different, target)

    bridge = ContextEventBridge(UnifiedReactionNetwork(limit=16, atom_limit=180))
    context = context_from_repeat_smiles(
        "[*:1]OCCOC(=O)c1ccc(C(=O)[*:2])cc1", minimum_repeats=1, atom_budget=180)
    chain = bridge.initial(context)
    assert not Selector(bridge).matches(chain, target)
    assert not matched_atom_sets(bridge, chain, target)
    assert same_molecule("C[C+]([O-])O", "CC(=O)O")
    assert not same_molecule("F[C@H](Cl)Br", "F[C@@H](Cl)Br")
    assert not same_molecule("[CH3]", "C")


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
    job = {
        "mode": "paths",
        "reactants": [{"smiles": "O=O", "count": 1, "oxygen_term": oxygen_term, "role": "reactant"}],
        "target": {"smarts": "[C]-[O]-[O;H1]", "scope": "polymer_fragment"},
        "constraints": {"via": [], "ordered": [], "scope": "target_dependency"},
        "conditions": {"allow_thermal": True, "enable_ionic": True, "policy": "restricted_ions", "max_photons": 0},
        "polymer": {"id": "substrate", "repeat_smiles": "[*:1]CC=CC[*:2]", "minimum_repeats": 1,
                    "atom_budget": 180, "initial_active": "local"},
        "search": {"depth": 6, "budget": 8, "beam": 8, "family_cap": 32, "local": 16, "atom_limit": 180,
                   "max_paths": 3, "stop_after_paths": 1, "time_budget_seconds": None, "checkpoint_every": 1000000},
    }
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
