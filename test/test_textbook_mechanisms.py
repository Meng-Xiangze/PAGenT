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


def _acyl_elimination(path):
    """Addition, then collapse that expels a substituent other than that nucleophile."""
    steps = _chemical(path)
    for index, step in enumerate(steps):
        if step.get("family") != "nucleophilic carbonyl addition":
            continue
        nucleophile = {
            edit["map"] for edit in step.get("charge_edits", [])
            if edit["before"] < edit["after"]
        }
        for later in steps[index + 1:]:
            if later.get("family") != "tetrahedral carbonyl elimination":
                continue
            leaving = {
                edit["map"] for edit in later.get("charge_edits", [])
                if edit["after"] < edit["before"]
            }
            if leaving and not leaving <= nucleophile:
                return True
    return False


def _families(path):
    return [step.get("family") for step in _chemical(path)]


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


def test_pmma_thermal_depolymerization_is_homolysis_then_beta_scission():
    result = run_job(_job(
        {"id": "pmma", "minimum_repeats": 3, "atom_budget": 160,
         "repeat_smiles": "[*:1]CC(C)(C(=O)OC)[*:2]", "initial_active": "materialized"},
        [],
        {"smiles": "C=C(C)C(=O)OC", "scope": "molecule"},
        {"allow_thermal": True, "max_photons": 0, "enable_ionic": False, "policy": "restricted_ions"},
        {"depth": 8, "budget": 20, "atom_limit": 160, "stop_after_paths": 1},
    ))
    _assert_verified(result)
    assert _families(result["paths"][0]) == ["sigma homolysis", "beta scission"]


def test_pla_and_pet_base_hydrolysis_reach_bac2():
    cases = (
        ("[*:1]OC(C)C(=O)[*:2]", 2, 140, 48),
        ("[*:1]OCCOC(=O)c1ccc(C(=O)[*:2])cc1", 1, 180, 40),
    )
    for repeat, repeats, atoms, budget in cases:
        result = run_job(_job(
            {"id": "ester", "minimum_repeats": repeats, "atom_budget": atoms,
             "repeat_smiles": repeat, "initial_active": "materialized"},
            [{"smiles": "[OH-]", "count": 1, "role": "explicit_reagent"},
             {"smiles": "O", "count": 1, "role": "explicit_reagent"}],
            {"smarts": "[CX3](=[OX1])[O-]", "scope": "polymer_fragment"},
            {"allow_thermal": False, "max_photons": 0, "enable_ionic": True, "policy": "restricted_ions"},
            {"depth": 8, "budget": budget, "atom_limit": atoms, "stop_after_paths": 6},
        ))
        _assert_verified(result)
        assert any(_acyl_elimination(path) for path in result["paths"]), repeat


def test_pla_acid_hydrolysis_reaches_bac2():
    result = run_job(_job(
        {"id": "pla", "minimum_repeats": 2, "atom_budget": 140,
         "repeat_smiles": "[*:1]OC(C)C(=O)[*:2]", "initial_active": "materialized"},
        [{"smiles": "[OH3+]", "count": 1, "role": "explicit_reagent"},
         {"smiles": "O", "count": 1, "role": "explicit_reagent"}],
        {"smarts": "[CX3](=[OX1])[OH]", "scope": "polymer_fragment"},
        {"allow_thermal": False, "max_photons": 0, "enable_ionic": True, "policy": "restricted_ions"},
        {"depth": 10, "budget": 48, "atom_limit": 140, "stop_after_paths": 6},
    ))
    _assert_verified(result)
    assert any(_acyl_elimination(path) for path in result["paths"])


