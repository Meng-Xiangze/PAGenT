# Case 43

[All questions](../README.md) · [Operation record](record.json)

**reported** · declared target matched · 11 requests

## Original question

1,4-Polybutadiene, repeating unit –CH2–CH=CH–CH2–, is in contact with a trace of acetic acid, in the dark, under anaerobic conditions. Propose a plausible elementary pathway in which acetic acid catalyzes chain scission of the polybutadiene backbone.

## Starting pool

Submitted SMILES · `[*:1][CH2:1][CH:2]=[CH:3][CH2:4][*:2]`

Mapped structures in the initial material pool

`*[CH2:1][CH:2]=[CH:3][CH2:4]*`

### Modelling assumptions

The 1,4-polybutadiene is modeled as an ideal linear all-1,4 chain; the reactive junction is the C-C bond joining terminal CH2 groups of adjacent repeat units.

Trace acetic acid is treated as a proton-transfer catalyst that is regenerated; no O2, water, or photochemical excitation is supplied.

## Retained pathway

![Retained steps](path.svg)

Each row shows the participating species. The engine checked these edits against the material pool. It did not establish kinetics, chemical preference or agreement with the original question.

1. **Closed-shell 3-centre relay** · C2–C3 2→1 · Form C2–H13 · Break O12–H13 · C3 charge 0→1 · O12 charge 0→-1

2. **Closed-shell 3-centre relay** · C3–C4 1→2 · Break C4–C8 · C3 charge 1→0 · C8 charge 0→1

3. **Closed-shell 3-centre relay** · C5–C6 2→1 · C5–C8 1→2 · C6–C7 1→2 · Form O12–H14 · C7 implicit H 2→1 · C8 charge 1→0 · O12 charge -1→0

### Declared endpoint

- cleaved · `[CH2:4][CH2:1]`

## Computation

no new calculation

## First answer

A closed-shell, ionic β-scission pathway was built and verified by the engine. The written window was first expanded so that the inter-repeat junction C4–C8 was explicit:\
C1–C2=C3–C4–C8–C5=C6–C7, together with one molecule of acetic acid.

**Mechanism (atoms are the engine’s expanded-chain numbers)**

1. **Reversible protonation of the double bond by acetic acid.**\
   Acetic acid O12–H13 transfers H13 to C2; the C2=C3 π bond becomes a single bond and the positive charge appears at C3, leaving acetate O12⁻.\
   Engine changes: C2–H13 formed, O12–H13 broken, C2–C3 2→1, C3 +1, O12 −1.

2. **β-Scission of the backbone junction.**\
   The C3 carbocation accepts the electron pair of the adjacent C4–C8 bond: C3–C4 becomes a double bond and the C4–C8 junction is broken, moving the cation to C8. This is the chain-scission step; the two backbone fragments separate. The left fragment ends in C3=C4, while the right fragment is the allylic cation C8⁺–C5=C6–C7.\
   Engine changes: C3–C4 1→2, C4–C8 1→0, C3 +1→0, C8 0→+1.

3. **Deprotonation/regeneration of acetic acid.**\
   Acetate O12⁻ removes a hydrogen from C7. The resulting electron shift gives C8=C5–C6=C7, a neutral conjugated diene end on the right fragment, and restores the acetic acid O12–H. Thus the acid is not consumed overall.\
   Engine changes: C5–C6 2→1, C5–C8 1→2, C6–C7 1→2, O12–H formed, C8 +1→0, O12 −1→0.

**Verification:** `confirm_path` confirmed the declared cleavage, matching the loss of bond C4–C8 between adjacent repeat units. Operation counts: 3 accepted elementary steps, 1 chain expansion, 1 supply addition (acetic acid), 0 withdrawals and 0 rejected step checks. No photons, oxygen, or radical intermediates were used, consistent with dark anaerobic conditions.

**Important qualification:** the engine verified connectivity, charge/electron bookkeeping and the declared bond cleavage, not energetics. Acetic acid is a weak acid and protonation of an isolated 1,4-polybutadiene double bond in a low-polarity medium is thermodynamically unfavorable, so the first step would have a very small equilibrium concentration and may be kinetically negligible. No barrier was calculated, and competing acetate addition, double-bond migration, or side reactions were not excluded. The route is therefore a mechanistically consistent ionic hypothesis rather than proof of a fast catalytic scission under the stated conditions.
