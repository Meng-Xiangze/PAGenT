"""Run the other 21 frozen live cases after a separate explicit-reactant run."""
import hashlib
import importlib.util
from pathlib import Path

ROOT=Path(__file__).resolve().parents[2]
spec=importlib.util.spec_from_file_location('pagent_live_cases',ROOT/'mechanism_agent/validation/live_acceptance.py')
cases=importlib.util.module_from_spec(spec);spec.loader.exec_module(cases)
cases.CASES={name:case for name,case in cases.CASES.items() if name!='explicit_reactants'}
original_sources=cases.source_hashes


def sources():
    result=original_sources()
    result[str(Path(__file__).resolve().relative_to(ROOT))]=hashlib.sha256(Path(__file__).read_bytes()).hexdigest()
    return result


cases.source_hashes=sources

if __name__=='__main__':raise SystemExit(cases.main())
