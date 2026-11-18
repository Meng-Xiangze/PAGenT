"""Verify the files and replay the saved paths distributed with the study."""
import argparse
from collections import Counter
import gzip
import hashlib
import json
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
KERNEL = ROOT / "mechanism"
sys.path[:0] = [str(KERNEL), str(KERNEL / "validation")]
from run_typical_acceptance import setup

setup()
from disk_backend.src.mechanism_io import verify_result


def check_archive_receipt(publication):
    receipt = json.loads((publication.parent / "publication_receipt.json").read_text(encoding="utf-8"))
    for asset in receipt["assets"]:
        payload = (publication / asset["file"]).read_bytes()
        if len(payload) != asset["bytes"] or hashlib.sha256(payload).hexdigest() != asset["sha256"]:
            raise ValueError(f"Published file differs from receipt: {asset['file']}")
    return len(receipt["assets"])


def check_handoff(study, directory, case, result):
    with gzip.open(directory / (case["id"] + ".qm.json.gz"), "rt", encoding="utf-8") as handle:
        qm = json.load(handle)
    if (qm["source_sha256"] != result["source_sha256"] or qm["source_input_sha256"] != result["input_sha256"]
            or qm["input_ledger"] != result["input_ledger"] or qm["initial_inventory"] != Counter(result["initial_tokens"])):
        raise ValueError("Input or initial inventory mismatch")
    for path, order in zip(result["paths"], qm["path_order"], strict=True):
        if (order["path_id"] != path["node_id"] or order["target_token"] != path["target_token"]
                or order["final_inventory"] != Counter(path["final_tokens"])):
            raise ValueError("Handoff path, target or final inventory mismatch")
        cursor = path["node_id"]
        for event_id, event in reversed(list(zip(order["event_ids"], path["steps"], strict=True))):
            node = result["network"]["mixtures"][cursor]
            if node["event"] != event_id or result["network"]["events"][event_id] != event:
                raise ValueError("Handoff event differs from the recorded mixture transition")
            cursor = node["parent"]
        if cursor != result["initial_mixture_id"]:
            raise ValueError("Handoff path does not trace back to its initial mixture")
    for request in qm["requests"]:
        if request["source_event"] != result["network"]["events"][request["source_event_id"]]:
            raise ValueError("Calculation handoff refers to a different event")
    expected = Counter((rank, lang) for rank in range(1, len(result["paths"]) + 1) for lang in ("zh", "en"))
    if Counter((item["rank"], item["language"]) for item in case["graphics"]) != expected:
        raise ValueError("Figure index differs from the set of returned paths")
    for item in case["graphics"]:
        figure = (study / item["file"]).resolve()
        if not figure.is_relative_to(KERNEL / "reports") or ET.parse(figure).getroot().tag != "{http://www.w3.org/2000/svg}svg":
            raise ValueError("Invalid linked SVG: " + item["file"])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--study", type=Path, help="Verify an unlimited study and its computational handoff")
    args = parser.parse_args()
    study = args.study.resolve() if args.study else KERNEL / "reports/user_release_20261118/retest"
    publication = study / "regression/publication"
    frozen = json.loads((study / "case_inputs/manifest.json").read_text(encoding="utf-8"))["cases"] if args.study else {}
    hashes_checked = 0 if args.study else check_archive_receipt(publication)

    reports = (
        ("regression", publication, "regression/exports.json"),
        ("ordinary and paired", study / "additional_publication", "additional_exports.json"),
    )
    files_checked = paths_checked = runtime_errors = 0
    for group, folder, index in reports:
        cases = json.loads((study / index).read_text(encoding="utf-8"))
        if len(cases) != (49 if group == "regression" else 30):
            raise ValueError(f"Unexpected number of cases in {index}")
        for case in cases:
            directory = folder if group == "regression" else folder / case["suite"]
            case_file = directory / (case["id"] + ".result.json.gz")
            if args.study:
                key = case["suite"] + "/" + case["id"]
                frozen_case = frozen.pop(key)
                input_file = study / "case_inputs" / (key + ".job.json")
                if hashlib.sha256(input_file.read_bytes()).hexdigest() != frozen_case["sha256"]:
                    raise ValueError(f"Frozen input hash mismatch: {key}")
                hashes_checked += 1
                if case.get("status") == "runtime_error":
                    if case_file.exists() or not case.get("exit") or not case.get("reason") or case.get("path_count") is not None:
                        raise ValueError(f"Conflicting error evidence: {key}")
                    runtime_errors += 1
                    continue
            with gzip.open(case_file, "rt", encoding="utf-8") as handle:
                result = json.load(handle)
            verification = verify_result(result)
            if verification["status"] != "passed" or verification["paths_replayed"] != case["verification"]["paths_replayed"]:
                raise ValueError(f"Replay differs from receipt: {case_file.name}")
            if args.study:
                if result["job"]["search"]["time_budget_seconds"] is not None:
                    raise ValueError(f"Wall-time limit in executed job: {key}")
                try:
                    check_handoff(study, directory, case, result)
                except (KeyError, OSError, ValueError, ET.ParseError) as exc:
                    raise ValueError(f"{key}: {exc}") from exc
            files_checked += 1
            paths_checked += verification["paths_replayed"]
    if frozen:
        raise ValueError(f"Unaccounted frozen cases: {sorted(frozen)}")
    print(f"{hashes_checked} file hashes matched; {paths_checked} paths replayed in {files_checked} results.")
    if runtime_errors:
        print(f"{runtime_errors} cases ended in recorded runtime errors and have no result to replay.")


if __name__ == "__main__":
    main()
