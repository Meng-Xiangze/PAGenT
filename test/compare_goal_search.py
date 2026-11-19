"""Compare the default and model-guided search on three polymer tasks.

Run from the repository root with ``python test/compare_goal_search.py``.
The configured DeepSeek connection is used for goal-directed searches.
"""

import argparse
import json
import sys
import time
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "mechanism"))

from disk_backend.src import mechanism_search as search


REQUESTS = {
    "PET": "研究 PET 在 3 分子三重态氧、最多 2 个光子及允许热反应条件下生成游离对苯二甲酸的机理，目标形成过程中至少吸收一次光且至少一份投料氧参与化学改键。",
    "PMMA": "研究 PMMA 在无光无氧条件下热解生成游离 MMA 的机理。",
    "PLA": "研究 PLA 酸催化水解形成羧酸链端和羟基链端并完成催化剂循环，初始物料为 1 个水合氢离子和 3 个水分子。",
}


def make_job(case, strategy, budget):
    if case == "PET":
        job = {
            "mode": "paths",
            "polymer": {"id": "PET", "repeat_smiles": "[*:1]OCCOC(=O)c1ccc(C(=O)[*:2])cc1",
                        "minimum_repeats": 1, "atom_budget": 180, "initial_active": "local"},
            "reactants": [{"smiles": "O=O", "count": 3, "role": "oxidant", "oxygen_term": "X3Sigma_g-"}],
            "target": {"smiles": "O=C(O)c1ccc(C(=O)O)cc1", "scope": "molecule"},
            "constraints": {"via": [], "ordered": [], "scope": "target_dependency"},
            "conditions": {"allow_thermal": True, "max_photons": 2,
                           "enable_ionic": False, "policy": "restricted_ions"},
            "search": {"depth": 12, "beam": 8, "family_cap": 32, "local": 16,
                       "atom_limit": 180, "max_paths": 16, "min_photons": 1},
        }
    else:
        name = "pmma_dark_mma" if case == "PMMA" else "pla_acid_lactic_acid"
        job = json.loads((ROOT / "mechanism" / "examples" / "current_typical_sweep" /
                          (name + ".job.json")).read_text(encoding="utf-8"))
    job["search"].update(strategy=strategy, budget=budget, stop_after_paths=1,
                         time_budget_seconds=None, checkpoint_every=1000000)
    return job


def has_vinyl_oxygen_abstraction(path, network):
    """Recognize direct triplet oxygen abstraction from a non-aromatic alkene carbon."""
    for index in path["target_dependency"]["event_indices"]:
        event = path["steps"][index]
        if event.get("rule_id") != "radical.triplet_O2_H_abstraction":
            continue
        atoms = {atom.GetAtomMapNum(): atom for token in event["reactant_tokens"]
                 for atom in search._mol(network, token).GetAtoms()}
        maps = event["source_atom_maps"]
        for edit in event.get("physical_edits", []):
            if edit["before"] != 1 or edit["after"] != 0:
                continue
            pair = [atoms[maps[i]] for i in edit["atoms"]]
            carbon = next((atom for atom in pair if atom.GetSymbol() == "C"), None)
            hydrogen = any(atom.GetSymbol() == "H" for atom in pair)
            if carbon and hydrogen and not carbon.GetIsAromatic() and any(
                bond.GetBondTypeAsDouble() == 2 and not bond.GetIsAromatic()
                and bond.GetOtherAtom(carbon).GetSymbol() == "C" for bond in carbon.GetBonds()
            ):
                return True
    return False


def compare_one(case, strategy, budget):
    job = make_job(case, strategy, budget)
    first = []
    first_technical = []
    selections = []
    started = time.monotonic()

    def accept(path, network, session):
        eligible = case != "PET" or (
            path["target_dependency"]["photons"] >= 1 and any(
                item.get("initial_smiles") == "O=O" and item.get("participated_in_chemical_edits")
                for item in path["condition_participation"]["target_dependency"]))
        if not eligible:
            return False
        timing = {"seconds": time.monotonic() - started,
                  "completed_nodes": session["expanded"],
                  "nodes_including_current": session["expanded"] + bool(session.get("work"))}
        if not first_technical:
            first_technical.append(timing)
        eligible = case != "PET" or not has_vinyl_oxygen_abstraction(path, network)
        if eligible and not first:
            first.append(timing)
        return eligible

    options = {"include_checkpoint": False, "path_acceptor": accept}
    selector = None
    if strategy == "goal_directed":
        from polymer_mechanism_agent.goal_selector import make_branch_selector

        selector = make_branch_selector(goal_text=REQUESTS[case])

        def choose(goal, candidates):
            chosen = selector(goal, candidates)
            selections.append({"goal": goal, "candidates": candidates,
                               "selection": selector.selections[-1]})
            return chosen

        options["branch_selector"] = choose

    result = search.run_job(job, **options)
    tokens = set(result["initial_tokens"])
    for path in result["paths"]:
        tokens.update(path["final_tokens"])
        for event in path["steps"]:
            tokens.update(event["reactant_tokens"])
            tokens.update(event["product_tokens"])
    return {"case": case, "strategy": strategy, "request": REQUESTS[case], "job": job,
            "first_technical": first_technical[0] if first_technical else None,
            "first_qualified": first[0] if first else None,
            "seconds_to_result": time.monotonic() - started,
            "completed_nodes": result["expanded"], "stop_reason": result["stop_reason"],
            "mixtures": len(result["network"]["mixtures"]), "paths": result["paths"],
            "input_ledger": result["input_ledger"], "initial_tokens": result["initial_tokens"],
            "source_sha256": result["source_sha256"],
            "electronic_states": {token: result["electronic_states"][token] for token in tokens
                                  if token in result["electronic_states"]},
            "network_runtime_state": result.get("network_runtime_state"),
            "model_calls": selector.calls if selector else 0, "model_selections": selections}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--case", choices=["all", *REQUESTS], default="all")
    parser.add_argument("--strategy", choices=["both", "adaptive", "goal_directed"], default="both")
    parser.add_argument("--budget", type=int, default=120, help="maximum expanded nodes per search")
    parser.add_argument("--out", type=Path, help="optional JSON output for detailed paths and decisions")
    args = parser.parse_args()
    if args.budget < 1:
        parser.error("--budget must be positive")
    cases = REQUESTS if args.case == "all" else [args.case]
    strategies = ["adaptive", "goal_directed"] if args.strategy == "both" else [args.strategy]
    results = []
    for case in cases:
        for strategy in strategies:
            result = compare_one(case, strategy, args.budget)
            results.append(result)
            print(json.dumps({key: result[key] for key in
                  ("case", "strategy", "first_technical", "first_qualified", "seconds_to_result", "completed_nodes",
                   "stop_reason", "mixtures", "model_calls")}),
                  flush=True)
    if args.out:
        args.out.write_text(json.dumps(results, ensure_ascii=False, indent=2), encoding="utf-8")


if __name__ == "__main__":
    main()
