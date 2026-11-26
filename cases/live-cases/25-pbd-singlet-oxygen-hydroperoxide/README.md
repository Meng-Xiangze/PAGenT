# Case 25: Singlet-oxygen ene reaction on a polybutadiene chain to a chain-bound allylic hydroperoxide

> Consider a polybutadiene chain reacting with singlet molecular oxygen (¹O₂). Propose a plausible elementary pathway that forms an allylic hydroperoxide on the chain.

[Final explanation and structure diagrams](mechanism.html) · [Run and verification record](verified-run.json) · [Original engine result](result.json.gz)

This is a fresh run of the PAGenT agent with DeepSeek Flash, thinking enabled and maximum reasoning, on 2026-11-25 at 15:25 Asia/Shanghai (UTC+8). The archived run is 3669678d31c9, generated on commit 3dfa791. The figures in mechanism.html were exported from the same tree (3dfa791). One English prompt, no follow-up and no human steering. The run finished in 1 minute 17 seconds (76.6 s) after 13 API calls. The model produced the final explanation in the same run, not in a separate rewrite. It submitted the mapped path with `submit_mechanism`, which the engine accepted and independently replayed.

The replayed pathway has 3 verified events, of which 2 are elementary reaction steps. The chemical steps are `singlet_oxygen_perepoxide_addition`, then `perepoxide_allylic_hydrogen_abstraction`.

1 `verify_step` proposal was rejected. A single `submit_mechanism` was accepted. `catalog`, `inspect_structure`, `search_paths`, `search_gap`, `define_explicit_context` were not used.
