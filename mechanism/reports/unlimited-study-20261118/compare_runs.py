"""Compare the two studies' executed inputs and returned candidate order."""
import argparse
import csv
import gzip
import json
from pathlib import Path


def read(path):
    if path.suffix == ".gz":
        with gzip.open(path, "rt", encoding="utf-8") as source:
            return json.load(source)
    return json.loads(path.read_text(encoding="utf-8"))


def publication(study):
    cases = {}
    for table, folder in (("regression/exports.json", "regression/publication"),
                          ("additional_exports.json", "additional_publication")):
        for row in read(study / table):
            directory = study / folder
            if folder == "additional_publication":
                directory = directory / row["suite"]
            key = (row["suite"], row["id"])
            if key in cases:
                raise ValueError(f"Duplicate case: {key}")
            cases[key] = directory / (row["id"] + ".result.json.gz"), row
    return cases


def compare(old, new):
    a = {**old["job"], "search": old["job"]["search"].copy()}
    b = {**new["job"], "search": new["job"]["search"].copy()}
    old_seconds = a["search"].pop("time_budget_seconds")
    new_seconds = b["search"].pop("time_budget_seconds")
    if old_seconds != 120 or new_seconds is not None:
        raise ValueError("Expected a 120-second search and an unlimited search")
    if a != b or old["input_ledger"] != new["input_ledger"] or old["initial_tokens"] != new["initial_tokens"]:
        raise ValueError("Another search input or the initial material inventory changed")
    if old["source_sha256"] != new["source_sha256"]:
        raise ValueError("Kernel or rule source changed")
    if new["stop_reason"] == "wall_time_budget":
        raise ValueError("The new result stopped at a time limit")

    def path_refs(result):
        refs = []
        for path in result["paths"]:
            steps = [(step["rule_id"], step["reactant_tokens"], step["product_tokens"],
                      step.get("physical_edits"), step.get("photons", 0)) for step in path["steps"]]
            refs.append((path["node_id"], path["target_token"], steps))
        return refs

    previous, current = path_refs(old), path_refs(new)
    prefix = 0
    for previous_path, current_path in zip(previous, current):
        if previous_path != current_path:
            break
        prefix += 1
    return dict(previous_stop=old["stop_reason"], current_stop=new["stop_reason"],
                previous_expanded=old["expanded"], current_expanded=new["expanded"],
                previous_count=len(previous), current_count=len(current),
                shared_leading_paths=prefix, identical_order=previous == current,
                previous_path_ids=" ".join(ref[0] for ref in previous),
                current_path_ids=" ".join(ref[0] for ref in current))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("previous", type=Path)
    parser.add_argument("current", type=Path)
    parser.add_argument("csv", type=Path)
    args = parser.parse_args()
    previous, current = publication(args.previous), publication(args.current)
    if previous.keys() != current.keys() or len(previous) != 79:
        raise ValueError("Expected the same 79 published case results")
    rows = []
    for (suite, name), (path, _) in sorted(previous.items()):
        try:
            old = read(path)
            new_path, record = current[(suite, name)]
            if record.get("status") == "runtime_error":
                if new_path.exists() or not record.get("reason") or not record.get("exit"):
                    raise ValueError("Missing error evidence or conflicting result file")
                comparison = dict(previous_stop=old["stop_reason"], previous_expanded=old["expanded"],
                                  previous_count=len(old["paths"]), previous_path_ids=" ".join(p["node_id"] for p in old["paths"]))
            else:
                comparison = compare(old, read(new_path))
        except (ValueError, KeyError, OSError) as exc:
            raise ValueError(f"{suite}/{name}: {exc}") from exc
        rows.append(dict(group=suite, case=name, outcome=record["status"], **comparison))
    args.csv.parent.mkdir(parents=True, exist_ok=True)
    with args.csv.open("w", newline="", encoding="utf-8") as target:
        writer = csv.DictWriter(target, fieldnames=list(dict.fromkeys(key for row in rows for key in row)))
        writer.writeheader()
        writer.writerows(rows)
    failures = sum(row["outcome"] == "runtime_error" for row in rows)
    print(f"Compared {len(rows) - failures} recorded job pairs; {failures} runtime errors lack a returned result.")


if __name__ == "__main__":
    main()
