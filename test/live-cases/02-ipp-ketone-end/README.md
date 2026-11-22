# Case 02 — thermal oxidation of isotactic polypropylene

**Status:** target matched in a live DeepSeek run and independently replayed by the PAGenT engine. The figures preserve both original-chain cutoffs.

Prompt: Consider isotactic polypropylene heated in air, without irradiation. Propose a plausible reaction pathway in which the polymer backbone breaks and forms a ketone end group. Draw the products on both sides of the cleavage. Record the continuation boundaries explicitly in the polymer model so the drawings distinguish omitted portions of the original chain from chemical ends created by the reaction.

- Provider/model: DeepSeek `deepseek-flash`, thinking enabled, maximum reasoning effort.
- Result: one verified path, zero photons, five chemical steps, three representation or reservoir steps.
- Last chemical event: cleavage of mapped bond 6–8 and formation of mapped C6=O1000000002. The ketone-bearing product also carries the separate radical created during intramolecular H transfer. The other product carries the scission radical.
- Each cleavage product retains one declared original finite cutoff. Newly created reaction ends have no continuation mark.
- The verification certifies mapped graph, state and atom inventory replay, not an energetic barrier or unique mechanism.

`mechanism.html` is a self-contained export; `result.json.gz` is the exact mapped replay result; `verified-run.json` records the accepted tool receipts and verification for this run. The release contains no provider settings, key or raw reasoning.