def test_polyolefin_hydroperoxide_propagation_and_peroxide_photolysis():
    for repeat in ("[*:1]CC[*:2]", "[*:1]CC(C)[*:2]"):
        result = run_job(_job(
            {"id": "polyolefin", "minimum_repeats": 2, "atom_budget": 120,
             "repeat_smiles": repeat, "initial_active": "materialized"},
            [{"smiles": "O=O", "count": 1, "role": "oxygen", "oxygen_term": "X3Sigma_g-"}],
            {"smarts": "[#6]-[O]-[O;H1]", "scope": "polymer_fragment"},
            {"allow_thermal": True, "max_photons": 0, "enable_ionic": False, "policy": "restricted_ions"},
            {"depth": 8, "budget": 40, "atom_limit": 120, "stop_after_paths": 2},
        ))
        _assert_verified(result)
        assert any(
            "triplet O2 radical capture" in _families(path) and "H atom abstraction" in _families(path)
            for path in result["paths"]
        ), repeat
    light = run_job({
        "mode": "paths",
        "reactants": [{"smiles": "CCOO", "count": 1}],
        "target": {"smiles": "C=O", "scope": "molecule"},
        "constraints": {"via": [], "ordered": [], "scope": "target_dependency"},
        "conditions": {"allow_thermal": True, "max_photons": 1, "enable_ionic": False,
                       "policy": "restricted_ions"},
        "search": {"depth": 4, "budget": 8, "beam": 6, "family_cap": 12, "local": 16,
                   "atom_limit": 40, "max_paths": 4, "stop_after_paths": 1,
                   "time_budget_seconds": None, "checkpoint_every": 1000000,
                   "min_photons": 1, "strategy": "adaptive"},
    })
    _assert_verified(light)
    assert any([step.get("family") for step in path["steps"]][:2]
               == ["peroxide photodissociation", "beta scission"]
               for path in light["paths"])


def test_pdms_acid_hydrolysis_is_siloxane_substitution():
    result = run_job(_job(
        {"id": "pdms", "minimum_repeats": 2, "atom_budget": 140,
         "repeat_smiles": "[*:1][Si](C)(C)O[*:2]", "initial_active": "materialized"},
        [{"smiles": "[OH3+]", "count": 1, "role": "explicit_reagent"},
         {"smiles": "O", "count": 1, "role": "explicit_reagent"}],
        {"smarts": "[Si]-[O;+0;H1]", "scope": "polymer_fragment"},
        {"allow_thermal": True, "max_photons": 0, "enable_ionic": True, "policy": "restricted_ions"},
        {"depth": 8, "budget": 40, "atom_limit": 140, "stop_after_paths": 2},
    ))
    _assert_verified(result)
    assert any("siloxane substitution" in family for path in result["paths"] for family in _families(path))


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
        if event["family"] != "tetrahedral carbonyl elimination":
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
    assert not any(event["family"] == "tetrahedral carbonyl elimination"
                   for event in _mapped_events("CC(O)(N)C"))


def test_pla_chain_end_lactate_smarts_is_reached_with_hydroxide():
    """The chain-end lactate query used for aqueous base hydrolysis, not only a bare carboxylate."""
    result = run_job(_job(
        {"id": "pla", "minimum_repeats": 3, "atom_budget": 180,
         "repeat_smiles": "[*:1]OC(C)C(=O)[*:2]", "initial_active": "materialized"},
        [{"smiles": "[OH-]", "count": 1, "role": "explicit_reagent"},
         {"smiles": "O", "count": 1, "role": "explicit_reagent"}],
        {"smarts": "[CH1](C)(O[#6])C(=[O])[O;H1,-1]", "scope": "polymer_fragment"},
        {"allow_thermal": False, "max_photons": 0, "enable_ionic": True, "policy": "restricted_ions"},
        {"depth": 8, "budget": 24, "atom_limit": 180, "stop_after_paths": 1,
         "beam": 8, "family_cap": 32, "local": 16},
    ))
    _assert_verified(result)
    assert result["expanded"] <= 8


def _node(photons, distance):
    return {
        "photons": photons, "photo_reactions": photons, "prephoto_steps": 0,
        "endpoint_closure_ready": False, "target_distance": distance, "endpoint_distance": 0,
        "participation": {"ionic": False, "oxygen": False}, "expansions": 0,
        "charge_separation": 0, "same_family_run": 1, "continuity": 0, "depth": 1,
        "unknown_energy": False, "root": "start", "photo_family": "none",
        "last_family": "start", "last_kind": "start", "electronic_phase": "ground",
    }


def test_closer_dark_prefix_outranks_a_distant_excitation():
    """A light question still requires a photon in the hit, but queue order follows the target."""
    from disk_backend.src.mechanism_search import _candidate_rank
    session = {"job": {"search": {"min_photons": 1}}, "nodes": {
        "near": _node(0, 0.25), "far": _node(1, 4.0)}}
    assert _candidate_rank(session, "near") < _candidate_rank(session, "far")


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
    assert any(step.get("family") == "peroxide photodissociation" for path in light["paths"]
               for step in path["steps"])
