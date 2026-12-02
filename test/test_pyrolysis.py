"""Thermal cleavage without light or oxygen."""

import pytest

from support import SMOKE, assert_sane, run

@pytest.mark.parametrize("polymer", SMOKE)
def test_pyrolysis_is_plausible(polymer):
    result = run(polymer, max_photons=0, thermal=True, ionic=False, light='dark')
    assert_sane(result, max_photons=0, light='dark')
    families = {event.get("family") for event in result["network"]["events"].values()}
    assert families & {
        "sigma homolysis",
        "beta scission",
        "H atom abstraction",
        "X-Y pi addition/elimination",
        "closed-shell six-center elimination",
    }


def test_pyrolysis_repeat_matches():
    first = run("PE")
    second = run("PE")
    assert [event.get("family") for event in first["network"]["events"].values()] == [
        event.get("family") for event in second["network"]["events"].values()
    ]
