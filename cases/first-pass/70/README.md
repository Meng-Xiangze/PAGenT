# Case 70

[All questions](../README.md) · [Operation record](record.json)

**reported** · declared target matched · 11 requests

## Original question

Bisphenol A polycarbonate is irradiated with ultraviolet light in the absence of oxygen. The sample is dry, and no water, acid or base is present. Propose a plausible elementary pathway for the photo-Fries rearrangement that forms a phenyl salicylate unit in the polymer. The phenyl salicylate unit must still be in the polymer at the end.

## Starting pool

Submitted SMILES · `[*:1]OC(=O)Oc1ccc(cc1)C(C)(C)c1ccc(cc1)[*:2]`

Mapped structures in the initial material pool

`*[O:1][C:2](=[O:3])[O:4][c:5]1[cH:6][cH:7][c:8]([C:11]([CH3:12])([CH3:13])[c:14]2[cH:15][cH:16][c:17](*)[cH:18][cH:19]2)[cH:9][cH:10]1`

### Modelling assumptions

The material is the regular bisphenol A polycarbonate repeat and is treated as an intact linear polymer before irradiation.

The sample is strictly dry and oxygen-free; UV excitation is the only stated energy input and no water, acid, base, radical initiator, or oxidant is added.

Photoexcitation generates a vibrationally excited aryl carbonate linkage; the geminate phenoxy/acyl radical pair is treated as remaining in the polymer cage.

Ortho migration is shown on one of the symmetry-equivalent ortho positions of the bisphenol A phenoxy ring; no para migration, chain scission, crosslinking, or hydrolysis is assumed.

## Retained pathway

![Retained steps](path.svg)

Each row shows the participating species. The engine checked these edits against the material pool. It did not establish kinetics, chemical preference or agreement with the original question.

1. **Homolysis ↔ recombination** · Break C2–O4 · C2 unpaired e⁻ 0→1 · O4 unpaired e⁻ 0→1

2. **Radical 3-centre relay** · O4–C5 1→2 · C5–C10 2→1 · O4 unpaired e⁻ 1→0 · C10 unpaired e⁻ 0→1

3. **Homolysis ↔ recombination** · Form C2–C10 · C2 unpaired e⁻ 1→0 · C10 unpaired e⁻ 1→0

4. **4-centre cyclic concerted** · O4–C5 2→1 · Form O4–H20 · C5–C10 1→2 · C10 implicit H 1→0

### Declared endpoint

- cleaved · `[c][O:1][C:2](=O)[O][c]`
- chain · `[OH]c1ccccc1C(=O)Oc1ccccc1`

## Computation

no new calculation

## First answer

A verified four-step photo-Fries pathway gives a phenyl salicylate unit while retaining the unit in the polymer chain.

1. **UV-induced carbonate C–O homolysis.** One photon is recorded as the excitation hypothesis. The aryl carbonate bond C2–O4 breaks, giving a geminate acyl radical at C2 and an aryloxy radical at O4. The two radical ends are temporarily in separate fragments, but remain close in the polymer cage.
2. **Radical resonance to the ortho carbon.** The phenoxy radical is relayed from O4 to the ortho carbon C10: O4–C5 becomes a double bond and C5=C10 becomes a single bond. This creates the reactive cyclohexadienonyl radical.
3. **Ortho C–C recombination.** Acyl radical C2 combines with ortho radical C10 to form the new C2–C10 bond. This is the key photo-Fries migration and restores a single connected polymer molecule.
4. **Aromatization by intramolecular H transfer.** The hydrogen on C10 moves to O4, producing the O4–H bond (explicit H20). At the same time O4–C5 becomes single and C5–C10 becomes double, restoring the aromatic ring. The result is the *o*-hydroxy aryl ketone, i.e. a phenyl salicylate repeat, with no water, acid, base, or other external proton source.

The confirmed endpoint shows:
- Loss of the original aryl carbonate C2–O4 bond from step 1.
- Formation of the salicylate motif `[OH]c1ccccc1C(=O)Oc1ccccc1` across atoms 1–10.
- Retention of both polymer continuation sites, s1 at O1 and s2 at C17. The salicylate is attached on one side through the ester oxygen/carbonyl and on the other through the bisphenol-A linkage, so there is no net chain scission in the final product.

A total of **4 accepted elementary steps** were used, with **0 withdrawals, 0 rejected step checks, 0 chain expansions, and 0 added supplies**. The path validation was confirmed and both the cleavage and polymer-retained salicylate requirements matched.

The engine verifies connectivity and electron bookkeeping, not kinetics. In particular, the final four-center H shift is geometrically tight (sampled O4···C10 distance about 2.4 Å), and its barrier in the dry, rigid polymer was not calculated. Radical-pair spin, cage lifetime, excited-state accessibility, and possible matrix-assisted alternatives remain unverified; the recorded photon is a hypothesis, not a verified absorption event.
