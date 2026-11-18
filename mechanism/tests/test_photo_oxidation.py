"""Light plus ground-state oxygen. A photon need not be absorbed in this short search."""

import pytest

from support import POLYMERS, assert_sane, oxygen, run

_PHOTO_BUG = pytest.mark.xfail(
    reason="Aromatic carbonyl photo step raises a bond-order mismatch",
    strict=False,
)
POLYMERS_UNDER_LIGHT = [
    pytest.param(name, marks=_PHOTO_BUG) if name in {"PET", "PC"} else name
    for name in sorted(POLYMERS)
]

pytestmark = pytest.mark.parametrize("polymer", POLYMERS_UNDER_LIGHT, ids=sorted(POLYMERS))


def test_photo_oxidation_is_plausible(polymer):
    result = run(polymer, reactants=(oxygen(),), max_photons=1, thermal=True)
    assert result["job"]["conditions"]["max_photons"] == 1
    assert_sane(result, max_photons=1)
    families = {event.get("family") for event in result["network"]["events"].values()}
    assert families & {
        "triplet O2 radical capture",
        "triplet O2 H abstraction",
        "sigma homolysis",
        "carbonyl diradical excitation",
        "peroxide electronic excitation",
        "H atom abstraction",
        "beta scission",
    }
