"""Describe the agent's actions in the archived sessions."""
import argparse
import json
import sys
from collections import Counter, defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent


def decisions(record):
    """Yield one observation per action, counting a rollback once per step removed."""
    calls = [c for turn in record["turns"] for c in turn["calls"]]
    checked = {}
    setup_failed = endpoint_failed = False
    for c in calls:
        name, r = c["name"], c["receipt"]
        status = r.get("status")
        if name == "define_structure":
            if status == "accepted":
                yield "Pool built"
                if setup_failed:
                    yield "Pool built after error or rejection"
            else:
                setup_failed = True
        elif name == "expand_chain" and status == "accepted":
            yield "Chain expansion"
        elif name == "supplement_pool" and status == "accepted":
            yield "Supply from environment"
        elif name == "inspect" and status == "returned":
            yield "Inspect " + json.loads(c["arguments"])["what"]
        elif name == "check_steps" and status == "waiting_for_commit":
            yield "Valid proposal"
            args = json.loads(c["arguments"])
            requested = args.get("direction")
            if requested is not None and requested != r["direction"]:
                raise ValueError(f"Requested and checked directions differ at {c['id']}")
            checked[c["id"]] = r["direction"]
            if args["rule_id"].startswith(("photo.", "radiation.")):
                yield "Electronic event proposed"
                continue
            source = "Explicit" if requested is not None else "Inferred"
            yield f"{source} {r['direction']} direction"
        elif name == "check_steps" and r.get("reason_code") == "ambiguous_direction":
            yield "Direction required"
        elif name == "commit_step" and status == "accepted":
            proposal = json.loads(c["arguments"])["check_id"]
            if checked[proposal] != r["direction"]:
                raise ValueError(f"Checked and committed directions differ at {c['id']}")
            yield "Committed step"
            if not r.get("withdrawn"):
                yield "Retained step"
        elif name == "withdraw_steps" and status == "accepted":
            yield "Withdrawal action"
            if r.get("withdrawn_proposal"):
                yield "Proposal withdrawn before commit"
            for _ in r["withdrawn_steps"]:
                yield "Committed step withdrawn"
        elif name == "confirm_path":
            if status == "rejected":
                yield "Confirmation rejected"
                endpoint_failed = True
            elif status == "confirmed" and endpoint_failed:
                yield "Confirmed after rejection"
        elif name == "evidence":
            action = json.loads(c["arguments"])["action"]
            yield f"Evidence {action} ({status})"
    for _ in record["dft"]:
        yield "New numerical attempt"


def trace(root, case, manifest):
    """Reconstruct the tool feedback for a single session using the offline replayer."""
    from study import questions, read
    from verify_archive import replay

    folder = root / case
    record = read(folder / "record.json")
    question = questions()[case]
    state = replay(folder, record, question, manifest)
    print(case, question)
    for turn, response in enumerate(record["turns"], 1):
        for call in response["calls"]:
            r = call["receipt"]
            name = call["name"]
            status = r.get("status", "error")
            print(f"\n{turn:2}  {name}  {status}", "(later withdrawn)" if r.get("withdrawn") else "")
            if r.get("reason_code") or r.get("reason"):
                print("   ", r.get("reason_code") or r["reason"])
            if name == "check_steps":
                result = state["journal"][call["id"]]["result"]
                if result.get("photo"):
                    print("   ", json.dumps(result["photo"], ensure_ascii=False))
                if result.get("electron"):
                    print("   ", json.dumps(result["electron"], ensure_ascii=False))
                if result.get("direction") and not result["rule_id"].startswith(("photo.", "radiation.")):
                    requested = json.loads(call["arguments"]).get("direction", "omitted")
                    print("   ", "requested", requested, "→ checked", result["direction"])
                for fact in result.get("step_facts", ()):
                    print("   ", fact)
            elif name == "commit_step" and status == "accepted":
                print("   ", json.loads(call["arguments"])["reason"])
            elif name in {"evidence", "inspect", "withdraw_steps"}:
                print("   ", call["arguments"])
    print(f"\n{record['status']}, {len(record['path']['steps'])} retained steps")
    print(record["answer"] or record.get("unconfirmed_text") or "")


def geometry(root):
    """Count feedback once per valid proposal, using the English receipts in this cohort."""
    from verify_archive import verify

    outcomes, ids = defaultdict(Counter), defaultdict(set)

    def collect(case, record, state, exposure):
        calls = [c for turn in record["turns"] for c in turn["calls"]]
        commits = {json.loads(c["arguments"])["check_id"]: c["receipt"] for c in calls
                   if c["name"] == "commit_step" and c["receipt"].get("status") == "accepted"}
        for c in calls:
            if c["name"] != "check_steps" or c["receipt"].get("status") != "waiting_for_commit":
                continue
            result = state["journal"][c["id"]]["result"]
            if result["rule_id"].startswith(("photo.", "radiation.")):
                continue
            facts = result["step_facts"]
            if any("sampled heavy-atom min/median" in line for line in facts):
                group = "Distance returned"
            elif any(line.startswith("Reactant distances unavailable") for line in facts):
                group = "Distance unavailable"
            else:
                group = "No distance in receipt"
            if c["receipt"].get("withdrawn"):
                choice = "discarded"
            elif c["id"] not in commits:
                choice = "pending"
            elif commits[c["id"]].get("withdrawn"):
                choice = "rolled back"
            else:
                choice = "retained"
            outcomes[group][choice] += 1
            ids[group].add(case)

    verify(root, on_record=collect)
    for group, counts in outcomes.items():
        print(f"{group}: {counts.total()} proposals in {len(ids[group])} sessions, {dict(counts)}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", nargs="?", type=Path, default=HERE / "deepseek-flash-low" / "first-pass")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--geometry", action="store_true", help="replay and group automatic distance feedback")
    mode.add_argument("--trace", metavar="NN",
                      help="reconstruct the step facts and decisions for one case")
    args = parser.parse_args()
    root = args.folder.resolve()
    manifest = json.loads((root / "manifest.json").read_text(encoding="utf-8"))
    if args.trace is not None and args.trace not in manifest["files"]:
        parser.error("Unknown case number")
    if args.trace or args.geometry:
        sys.path.insert(0, str(HERE.parent / "scripts"))
        from verify_archive import use_recorded_seed
        use_recorded_seed(root)
        return trace(root, args.trace, manifest) if args.trace else geometry(root)

    counts, sessions = Counter(), defaultdict(list)
    for case in sorted(manifest["files"]):
        record = json.loads((root / case / "record.json").read_text(encoding="utf-8"))
        events = Counter(decisions(record))
        counts.update(events)
        for event in events:
            sessions[event].append(case)
    print(f"{len(manifest['files'])} sessions. Case IDs shown for groups of up to 16.")
    print(f"{'Observation':<40} {'Count':>6} {'Cases':>6}")
    for event in dict.fromkeys([*counts, "New numerical attempt"]):
        ids = sessions[event]
        example = " ".join(ids) if len(ids) <= 16 else ""
        print(f"{event:<40} {counts[event]:>6} {len(ids):>6}  {example}".rstrip())


if __name__ == "__main__":
    main()
