# Case 70

[All questions](../README.md) · [Operation record](record.json)

**reported** · declared target matched · 10 requests

## Original question

Bisphenol A polycarbonate is irradiated with ultraviolet light in the absence of oxygen. The sample is dry, and no water, acid or base is present. Propose a plausible elementary pathway for the photo-Fries rearrangement that forms a phenyl salicylate unit in the polymer. The phenyl salicylate unit must still be in the polymer at the end.

## Starting pool

Submitted SMILES · `[*:1]Oc1ccc(C(C)(C)c2ccc(OC(=O)[*:2])cc2)cc1`

Mapped structures in the initial material pool

`*[O:1][c:2]1[cH:3][cH:4][c:5]([C:6]([CH3:7])([CH3:8])[c:9]2[cH:10][cH:11][c:12]([O:13][C:14](*)=[O:15])[cH:16][cH:17]2)[cH:18][cH:19]1`

### Modelling assumptions

The starting material is a regular linear bisphenol A polycarbonate with alternating bisphenol A and carbonate residues.

UV irradiation is stated without a finite photon dose, so illumination is recorded with an unspecified dose.

## Retained pathway

![Retained steps](path.svg)

Each row shows the participating species. The engine checked these edits against the material pool. It did not establish kinetics, chemical preference or agreement with the original question.

1. **Homolysis ↔ recombination** · C12–O13 1→2 · C12–C16 2→1 · Break O13–C14 · C14 unpaired e⁻ 0→1 · C16 unpaired e⁻ 0→1

2. **Homolysis ↔ recombination** · Form C14–C16 · C14 unpaired e⁻ 1→0 · C16 unpaired e⁻ 1→0

3. **Closed-shell 3-centre relay** · C12–O13 2→1 · C12–C16 1→2 · Form O13–H39 · C16 implicit H 1→0

### Declared endpoint

- cleaved · `[OX2:1][CX3:2](=[O])[OX2]`
- chain · `c1(:c(:c:c(:c:c:1)-[C&X4](-[C&H3])-[C&H3])-[C&X3](=[O&X1])-[O&X2]-c1:c:c:c(:c:c:1)-[C&X4](-[C&H3])-[C&H3])-[O&H1]`

## Computation

no new calculation

## First answer

A three-step photo-Fries pathway was built and verified for the dry, oxygen-free polycarbonate chain.

**What was done**
- Expanded the chain once at the carbonate port to include the adjacent BPA residue, so retention in the polymer could be tested. No extra reagents or supplies were added.
- Accepted three elementary steps: one O–C homolysis, one radical–radical recombination, and one intramolecular H transfer/aromatization.
- No steps were withdrawn, and no valid step was rejected.

**Plausible mechanism**

1. **UV-driven carbonate homolysis.**\
   One photon is recorded for cleavage of the carbonate bond O13–C14. This gives a geminate radical pair: the acyl/carbonate radical at C14 remains attached through O36 to the next BPA residue, while O13 is the aryloxy radical on the first residue. Resonance moves the unpaired electron to the ortho aromatic carbon C16, with C12–O13 becoming a C=O double bond and C12–C16 becoming single.

2. **Ortho radical coupling.**\
   The C14 and C16 radicals couple to form a new C14–C16 sigma bond. This rejoins the two chain fragments and produces the ortho-coupled cyclohexadienone intermediate. No oxygen or water participates.

3. **Intramolecular H transfer and rearomatization.**\
   The hydrogen on the sp³ ortho carbon C16 (numbered H39) transfers to O13. At the same time, C12–O13 returns to a single bond and C12=C16 forms, restoring the aromatic ring. The formal charge-separated bookkeeping of the primitive is neutralized by this concerted π reorganization, so no free ions or external acid/base are required.

**Product and polymer retention**

The resulting ring bears an O13–H phenol and, at the adjacent carbon C16, the ester group C14(=O15)–O36 attached onward to the next BPA residue. This is the ortho-hydroxy phenyl salicylate motif. The original carbonate O13–C14 bond is gone, but the ester linkage C14–O36 remains, so the phenyl salicylate unit stays covalently incorporated in the polycarbonate chain. The path checker confirmed both the required carbonate cleavage and the polymer-bound phenyl salicylate chain motif.

**Limits of the verification**

The engine checked atom mapping, bond order and electron bookkeeping, charge, and the declared structural target. It did not establish the excited-state route, cage lifetime, spin pairing, quantum yield, or the barrier for the final tight H-transfer in the solid matrix; those remain assumptions. Alternative pathways, such as para coupling or prior chain scission, were not excluded by the engine.
