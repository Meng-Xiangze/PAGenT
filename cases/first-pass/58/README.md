# Case 58

[All questions](../README.md) · [Operation record](record.json)

**reported** · declared target matched · 9 requests

## Original question

Consider poly(methyl methacrylate) (PMMA) irradiated in the absence of oxygen. Propose a plausible sequence of elementary reactions that releases a free, neutral methyl methacrylate (MMA) molecule.

## Starting pool

Submitted SMILES · `[*:1]CC(C)(C(=O)OC)[*:2]`

Mapped structures in the initial material pool

`*[CH2:1][C:2](*)([CH3:3])[C:4](=[O:5])[O:6][CH3:7]`

### Modelling assumptions

The PMMA is treated as a generic linear head-to-tail polymer with the regular repeat -CH2-C(CH3)(CO2Me)- and unspecified chain length/end groups.

“Irradiated” is taken as illumination with an unspecified dose/wavelength; no oxygen participates, so the medium is anaerobic and no O2 is supplied.

The elementary sequence is radical-mediated: backbone homolysis followed by β-scission chain unzipping at a chain-end radical.

## Retained pathway

![Retained steps](path.svg)

Each row shows the participating species. The engine checked these edits against the material pool. It did not establish kinetics, chemical preference or agreement with the original question.

1. **Homolysis ↔ recombination** · Break C1–C12 · C1 unpaired e⁻ 0→1 · C12 unpaired e⁻ 0→1

2. **Radical 3-centre relay** · C1–C2 1→2 · Break C2–C21 · C1 unpaired e⁻ 1→0 · C21 unpaired e⁻ 0→1

### Declared endpoint

- free · `CC(=C)C(=O)OC`
- cleaved · `[CH2:1][C:2](C)(C(=O)OC)`

## Computation

no new calculation

## First answer

## Proposed sequence: two elementary steps releasing neutral MMA

**Initial state (numbered pool):** a head-to-tail PMMA segment in which the designated repeat unit is C1 (CH₂) bonded to C2 (quaternary C bearing CH₃ C3 and ester C4(=O5)–O6–CH₃ C7); expansion provided its left neighbour C12 and right neighbour C21.

### Step 1 — Backbone C–C homolysis
```
C1–C12  (order 1 → 0)
C1:  unpaired 0 → 1
C12: unpaired 0 → 1
```
This is the bond-scission event expected from anaerobic irradiation: **C1–C12** breaks homolytically, producing a radical at the chain carbon **C12** and a radical at the repeat-unit methylene **C1**. The engine accepts this as an open-chain two-centre homolysis; atoms and charge are exactly conserved.

### Step 2 — β-Scission (three-centre radical relay) releasing MMA
```
C1–C2   (order 1 → 2)   forms the alkene π bond
C2–C21  (order 1 → 0)   breaks the right backbone bond
C1:  unpaired 1 → 0
C21: unpaired 0 → 1
```
The **C1** radical forms the double bond to **C2** while the **C2–C21** backbone bond is cleaved homolytically, transferring the radical to **C21**. Because the left bond **C1–C12** is already gone and **C2–C21** is now gone, the unit **C1–C7** separates as a free, neutral molecule: CH₂=C(CH₃)–C(=O)OCH₃, i.e. **methyl methacrylate**. Both resulting fragments (C8–C14 and C15–C21) remain as neutral carbon radicals; no charged species are created.

### Verification and limitations
- `confirm_path` returned **confirmed**, path `209971b7d666`; both endpoint requirements matched: the release from the chain (broken bond **1–12**, step 1) and one net free molecule `C=C(C)C(=O)OC` (atoms 1–7).
- Operation counts: **2 committed steps, 2 chain expansions, 0 supplies, 0 withdrawals, 0 rejected checks**. No proposal was withdrawn or rejected.
- The engine checked bond orders, atom/charge balance, radical bookkeeping and the declared targets. It does **not** verify the rate, barrier, cage escape, or spin coupling of the two radicals, and no absorption/photon step was recorded (the light dose is unspecified). Step 1 is a proposed initiation step, not an established quantum yield; alternative radical-generation routes were not tested.
- The same β-scission motif is the standard propagating event of PMMA unzipping, so this sequence is mechanistically plausible for **oxygen-free** irradiation; the released fragments are radicals, and oxygen was deliberately excluded.
