"""Textbook elementary sequences on the live rule set.

Budgets are large enough for the main path to be reached. Alkyl–oxygen
cleavage is a real competing step and is not forbidden; base and acid acyl
hydrolysis must still show addition, a tetrahedral intermediate and
elimination.
"""

import sys
from pathlib import Path

from rdkit import Chem

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "mechanism"))

from mechanism_api import verify_result
from disk_backend.src.mechanism_search import run_job
from disk_backend.src import ionic_event_rules as ionic_rules


def _job(polymer, reactants, target, conditions, search):
    return {
        "mode": "paths",
        "polymer": polymer,
        "reactants": reactants,
        "target": target,
        "constraints": {"via": [], "ordered": [], "scope": "target_dependency"},
        "conditions": conditions,
        "search": {
            "beam": 8,
            "family_cap": 24,
            "local": 32,
            "max_paths": 8,
            "time_budget_seconds": None,
            "checkpoint_every": 1000000,
            "min_photons": 0,
            "strategy": "adaptive",
            **search,
        },
    }


def _chemical(path):
    return [step for step in path["steps"] if step.get("event_kind") == "chemical_reaction"]


def _assert_verified(result):
    assert result["paths"], result.get("stop_reason")
    assert verify_result(result)["status"] == "passed"


def _mapped_events(smiles):
    molecule = Chem.AddHs(Chem.MolFromSmiles(smiles))
    for index, atom in enumerate(molecule.GetAtoms(), 1):
        atom.SetAtomMapNum(index)
    return ionic_rules.generate([
        Chem.MolToSmiles(part) for part in Chem.GetMolFrags(molecule, asMols=True)
    ])


def _breaks(event, element):
    molecule = Chem.MolFromSmiles(".".join(event["reactants"]))
    atoms = {atom.GetAtomMapNum(): atom for atom in molecule.GetAtoms()}
    for edit in event["physical_edits"]:
        if edit["before"] == 1 and edit["after"] == 0:
            pair = {atoms[number].GetSymbol() for number in edit["atom_maps"]}
            if element in pair and "C" in pair:
                return True
    return False


def _forward_eliminations(addition, events):
    """Collapse that expels a substituent other than the nucleophile just added."""
    nucleophile = {
        edit["map"] for edit in addition.get("charge_edits", [])
        if edit["before"] < edit["after"]
    }
    chosen = []
    for event in events:
        if event["family"] != "carbonyl-forming elimination":
            continue
        leaving = {
            edit["map"] for edit in event.get("charge_edits", [])
            if edit["after"] < edit["before"]
        }
        if leaving and not leaving <= nucleophile:
            chosen.append(event)
    return chosen


def test_base_acyl_substitution_covers_ester_amide_carbonate_and_urethane():
    cases = {
        "CC(=O)OC.[O-]C": ("O",),
        "CC(=O)NC.[OH-]": ("N",),
        "COC(=O)OC.[OH-]": ("O",),
        "CCNC(=O)OC.[OH-]": ("O", "N"),
    }
    for smiles, elements in cases.items():
        addition = next(event for event in _mapped_events(smiles)
                        if event["family"] == "nucleophilic carbonyl addition")
        forward = _forward_eliminations(addition, _mapped_events(".".join(addition["products"])))
        assert forward, smiles
        for element in elements:
            assert any(_breaks(event, element) for event in forward), (smiles, element)
    # A neutral hemiaminal is not a carbonyl-collapse substrate.
    assert not any(event["family"] == "carbonyl-forming elimination"
                   for event in _mapped_events("CC(O)(N)C"))


def _absorbs(path):
    return any(step.get("event_kind") == "photon_absorption" and step.get("photons", 0) > 0
               for step in path["steps"])


def test_light_question_rejects_a_photon_free_path():
    """Ethyl hydroperoxide can reach formaldehyde with or without light."""
    shared = {
        "mode": "paths",
        "reactants": [{"smiles": "CCOO", "count": 1}],
        "target": {"smiles": "C=O", "scope": "molecule"},
        "constraints": {"via": [], "ordered": [], "scope": "target_dependency"},
        "search": {"depth": 4, "budget": 12, "beam": 8, "family_cap": 16, "local": 16,
                   "atom_limit": 40, "max_paths": 4, "stop_after_paths": 2,
                   "time_budget_seconds": None, "checkpoint_every": 1000000,
                   "strategy": "adaptive"},
    }
    dark = run_job({**shared, "conditions": {"allow_thermal": True, "max_photons": 0,
                                             "enable_ionic": False, "policy": "restricted_ions"}})
    _assert_verified(dark)
    assert dark["paths"] and all(not _absorbs(path) for path in dark["paths"])
    light = run_job({**shared, "conditions": {"allow_thermal": True, "max_photons": 1,
                                              "enable_ionic": False, "policy": "restricted_ions"}})
    _assert_verified(light)
    assert light["paths"] and all(_absorbs(path) for path in light["paths"])


