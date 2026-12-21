# Case 14

[All questions](../README.md) · [Operation record](record.json)

**reported** · declared target matched · 6 requests

## Original question

Poly(vinyl alcohol) is heated in the dark without oxygen. Propose a plausible elementary pathway that eliminates a water molecule from the backbone and leaves a carbon–carbon double bond in the main chain. Free water must be present at the end.

## Starting pool

Submitted SMILES · `[*:1][CH2:1][CH:2]([OH:3])[*:2]`

Mapped structures in the initial material pool

`*[CH2:1][CH:2](*)[O:3][H:4]`

### Modelling assumptions

The polymer is treated as a regular linear poly(vinyl alcohol) chain; the written repeat is one -CH2-CH(OH)- unit with open backbone continuations.

The elimination is considered at one adjacent repeat pair, and the residual chain fragments are not otherwise specified.

The thermal conditions are represented without illumination or an external oxygen supply.

## Retained pathway

![Retained steps](path.svg)

Each row shows the participating species. The engine checked these edits against the material pool. It did not establish kinetics, chemical preference or agreement with the original question.

1. **6-centre cyclic concerted** · C1–C2 1→2 · Break C2–O3 · Form O3–H6 · Break O5–H6 · Form O5–H8 · C1 implicit H 2→1

### Declared endpoint

- cleaved · `[C;H1:1][O;H1:2]`
- chain · `[C&H1]=[C&H1]`
- free · `O`

## Computation

no new calculation

## First answer

The proposed pathway is a single concerted **six-centre water-relay elimination** along the poly(vinyl alcohol) backbone. It was executed and confirmed in the pool.

**Mechanism (verified atom edits in step 1)**
- C1–C2 bond order increases **1 → 2**, generating the backbone C=C.
- C2–O3 bond breaks **1 → 0** (hydroxyl leaves the backbone carbon).
- One O–H hydrogen of the explicit relay water (H6, on O5) transfers to O3: **O3–H6 0 → 1**.
- The beta-H on C1 (H8) transfers to the relay oxygen O5: **C1–H8 1 → 0**, **O5–H8 0 → 1**.
- The result is a neutral, closed-shell polyene unit (chain atoms 1 and 2 retain their open continuations s1, s2), a free water molecule from O3 (atoms 3, 4, 6), and the regenerated carrier water (atoms 5, 7, 8).

**Why the relay instead of a direct four-centre elimination**
The medium is water and the medium can supply an explicit water molecule. A direct four-centre H/O transfer (C–H to the departing OH) would be a tight cyclic transition state. Using a regenerating water relay avoids that tight transfer and avoids any ion pair: the carrier water accepts the beta-H while donating one of its own hydrogens to the departing hydroxyl, then is regenerated. The engine step facts show a monocyclic 6-centre TS with no hypercoordination, no ring formed or opened, and neutral closed-shell Lewis structures throughout (0 → 0 unpaired electrons; sum |formal charge| 0 → 0).

**Endpoint verification**
- `confirmed: true`, `endpoint_verified: true`.
- Cleavage matched: the C(H1)–O(H1) bond [2, 3] is absent after the step.
- Chain matched: C1=C2 [1, 2] is a double bond with both carbons retaining backbone continuation.
- Free water matched: one net water species (O3, atoms [3]) is present; the carrier water is only a regenerated supply.
- Operation counts: 1 accepted step, 0 chain expansions, 1 supplied water molecule, 0 withdrawals, 0 rejected step checks.

**Unchecked requirements / uncertainty**
No local DFT saddle was computed, so no numerical barrier is claimed; the step was checked for bond and electron bookkeeping, not for a calculated activation energy. The engine does not verify excited-state accessibility or spin crossings; both are irrelevant here since the pathway is thermal, dark, and closed-shell. This is a plausible elementary pathway under the stated dark, oxygen-free thermal conditions, not a proven lowest-barrier route; alternative sequences were not tested by the engine.
