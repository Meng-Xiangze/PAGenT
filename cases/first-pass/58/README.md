# Case 58

[All questions](../README.md) · [Operation record](record.json)

**reported** · declared target matched · 10 requests

## Original question

Consider poly(methyl methacrylate) (PMMA) irradiated in the absence of oxygen. Propose a plausible sequence of elementary reactions that releases a free, neutral methyl methacrylate (MMA) molecule.

## Starting pool

Submitted SMILES · `[*]CC([*])(C)C(=O)OC`

Mapped structures in the initial material pool

`*[CH2:1][C:2](*)([CH3:3])[C:4](=[O:5])[O:6][CH3:7]`

### Modelling assumptions

Tacticity and chain length of the PMMA are unspecified; a regular linear PMMA repeat is used.

The irradiation energy and dose are unspecified; irradiation is treated as energy input capable of homolytic backbone scission.

No oxygen is present, so no O2 or oxygenated medium is included.

The detaching unit is assumed to be released as neutral MMA after radical beta-scission.

## Retained pathway

![Retained steps](path.svg)

Each row shows the participating species. The engine checked these edits against the material pool. It did not establish kinetics, chemical preference or agreement with the original question.

1. **Homolysis ↔ recombination** · Break C1–C12 · C1 unpaired e⁻ 0→1 · C12 unpaired e⁻ 0→1

2. **Radical 3-centre relay** · C1–C2 1→2 · Break C2–C21 · C1 unpaired e⁻ 1→0 · C21 unpaired e⁻ 0→1

### Declared endpoint

- free · `CC(=C)C(=O)OC`
- cleaved · `[C&X4:1]-[C&H2:2]-[C&X4:3]`

## Computation

no new calculation

## First answer

A plausible oxygen-free pathway is **backbone homolysis followed by radical β-scission (unzipping)**:

1. **Backbone C–C homolysis.**\
   Irradiation breaks the bond between the backbone CH₂ carbon C1 and the neighboring quaternary carbon C12:
   C1–C12 single bond → no bond, with one unpaired electron on C1 and one on C12.\
   The bond order, formal charges, and all H counts are otherwise unchanged.

2. **Radical β-scission releasing MMA.**\
   The C1 radical attacks the adjacent C1–C2 bond electronically: C1–C2 becomes a double bond while the C2–C21 bond breaks:
   - C1–C2: single → double
   - C2–C21: single → no bond
   - C1 radical is consumed; C21 becomes the new chain-end radical.

   This detaches atoms C1–C7 as neutral, closed-shell **methyl methacrylate**, `C=C(C)C(=O)OC`. The remaining chain fragment retains a radical at C21, so unzipping could continue.

The engine confirmed the two-step path. The required cleavage was matched by loss of the C1–C12 bond, and the free MMA product matched atoms 1–7. Recorded operations were **2 committed steps, 2 chain expansions, 0 supplements, 0 withdrawals, and 0 rejected step proposals**. The second step is the one that directly forms free MMA.

This is a bookkeeping-verified structural mechanism, not a kinetic proof: the irradiation dose/absorption history was not specified or verified, spin evolution of the initial radical pair was left unassigned, and no barrier or rate is established. It also does not exclude other oxygen-free fragmentation routes.