def test_photo_oxidation_requires_a_photon_and_consumed_oxygen():
    """Light plus O2 rejects a photon-only path; light alone does not ask for O2."""
    from disk_backend.src.mechanism_search import _photo_oxidation, normalize_job
    light = normalize_job({
        "reactants": [{"smiles": "CCOO", "count": 1}],
        "target": {"smiles": "C=O", "scope": "molecule"},
        "conditions": {"allow_thermal": True, "max_photons": 1, "enable_ionic": False},
    })
    oxidation = normalize_job({
        "reactants": [{"smiles": "CCOO", "count": 1},
                      {"smiles": "O=O", "count": 1, "role": "oxygen", "oxygen_term": "X3Sigma_g-"}],
        "target": {"smiles": "C=O", "scope": "molecule"},
        "conditions": {"allow_thermal": True, "max_photons": 1, "enable_ionic": False},
    })
    assert _photo_oxidation(light) is False
    assert _photo_oxidation(oxidation) is True
    shared = {
        "mode": "paths",
        "target": {"smiles": "C=O", "scope": "molecule"},
        "constraints": {"via": [], "ordered": [], "scope": "target_dependency"},
        "search": {"depth": 4, "budget": 12, "beam": 8, "family_cap": 16, "local": 16,
                   "atom_limit": 40, "max_paths": 4, "stop_after_paths": 1,
                   "time_budget_seconds": None, "checkpoint_every": 1000000,
                   "strategy": "adaptive"},
    }
    peroxide = run_job({**shared, "reactants": [{"smiles": "CCOO", "count": 1}],
                        "conditions": {"allow_thermal": True, "max_photons": 1,
                                       "enable_ionic": False, "policy": "restricted_ions"}})
    _assert_verified(peroxide)
    assert _absorbs(peroxide["paths"][0])
    with_oxygen = run_job({**shared, "reactants": [
        {"smiles": "CCOO", "count": 1},
        {"smiles": "O=O", "count": 1, "role": "oxygen", "oxygen_term": "X3Sigma_g-"}],
        "conditions": {"allow_thermal": True, "max_photons": 1, "enable_ionic": False,
                       "policy": "restricted_ions"}})
    if with_oxygen["paths"]:
        _assert_verified(with_oxygen)
        steps = with_oxygen["paths"][0]["steps"]
        assert _absorbs(with_oxygen["paths"][0])
        assert with_oxygen["paths"][0]["oxygen_involved"] or any(
            step.get("oxygen_required_term") or "O2" in (step.get("family") or "")
            for step in steps)


def test_stop_aborts_event_enumeration_before_the_proposal_budget():
    """A stop during candidate enumeration must not wait out the local budget."""
    from rdkit import Chem

    from search_observer import observe
    from disk_backend.src.context_event_bridge import ContextEventBridge
    from disk_backend.src.polymer_context import context_from_repeat_smiles
    from disk_backend.src.reaction_engine import UnifiedReactionNetwork

    bridge = ContextEventBridge(UnifiedReactionNetwork(
        limit=16, atom_limit=180, allow_thermal=True, enable_ionic=False))
    oxygen = bridge.initial("O=O", oxygen_term="X3Sigma_g-")
    graph = bridge.graph(oxygen)
    molecule = graph if hasattr(graph, "GetAtoms") else Chem.MolFromSmiles(graph)
    reserved = {atom.GetAtomMapNum() for atom in molecule.GetAtoms() if atom.GetAtomMapNum()}
    context = context_from_repeat_smiles(
        "[*:1][Si](C)(C)O[*:2]", minimum_repeats=3, atom_budget=180,
        reserved_maps=reserved or set(range(1, 30)))
    context.active = set(context.graph)
    polymer = bridge.initial(context)
    with observe(stop_requested=lambda: True):
        bridge.candidates((polymer, oxygen))
    trace = bridge.generation_trace[-1]
    attempted = sum(trace["proposals_attempted_by_family"].values())
    assert attempted <= 1
    assert any(item.get("status") == "cancelled" for item in bridge.deferred)
