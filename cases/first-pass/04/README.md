# Case 04

[All questions](../README.md) · [Operation record](record.json)

**reported** · declared target matched · 5 requests

## Original question

Consider a PVC chain whose backbone contains the segment –CH=CH–CH=CH–CHCl–CH2–CHCl–, with hydrogen chloride present, kept in the dark without oxygen. Propose a plausible elementary pathway by which that hydrogen chloride leads to the release of another hydrogen chloride molecule and extends the diene to a triene.

## Starting pool

Submitted SMILES · `[*]C=CC=CC(Cl)CC(Cl)[*].Cl`

Mapped structures in the initial material pool

`*[CH:1]=[CH:2][CH:3]=[CH:4][CH:5]([Cl:6])[CH2:7][CH:8](*)[Cl:9]`

`[Cl:10][H:11]`

### Modelling assumptions

The written heptacarbon sequence is a finite local window of a longer PVC chain; the two * marks represent unspecified backbone continuations.

The two ends are retained as open polymer continuations and the irregular degraded sequence is not forced into a regular PVC repeat.

No solvent, catalyst other than HCl, oxygen, or photochemical excitation is introduced.

## Retained pathway

![Retained steps](path.svg)

Each row shows the participating species. The engine checked these edits against the material pool. It did not establish kinetics, chemical preference or agreement with the original question.

1. **6-centre cyclic concerted** · Break C5–Cl6 · C5–C7 1→2 · Form Cl6–H11 · Break Cl10–H11 · Form Cl10–H12 · C7 implicit H 2→1

### Declared endpoint

- cleaved · `[CH:1]-[Cl:2]`
- chain · `C=C-C=C-C=C`
- free · `Cl`

## Computation

no new calculation

## First answer

## Plausible pathway: HCl-catalysed six-centre dehydrochlorination

The verified elementary step is a **single concerted six-membered cyclic relay**, involving the added HCl and the allylic chloride segment:

- **C5–Cl6** is broken.
- **C5–C7** increases from single to double.
- The original HCl bond **Cl10–H11** is broken.
- **H11 forms a bond to Cl6**, producing one HCl molecule.
- A hydrogen **H12 on C7** is transferred to **Cl10**, regenerating HCl.

In the cyclic transition state the six centres are

**Cl10–H11–Cl6–C5–C7–H12**,

so the initial HCl acts as a regenerating proton shuttle. No free carbocation or chloride ion is required. The C5–C7 double bond extends the original diene into the conjugated triene:

**C1=C2–C3=C4–C5=C7**.

Two HCl molecules remain after the step: **Cl10–H12** is the regenerated HCl catalyst, while **Cl6–H11** is the additional HCl released.

### Verification and scope

The engine accepted **1 elementary step**, with **0 chain expansions, 0 supplement operations, 0 withdrawals and 0 rejected step checks**. `confirm_path` confirmed:

- cleavage of **C5–Cl6**;
- the chain **C=C–C=C–C=C**;
- an increase in free HCl from **1 to 2 molecules**.

The step changes no formal charges or radical counts and requires no light, consistent with the stated dark, oxygen-free conditions. No barrier or rate was computed, so this establishes a structurally and electronically valid concerted pathway, not its absolute kinetic accessibility relative to unexamined stepwise alternatives.
