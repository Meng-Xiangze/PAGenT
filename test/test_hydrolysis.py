"""Acid or base with water. Esters, amides, carbonates and urethanes only."""

import pytest

from support import HYDROLYZABLE, assert_sane, run

ACID = (
    {"smiles": "[OH3+]", "count": 1, "role": "explicit_reagent"},
    {"smiles": "O", "count": 1, "role": "explicit_reagent"},
)
BASE = (
    {"smiles": "[OH-]", "count": 1, "role": "explicit_reagent"},
    {"smiles": "O", "count": 1, "role": "explicit_reagent"},
)

CLEAVAGE = {
    "nucleophilic carbonyl addition",
    "carbonyl-forming elimination",
    "nucleophilic substitution",
    "proton transfer",
    "sigma homolysis",
    "closed-shell six-center elimination",
}


@pytest.mark.parametrize("polymer", HYDROLYZABLE)
@pytest.mark.parametrize("medium", ("acid", "base"))
def test_hydrolysis_is_plausible(polymer, medium):
    result = run(
        polymer,
        reactants=ACID if medium == "acid" else BASE,
        ionic=True,
        thermal=False,
        max_photons=0,
        light='dark',
    )
    assert_sane(result, max_photons=0, light='dark')
    families = {event.get("family") for event in result["network"]["events"].values()}
    assert families & CLEAVAGE
