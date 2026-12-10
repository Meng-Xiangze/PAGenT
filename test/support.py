"""Small, fixed-limit polymer searches against the live kernel.

Jobs stay in memory. Nothing here writes a report or copies source.
"""

import sys
from pathlib import Path

KERNEL = Path(__file__).resolve().parents[1] / "mechanism"
sys.path.insert(0, str(KERNEL))

from mechanism_api import run_task, verify_result

# Repeat units already used by the current rule set.
POLYMERS = {
    "PE": "[*:1]CC[*:2]",
    "PP": "[*:1]CC(C)[*:2]",
    "PMMA": "[*:1]CC(C)(C(=O)OC)[*:2]",
    "PS": "[*:1]CC(c1ccccc1)[*:2]",
    "PET": "[*:1]OCCOC(=O)c1ccc(C(=O)[*:2])cc1",
    "PBAT": "[*:1]CCCCOC(=O)CCCC(=O)O[*:2]",
    "PLA": "[*:1]OC(C)C(=O)[*:2]",
    "PC": "[*:1]Oc1ccc(C(C)(C)c2ccc(OC(=O)[*:2])cc2)cc1",
    "PA": "[*:1]NCCCCCC(=O)[*:2]",
    "PU": "[*:1]OCCNC(=O)O[*:2]",
    "PVC": "[*:1]CC(Cl)[*:2]",
    "PTFE": "[*:1]C(F)(F)C(F)(F)[*:2]",
    "PDMS": "[*:1][Si](C)(C)O[*:2]",
}

HYDROLYZABLE = ("PLA", "PA")

# One polymer per chemical class (saturated hydrocarbon, halogenated, ester, amide).
# The per-polymer matrix is a legality smoke test, not a per-material answer check.
SMOKE = ("PE", "PVC", "PLA", "PA")

BOOKKEEPING = {
    "real polymer continuation expansion",
    "polymer reaction window activation",
}

SEARCH = {
    "depth": 2,
    "budget": 6,
    "beam": 3,
    "family_cap": 6,
    "local": 4,
    "atom_limit": 120,
    "max_paths": 4,
    "stop_after_paths": 1,
    "time_budget_seconds": None,
    "checkpoint_every": 1000000,
    "min_photons": 0,
}


def job(name, *, reactants=(), max_photons=0, ionic=False, thermal=True, light=None):
    conditions = {
        "allow_thermal": thermal,
        "enable_ionic": ionic,
        "policy": "restricted_ions",
        "max_photons": max_photons,
    }
    if light is not None:
        conditions["light"] = light
    return {
        "mode": "network",
        "polymer": {
            "id": "substrate",
            "minimum_repeats": 1,
            "atom_budget": 120,
            "repeat_smiles": POLYMERS[name],
            "initial_active": "local",
        },
        "reactants": list(reactants),
        "constraints": {"via": [], "ordered": [], "scope": "target_dependency"},
        "conditions": conditions,
        "search": dict(SEARCH),
    }


def oxygen():
    return {"smiles": "O=O", "count": 1, "role": "oxygen", "oxygen_term": "X3Sigma_g-"}


def run(name, **kwargs):
    return run_task(job(name, **kwargs))


def assert_sane(result, *, max_photons, light=None):
    """Run finished, made chemistry, and kept atom inventory."""
    assert result.get("expanded", 0) >= 1
    assert result.get("stop_reason")
    events = list(result["network"]["events"].values())
    families = {event.get("family") for event in events}
    assert families - BOOKKEEPING, families
    cap = 0 if light == "dark" else (max_photons if type(max_photons) is int and max_photons > 0 else None)
    for mixture in result["network"]["mixtures"].values():
        photons = mixture.get("photons") or 0
        if cap is not None:
            assert 0 <= photons <= cap
    assert verify_result(result)["status"] == "passed"
