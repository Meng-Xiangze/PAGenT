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
