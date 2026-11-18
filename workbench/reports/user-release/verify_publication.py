"""Verify the files and replay the saved paths distributed with the study."""
import gzip
import hashlib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
KERNEL = ROOT / "mechanism"
sys.path[:0] = [str(KERNEL), str(KERNEL / "validation")]
from run_typical_acceptance import setup

setup()
from disk_backend.src.mechanism_io import verify_result


def main():
    study = KERNEL / "reports/user_release_20261118/retest"
    publication = study / "regression/publication"
    receipt = json.loads((publication.parent / "publication_receipt.json").read_text(encoding="utf-8"))
    for asset in receipt["assets"]:
        payload = (publication / asset["file"]).read_bytes()
        if len(payload) != asset["bytes"] or hashlib.sha256(payload).hexdigest() != asset["sha256"]:
            raise ValueError(f"Published file differs from receipt: {asset['file']}")

    reports = (
        ("regression", publication, "regression/exports.json"),
        ("ordinary and paired", study / "additional_publication", "additional_exports.json"),
    )
    files_checked = paths_checked = 0
    for group, folder, index in reports:
        cases = json.loads((study / index).read_text(encoding="utf-8"))
        if len(cases) != (49 if group == "regression" else 30):
            raise ValueError(f"Unexpected number of cases in {index}")
        for case in cases:
            directory = folder if group == "regression" else folder / case["suite"]
            case_file = directory / (case["id"] + ".result.json.gz")
            with gzip.open(case_file, "rt", encoding="utf-8") as handle:
                result = verify_result(json.load(handle))
            if result["status"] != "passed" or result["paths_replayed"] != case["verification"]["paths_replayed"]:
                raise ValueError(f"Replay differs from receipt: {case_file.name}")
            files_checked += 1
            paths_checked += result["paths_replayed"]
    print(f"{len(receipt['assets'])} file hashes matched; {paths_checked} paths replayed in {files_checked} results.")


if __name__ == "__main__":
    main()
