"""Chemical outcomes from PAGenT's mechanism kernel, starting from reactants."""

import json
import os
import signal
import sys
from pathlib import Path

import pytest
from rdkit import Chem

KERNEL = Path(__file__).resolve().parents[1] / "mechanism"
sys.path.insert(0, str(KERNEL))

from mechanism_api import run_task
from disk_backend.src.chemical_state import assign_global_maps
from disk_backend.src.reaction_engine import UnifiedReactionNetwork


def test_checkpoint_write_finishes_after_a_second_interrupt(tmp_path):
    from disk_backend.src.mechanism_search import _atomic_write
    target = tmp_path / "checkpoint.json"
    target.write_bytes(b"previous")
    def write(raw):
        os.kill(os.getpid(), signal.SIGINT)
        raw.write(b'{"complete":true}')
    with pytest.raises(KeyboardInterrupt):
        _atomic_write(target, write)
    assert target.read_bytes() == b'{"complete":true}'
    assert not (tmp_path / "checkpoint.json.tmp").exists()


def test_failed_checkpoint_write_keeps_the_previous_file(tmp_path):
    from disk_backend.src.mechanism_search import _atomic_write
    target = tmp_path / "checkpoint.json"
    target.write_bytes(b"previous")
    def write(raw):
        raw.write(b"partial")
        raise RuntimeError("disk")
    with pytest.raises(RuntimeError):
        _atomic_write(target, write)
    assert target.read_bytes() == b"previous"
    assert not (tmp_path / "checkpoint.json.tmp").exists()


def example(name):
    job = json.loads((KERNEL / "examples" / name).read_text(encoding="utf-8"))
    job["search"]["time_budget_seconds"] = None
    return job


def unmapped_smiles(smiles):
    molecule = Chem.MolFromSmiles(smiles)
    for atom in molecule.GetAtoms():
        atom.SetAtomMapNum(0)
    return Chem.MolToSmiles(Chem.RemoveHs(molecule))


def test_goal_directed_choice_is_saved_and_resumed(tmp_path):
    from disk_backend.src.mechanism_search import run_job, resume_job
    from search_observer import observe

    job = {
        "reactants": [{"smiles": "CCC"}],
        "target": {"smiles": "O=O"},
        "search": {"strategy": "goal_directed", "depth": 3, "budget": 4,
                   "beam": 4, "local": 16, "time_budget_seconds": None},
    }
    offered = []

    def choose(goal, candidates):
        assert goal["target"]["smiles"] == "O=O"
        assert goal["feed"][0]["smiles"] == "CCC"
        assert all(item["species"] and item["last_rule"] for item in candidates)
        assert all("smiles" in part for item in candidates for part in item["species"])
        offered.append(candidates)
        return [candidates[-1]["id"]]

    uninterrupted = run_job(job, branch_selector=choose)
    paused = run_job(job, branch_selector=choose, stop_after=1)
    assert paused["checkpoint"]["goal_reselection_pending"]
    resumed = resume_job(paused["checkpoint"], branch_selector=choose)
    assert offered
    assert resumed["checkpoint"]["expanded_ids"] == uninterrupted["checkpoint"]["expanded_ids"]

    checkpoint = tmp_path / "selection.json.gz"
    with pytest.raises(ValueError, match="offered candidate IDs"):
        run_job(job, checkpoint_path=checkpoint,
                branch_selector=lambda goal, candidates: ["not-an-offered-node"])
    recovered = resume_job(checkpoint, branch_selector=choose)
    assert recovered["checkpoint"]["expanded_ids"] == uninterrupted["checkpoint"]["expanded_ids"]

    stopping = [False]

    def stop_during_choice(goal, candidates):
        stopping[0] = True
        raise RuntimeError("Model call interrupted")

    with observe(stop_requested=lambda: stopping[0]):
        stopped = run_job(job, branch_selector=stop_during_choice)
    assert stopped["stop_reason"] == "user_stopped"
    continued = resume_job(stopped["checkpoint"], branch_selector=choose)
    assert continued["checkpoint"]["expanded_ids"] == uninterrupted["checkpoint"]["expanded_ids"]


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
    assert "radical.sigma_homolysis" in reactions
    assert "radical.beta_scission" in reactions
    assert reactions.index("radical.sigma_homolysis") < reactions.index("radical.beta_scission")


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
        "search": {"depth": 6, "budget": 24, "beam": 12, "family_cap": 32, "local": 16, "atom_limit": 180,
                   "max_paths": 3, "stop_after_paths": 3, "time_budget_seconds": None, "checkpoint_every": 1000000},
    }
    result = run_task(job)
    events = result["network"]["events"].values()
    assert result["expanded"] > 0 and events
    addition = "singlet_oxygen_perepoxide_addition"
    abstraction = "perepoxide_allylic_hydrogen_abstraction"
    assert not any(e["rule_id"] == "singlet_oxygen.singlet_O2_ene_hydroperoxide_candidate" for e in events)
    assert any(e["rule_id"] == addition for e in events) == expect_ene
    if expect_ene:
        matched = [path for path in result["paths"]
                   if addition in [s["rule_id"] for s in path["steps"]]
                   and abstraction in [s["rule_id"] for s in path["steps"]]]
        assert matched
        assert matched[0]["target_token"].startswith("C|") and matched[0]["photons"] == 0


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
