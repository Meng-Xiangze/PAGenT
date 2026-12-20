# Case 69

[All questions](../README.md) · [Operation record](record.json)

**not_achievable** · unconfirmed · 32 requests

## Original question

Bisphenol A polycarbonate is irradiated with ultraviolet light in the absence of oxygen, in contact with liquid water that contains acetic acid. Water and acetic acid are in unlimited supply. Propose a plausible elementary pathway for the photo-Fries rearrangement that forms a phenyl salicylate unit in the polymer. The phenyl salicylate unit must still be in the polymer at the end.

## Starting pool

Submitted SMILES · `[*:1]OC1=CC=C(C=C1)C(C)(C)C1=CC=C(OC(=O)[*:2])C=C1.O.CC(=O)O`

Mapped structures in the initial material pool

`*[O:1][c:2]1[cH:3][cH:4][c:5]([C:8]([CH3:9])([CH3:10])[c:11]2[cH:12][cH:13][c:14]([O:15][C:16](*)=[O:17])[cH:18][cH:19]2)[cH:6][cH:7]1`

`[O:20]([H:25])[H:26]`

`[CH3:21][C:22](=[O:23])[O:24][H:27]`

### Modelling assumptions

The polymer is represented as a regular linear bisphenol A polycarbonate chain with the standard C16H14O3 repeat and open continuation ports.

Water and acetic acid are present as separate unlimited-supply molecules; no O2 is included because the irradiation is stated to be oxygen-free.

UV irradiation is treated as continuous illumination with no stated finite photon cap.

The requested phenyl salicylate unit arises by photo-Fries rearrangement at an aryl carbonate linkage while remaining part of the polymer.

## Retained pathway

![Retained steps](path.svg)

Each row shows the participating species. The engine checked these edits against the material pool. It did not establish kinetics, chemical preference or agreement with the original question.

1. **Homolysis ↔ recombination** · Break C16–O44 · C43–O44 1→2 · C43–C45 2→1 · C16 unpaired e⁻ 0→1 · C45 unpaired e⁻ 0→1

2. **Homolysis ↔ recombination** · Form C16–C45 · C16 unpaired e⁻ 1→0 · C45 unpaired e⁻ 1→0

3. **6-centre cyclic concerted** · Break O24–H27 · Form O24–H47 · Form H27–O44 · C40–C41 1→2 · C40–C46 2→1 · C41–C42 2→1 · C42–C43 1→2 · C43–O44 2→1 · C45–C46 1→2 · C45 implicit H 1→0

### Declared endpoint

- chain · `c(-c-[C&X3](=[O&X1])-[O&X2]-c)-[O&X2&H1]`

## Computation

evidence tools only

## First answer

The elementary photo-Fries pathway itself can be executed and leaves the required o-hydroxyaryl ester motif in the polymer, but the locked endpoint checker does not recognize it. I verified two symmetric carbonate-flank routes and both Kekulé forms of the modified aromatic ring. In the final pool the salicylate subgraph is present as aromatic C43(OH)-C45-C16(=O17)-O15-C14(aromatic): C43 carries O44-H27, C45 is bonded to carbonyl C16, C16 has O17 double and ester O15 single, O15 bonds to aromatic C14, and the whole modified repeat remains connected between open sites s1 and s2. The three committed steps are carbonate O–C homolysis (one photon recorded), ortho C–C radical recombination, and a six-membered acetic-acid proton relay restoring aromaticity and regenerating acetic acid. Despite this graph matching the intended phenyl-salicylate connectivity, confirm_path repeatedly returned endpoint_not_met for c(-c-[C&X3]\(=[O&X1])-[O&X2]-c)-[O&X2&H1] in both chain orientations and both ring Kekulé forms; the endpoint pattern could not be reconciled with the checked pool using the allowed H-count/charge refinements.
