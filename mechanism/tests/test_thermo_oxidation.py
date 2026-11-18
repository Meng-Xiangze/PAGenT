"""Thermal oxidation with ground-state oxygen and no light."""

import pytest

from support import POLYMERS, assert_sane, oxygen, run

pytestmark = pytest.mark.parametrize("polymer", sorted(POLYMERS), ids=sorted(POLYMERS))


def test_thermo_oxidation_is_plausible(polymer):
    result = run(polymer, reactants=(oxygen(),), max_photons=0, thermal=True)
    assert_sane(result, max_photons=0)
    families = {event.get("family") for event in result["network"]["events"].values()}
    assert families & {
        "triplet O2 radical capture",
        "triplet O2 H abstraction",
        "sigma homolysis",
        "H atom abstraction",
        "beta scission",
    }
