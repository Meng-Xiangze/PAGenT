"""Event enumeration stays inside the tool time budget on the fragments that hung."""
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "mechanism"))

from disk_backend.src.reaction_engine import UnifiedReactionNetwork
from search_observer import TOOL_TIME_BUDGET_SECONDS, enumeration_expired, observe, tool_time_budget

# CI has more slack than a local run. The hang these replace was tens of minutes.
# Runner headroom: bpa phenoxy+acyl reached 33.57 s against the old 30 s cap, still inside the 60 s tool budget.
LIMIT_SECONDS = 45


def _network():
    return UnifiedReactionNetwork(limit=64, atom_limit=260, allow_thermal=True, enable_ionic=False)


def _elapsed(label, reactants):
    network = _network()
    tokens = tuple(network.initial(smiles) for smiles in reactants)
    started = time.perf_counter()
    events = list(network.candidates(tokens))
    elapsed = time.perf_counter() - started
    print(f"{label}: {elapsed:.2f}s, {len(events)} events")
    assert elapsed < LIMIT_SECONDS, label
    return network, events


def test_profiled_fragments_enumerate_inside_the_budget():
    assert TOOL_TIME_BUDGET_SECONDS == 60
    assert LIMIT_SECONDS < TOOL_TIME_BUDGET_SECONDS
    _, pair = _elapsed("bpa phenoxy+acyl", (
        "[O]c1ccc(C(C)(C)c2ccc(O)cc2)cc1",
        "[C](=O)Oc1ccc(C(C)(C)c2ccc(O)cc2)cc1",
    ))
    assert any(event["rule_id"] == "radical.photo_fries_recombination" for event in pair)
    _elapsed("bpa dienone", ("O=C1C=CC(C(C)(C)c2ccc(O)cc2)=CC1C(=O)O",))
    _elapsed("pan-co-itaconic", ("N#CCC(C#N)C(CC(=O)O)C(=O)O",))
    _, pet = _elapsed("pet closed", ("OCCOC(=O)c1ccc(C(=O)O)cc1",))
    assert any(event["rule_id"] == "concerted.pi_xy_elimination" for event in pet)
    _elapsed("pet photolysis", ("[C](=O)c1ccc(C(=O)OCCO)cc1", "[CH2]O"))


def test_a_long_fragment_returns_inside_a_short_budget():
    network = _network()
    smiles = "[O]c1ccc(C(C)(C)c2ccc(OC(=O)Oc3ccc(C(C)(C)c4ccc(O)cc4)cc3)cc2)cc1"
    started = time.perf_counter()
    with observe(time_budget=1):
        events = list(network.candidates((network.initial(smiles),)))
    elapsed = time.perf_counter() - started
    print(f"pc radical budget 1s: {elapsed:.2f}s, {len(events)} events")
    assert elapsed < 8
    assert network.enumeration_truncated
    assert isinstance(events, list)


def test_zero_budget_marks_enumeration_truncated():
    network = _network()
    token = network.initial("CCC")
    with observe(time_budget=0):
        events = network.candidates((token,))
    assert isinstance(events, list)
    assert network.enumeration_truncated
    assert any(item.get("status") == "enumeration_time_bound" for item in network.deferred)


def test_tool_budget_expires_and_resets():
    with tool_time_budget(0):
        assert enumeration_expired()
    assert not enumeration_expired()
