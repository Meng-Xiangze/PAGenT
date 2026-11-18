"""Thermal cleavage without light or oxygen."""

import pytest

from support import POLYMERS, assert_sane, run

pytestmark = pytest.mark.parametrize("polymer", sorted(POLYMERS), ids=sorted(POLYMERS))


def test_pyrolysis_is_plausible(polymer):
    result = run(polymer, max_photons=0, thermal=True, ionic=False)
    assert_sane(result, max_photons=0)
    families = {event.get("family") for event in result["network"]["events"].values()}
    assert families & {
        "sigma homolysis",
        "beta scission",
        "H atom abstraction",
        "neutral beta-HCl elimination",
        "closed-shell six-center elimination",
    }


def test_pyrolysis_repeat_matches(polymer):
    if polymer != "PE":
        pytest.skip("one repeat is enough to check the search is stable")
    first = run(polymer)
    second = run(polymer)
    assert [event.get("family") for event in first["network"]["events"].values()] == [
        event.get("family") for event in second["network"]["events"].values()
    ]
