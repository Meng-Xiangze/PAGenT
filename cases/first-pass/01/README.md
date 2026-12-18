# Case 01

[All questions](../README.md) · [Operation record](record.json)

**reported** · declared target matched · 13 requests

## Original question

Consider polyethylene (PE) undergoing thermal degradation in the dark without oxygen. Propose a plausible sequence of elementary reactions that forms a carbon–carbon double bond on the polymer backbone.

## Starting pool

Submitted SMILES · `[*:1]CC[*:2]`

Mapped structures in the initial material pool

`*[CH2:1][CH2:2]*`

### Modelling assumptions

The polymer is linear, fully saturated polyethylene, with no specified end groups or additives.

No oxygen, water, solvent, initiator, or other reagent is supplied beyond the stated oxygen-free dark thermal conditions.

The requested backbone unsaturation may be a terminal alkene formed after chain scission or an internal vinylidene/vinylene unit; the endpoint only requires an internal backbone-like -CH=CH- motif between carbon substituents.

## Retained pathway

![Retained steps](path.svg)

Each row shows the participating species. The engine checked these edits against the material pool. It did not establish kinetics, chemical preference or agreement with the original question.

1. **Homolysis ↔ recombination** · Break C1–C3 · C1 unpaired e⁻ 0→1 · C3 unpaired e⁻ 0→1

2. **Radical 3-centre relay** · C3 implicit H 2→3 · C3 unpaired e⁻ 1→0 · C4 implicit H 2→1 · C4 unpaired e⁻ 0→1

3. **Radical 3-centre relay** · C4–C7 1→2 · C1 implicit H 2→3 · C1 unpaired e⁻ 1→0 · C4 unpaired e⁻ 1→0 · C7 implicit H 2→1

### Declared endpoint

- chain · `[#6][CH]=[CH][#6]`

## Computation

no new calculation

## First answer

## Proposed sequence and what was verified

Using an 8-carbon linear PE window (`[*:1]CC[*:2]` expanded three times, no added reagents) under the stated dark, oxygen-free conditions, the engine accepted three elementary steps.

1. **Backbone C–C homolysis (initiation).**\
   The C1–C3 σ bond of the chain was broken:
   \[
   \ce{C1-C3 -> C1^. + ^.C3}
   \]
   This produced two primary carbon radicals, one on each fragment. Atom edits: C1–C3 bond order 1→0; C1 and C3 each gained one unpaired electron. No charge change.

2. **Radical H-transfer / radical migration.**\
   A hydrogen on C4 was transferred to the C3 radical:
   \[
   \ce{^.C3 + H-C4 -> C3-H + ^.C4}
   \]
   C3 becomes saturated, while C4 becomes a secondary carbon radical. This is the radical 3-centre relay step; it moves the radical away from the chain end.

3. **Intermolecular β-H transfer followed by radical pairing.**\
   The C1 radical on the other fragment abstracts H from C7, which is adjacent to the C4 radical:
   \[
   \ce{C1^. + H-C7 -> C1-H + ^.C7}
   \]
   C1 is now saturated. C4 and C7 are adjacent carbon radicals, and pairing them gives the C4=C7 double bond:
   \[
   \ce{^.{C4}-C7^. -> C4=C7}
   \]
   Verified changes: C1–H formed; C7–H broken; C4–C7 bond order 1→2; unpaired electrons on C4 and C7 each 1→0.

The final alkene fragment is:

\[
\ce{C3-C4=C7-C8}
\]

with both alkene carbons bearing one hydrogen and one carbon substituent (`[#6][CH]=[CH][#6]`). The endpoint check matched atoms 3–4–7–8.

## Operation record and bookkeeping

- **Confirmed path:** 3 accepted elementary steps, 3 chain expansions, 0 supplementary supplies, 0 withdrawals.
- **Endpoint:** `[#6][CH]=[CH][#6]` matched the requested “carbon–carbon double bond on the polymer backbone.”
- **One rejected step check:** the first rearrangement decision for step 3 was rejected because the proposed π-bond formation did not also set the C4 and C7 unpaired-electron counts to zero. The same pending step was corrected and accepted; this was **not a withdrawal**.
- **Conditions:** dark, zero photons, no oxygen supplied.

## Scope and uncertainties

The engine verifies bond changes, electron bookkeeping and the declared endpoint, not the barrier. In particular, the sequence assumes thermal C–C homolysis is accessible at the degradation temperature, and step 2 is represented as an intramolecular 1,2-H transfer; alternative intermolecular H-abstraction or backbiting routes were not tested. Radical-pair spin, cage effects and the absolute barrier of the homolysis or H-transfer steps remain unverified.
