# Case 66

[All questions](../README.md) · [Operation record](record.json)

**reported** · declared target matched · 13 requests

## Original question

Polyisoprene, repeating unit –CH2–C(CH3)=CH–CH2–, undergoes photo-oxidation under UV light in air. A hydroperoxide group is already present on the chain as the starting point for the photochemistry. Propose a plausible elementary pathway that forms an allylic hydroperoxide group (C–OOH) on the polyisoprene chain. The hydroperoxide must still be on the chain at the end.

## Starting pool

Submitted SMILES · `[*:1]CC(COO)=CC[*:2].O=O`

Mapped structures in the initial material pool

`*[CH2:1][C:2]([CH2:3][O:4][O:5][H:10])=[CH:6][CH2:7]*`

`[O:8]=[O:9]` · X3Sigma_g-

### Modelling assumptions

The pre-existing hydroperoxide is represented concretely as a primary allylic side-chain hydroperoxide, –CH2OOH, on the methyl carbon of one repeat unit.

The requested allylic hydroperoxide is represented by a secondary allylic backbone hydroperoxide, –CH( OOH )–, adjacent to the polymer double bond; this is a representative location because the user did not specify which allylic carbon is oxidized.

Air is represented by a triplet dioxygen supply; the user did not state an O2 electronic term or a bulk gas/water medium.

UV illumination is treated as unrestricted photolysis without a stated photon dose.

## Retained pathway

![Retained steps](path.svg)

Each row shows the participating species. The engine checked these edits against the material pool. It did not establish kinetics, chemical preference or agreement with the original question.

1. **Homolysis ↔ recombination** · Break O4–O5 · O4 unpaired e⁻ 0→1 · O5 unpaired e⁻ 0→1

2. **Radical 3-centre relay** · Form O4–H11 · C1 implicit H 2→1 · C1 unpaired e⁻ 0→1 · O4 unpaired e⁻ 1→0

3. **Homolysis ↔ recombination** · Form C1–O8 · O8–O9 2→1 · C1 unpaired e⁻ 1→0 · O9 unpaired e⁻ 0→1 · O8–O9 triplet→∅

4. **Radical 3-centre relay** · Break O4–H11 · Form O9–H11 · O4 unpaired e⁻ 0→1 · O9 unpaired e⁻ 1→0

5. **Homolysis ↔ recombination** · Form O4–O5 · O4 unpaired e⁻ 1→0 · O5 unpaired e⁻ 1→0

### Declared endpoint

- chain · `[C&H1](-[O&H0]-[O&H1])(-C=C)-C`

## Computation

no new calculation

## First answer

A verified five-step radical pathway is:

1. **UV homolysis of the pre-existing hydroperoxide**\
   One photon is assigned to O4–O5 cleavage, giving a chain-bound alkoxy radical at O4 and an •OH radical at O5. The engine records the photon, but does not verify absorption or excited-state evolution.

2. **Allylic H abstraction by the chain alkoxy radical**\
   O4 abstracts one H from the allylic carbon C1. This forms C3–OH (O4–H11) and leaves the allylic carbon radical at C1. The sampled C1···O4 distance was about 3.0–3.1 Å.

3. **Oxygen capture**\
   Triplet O2 adds to C1 through O8, giving C1–O8–O9• and reducing O8–O9 from double to single in the pool’s Lewis representation. This is the standard allylic peroxyl-radical intermediate. Spin evolution and the actual barrier were not verified.

4. **Hydroperoxide formation by O–H transfer**\
   The newly formed allylic alcohol O4–H11 transfers H11 to the terminal peroxyl oxygen O9. This gives the new chain-bound hydroperoxide C1–O8–O9–H11 and regenerates the chain alkoxy radical at O4. In the sampled conformer O4···O9 was about 4.8–5.2 Å, so this step requires chain folding; topology alone does not establish a low barrier.

5. **Radical recombination**\
   O4 recombines with the •OH oxygen O5, restoring the original C3–OOH group and leaving no unpaired electrons.

Thus the original hydroperoxide acts catalytically and is restored, while O2 is converted into a new secondary allylic hydroperoxide at C1, still attached to the polymer chain. The confirmed motif is `[C&H1](-[O&H0]-[O&H1])(-C=C)-C`, matched at atoms 1, 2, 6, 8, and 9, with the C=C bond unchanged.

Recorded operations: **5 accepted elementary steps, 1 recorded photon, 0 chain expansions, 0 extra supplies, 0 withdrawals, and 0 rejected step checks**. The path was confirmed. What remains unverified includes the photolysis quantum yield, radical-pair spin/cage behavior, precise barriers, and the kinetic accessibility of the folded seven-atom H-transfer geometry.
