# 08 · Methyl methacrylate release from PMMA

[All cases](../README.md)  ·  [Operation record](record.json)  ·  [← 07](../07/README.md)  ·  [09 →](../09/README.md)

**Answered** · declared target matched · 9 requests

## Original question

Consider poly(methyl methacrylate) (PMMA) heated in the dark without oxygen. Propose a plausible sequence of elementary reactions that releases a free, neutral methyl methacrylate (MMA) molecule.

## Retained pathway

![Retained events in sequence](path.svg)

Brackets with ‡ show proposed bond changes. Electronic labels describe the proposed states.

## First answer

A confirmed two-step radical route releases neutral methyl methacrylate (MMA) from a head-to-tail PMMA unit under dark, oxygen-free conditions.

### Verified steps

1. **Thermal backbone homolysis** — `primitive.homolysis_recombination`
   - The C1–C12 bond between adjacent repeat units breaks.
   - C1 and C12 each become neutral carbon radicals:
     - C1 unpaired electrons: 0 → 1
     - C12 unpaired electrons: 0 → 1
   - No photons are involved (`max_photons = 0`); this represents thermal initiation at high temperature.

2. **Radical β-scission / unzipping** — `primitive.radical_3center_relay`
   - At C1•, the adjacent C1–C2 bond increases from single to double.
   - Simultaneously, the C2–C21 bond to the next repeat unit breaks.
   - The radical is transferred from C1 to C21:
     - C1 unpaired electrons: 1 → 0
     - C21 unpaired electrons: 0 → 1
   - Atoms 1–7 separate as one neutral, closed-shell molecule:
     - C1=C2 double bond,
     - CH₃ on C2,
     - intact –C(=O)OCH₃ ester.
   - This is exactly `C=C(C)C(=O)OC`, methyl methacrylate, with no open sites, no formal charge, and no unpaired electron.

### Outcome and scope

- The endpoint check matched one net new free molecule of MMA (atoms 1–7: before 0, after 1).
- Confirmed path: **2 accepted elementary steps, 2 chain expansions, 0 supplements, 0 withdrawals, 0 rejected step checks**.
- Two radical-bearing polymer fragments remain (radicals on C12 and C21); the C21 radical can in principle continue backbiting/unzipping to release further monomer.
- The engine verified connectivity, bond-order changes, charges, open sites, and electron bookkeeping. It did **not** establish a barrier, reaction rate, spin-selective outcome, or whether this backbone-homolysis initiation is faster than initiation at chain-end defects. In real PMMA pyrolysis, weak links and chain-end unsaturation are often important initiation sites, so this is a plausible elementary sequence rather than a claim that every thermal event follows this exact start.

<details>
<summary>Starting pool, declared endpoint and event ledger</summary>

### Starting pool

Submitted SMILES · `[*:1]CC([*:2])(C)C(=O)OC`

Mapped structures in the initial material pool

`*[CH2:1][C:2](*)([CH3:3])[C:4](=[O:5])[O:6][CH3:7]`

### Modelling assumptions

The polymer is ordinary head-to-tail poly(methyl methacrylate), with radical chemistry occurring by a thermal initiation pathway under an inert, oxygen-free dark environment.

A typical thermal degradation temperature is high enough (roughly 200-300 C) to initiate homolysis but the exact temperature is not specified; the same elementary radical sequence applies.

### Declared endpoint

- free · `C=C(C)C(=O)OC`

### Event ledger

1. **Homolysis ↔ recombination** · Break C1–C12 · C1 unpaired e⁻ 0→1 · C12 unpaired e⁻ 0→1
2. **Radical 3-centre relay** · C1–C2 1→2 · Break C2–C21 · C1 unpaired e⁻ 1→0 · C21 unpaired e⁻ 0→1

</details>
