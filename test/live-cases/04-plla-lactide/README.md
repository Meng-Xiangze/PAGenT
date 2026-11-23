# Case 04: Stepwise thermal release of (S,S)-L-lactide from PLLA

> Consider a hydroxyl-terminated poly(L-lactic acid) (PLLA) chain undergoing thermal depolymerization without added reagents. Propose a plausible reaction pathway that releases a free, neutral (S,S)-L-lactide molecule. Show the structures of the released molecule and the resulting polymer chain end, including their stereochemistry. Resolve the mechanism into elementary steps rather than using an overall transformation.

[Offline mechanism diagrams](mechanism.html) · [Verified steps and atom provenance](verified-run.json) · [Original engine result](result.json.gz)

DeepSeek Flash, thinking enabled, maximum reasoning. This is the saved live run; producing the archive did not call the model again.

The engine independently replayed one pathway, with three chemical events and two nonchemical reaction-window expansions:

1. The terminal hydroxyl oxygen adds to the ester carbonyl of the second lactyl unit, giving a cyclic tetrahedral ion-pair representation.
2. The same hydroxyl proton moves to the ester leaving oxygen.
3. The tetrahedral center collapses, releasing neutral closed-shell (S,S)-L-lactide and leaving a new hydroxyl on the remaining chain.

No external reagent, oxygen or photons participate in this modeled pathway. O1 enters the lactide ring and H23 transfers to the remaining fragment's O11. Replay checks these graph and inventory changes, not the existence of stationary points or reaction barriers. The three events are separate in the saved result, not a single net reaction.
