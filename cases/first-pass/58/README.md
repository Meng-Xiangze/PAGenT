# 58 · Methyl methacrylate release from irradiated PMMA

[All cases](../README.md)  ·  [Operation record](record.json)  ·  [← 57](../57/README.md)  ·  [59 →](../59/README.md)

**Answered** · declared target matched · 17 requests

## Original question

Consider poly(methyl methacrylate) (PMMA) irradiated in the absence of oxygen. Propose a plausible sequence of elementary reactions that releases a free, neutral methyl methacrylate (MMA) molecule.

## Retained pathway

![Retained events in sequence](path.svg)

Brackets with ‡ show proposed bond changes. Electronic labels describe the proposed states.

## First answer

A plausible oxygen-free radiation photodegradation route is **ester-carbonyl excitation → Norrish-I α-cleavage → two β-scissions**, the second of which expels neutral MMA. The engine accepted and confirmed this path (`path_id e8d8295f0a91`).

### Elementary steps

1. **Electronic absorption** — `photo.absorb`, n→π* at the ester carbonyl atoms O5/C4.\
   C4=O5 becomes C4–O5 in the Lewis bookkeeping, with one unpaired electron on C4 and O5 (singlet nπ*). Connectivity is unchanged; one photon is recorded.

2. **α-Cleavage using the excited carbonyl** — three-centre radical relay with a=O5, b=C4, c=C2.\
   Changes: C4–O5 1→2, C2–C4 1→0; O5 loses its unpaired electron and C2 acquires one.\
   This gives a backbone tertiary radical at C2 and a methoxycarbonyl/acyl radical fragment (atoms 4–7), without requiring direct C–C σ excitation.

3. **First β-scission, transferring the radical along the chain** — relay with a=C2, b=C1, c=C19.\
   Changes: C1–C2 1→2, C1–C19 1→0; radical moves from C2 to the quaternary backbone carbon C19.\
   The engine matched the required backbone cleavage to broken bond 1–19.

4. **Monomer-releasing β-scission** — relay with a=C19, b=C21, c=C26.\
   Changes: C19–C21 1→2, C21–C26 1→0; radical moves from C19 to C26 on the remaining chain.\
   Atoms 15–21 separate as a neutral, closed-shell molecule with C21=C19, C19–CH₃(20), and C19–C17(=O18)–O16–CH₃(15), i.e. **CH₂=C(CH₃)C(=O)OCH₃, MMA**.

### What was verified

- `free` MMA product `C=C(C)C(=O)OC`: absent before, present after; verified atoms **15–21**.
- Required backbone cleavage `[CH2:1]-[CX4:2]`: matched broken bond **1–19** at step 3.
- Accepted path steps: **4**; chain expansions: **3** (not chemical steps); supplies added: **0**; withdrawals: **0**.
- Three provisional checks were **rejected**, not withdrawn: direct initial homolysis without absorption; direct C–C σ→σ* absorption without explicitly specified vacuum UV; and a homolysis call that did not use the active excited state.

### Qualifications

The engine verifies connectivity, electron bookkeeping, and the declared product; it does not establish the ester n→π* absorption energy/intensity, excited-state lifetime, barriers, or real branching. The photochemistry is therefore a chemically plausible route, not a kinetically proven one. Spin conversion was unnecessary in the modeled singlet route, and oxygen plays no role. The co-produced acyl and chain radicals could terminate or disproportionate in additional reactions not included here. Direct backbone σ photolysis was not claimed; that would require explicit vacuum-UV conditions.

<details>
<summary>Starting pool, declared endpoint and event ledger</summary>

### Starting pool

Submitted SMILES · `[*:1]CC(C)(C(=O)OC)[*:2]`

Mapped structures in the initial material pool

`*[CH2:1][C:2](*)([CH3:3])[C:4](=[O:5])[O:6][CH3:7]`

### Modelling assumptions

One regular PMMA repeat period is shown with open continuation marks; the real chain is longer and its tacticity is unspecified.

Irradiation is taken to generate a backbone bond homolysis in the oxygen-free polymer; no oxygen-containing reagent participates.

The requested monomer release is modeled for one terminal repeat unit during radical depolymerization; other radiation products and radical termination steps are not locked.

### Declared endpoint

- free · `CC(=C)C(=O)OC`
- cleaved · `[CH2:1]-[CX4:2]`

### Event ledger

1. **hν · Absorption · n→π*** · ground → S* · 5, 4
2. **Radical 3-centre relay** · Excitation from step 1 · Break C2–C4 · C4–O5 1→2 · C2 unpaired e⁻ 0→1 · O5 unpaired e⁻ 1→0
3. **Radical 3-centre relay** · C1–C2 1→2 · Break C1–C19 · C2 unpaired e⁻ 1→0 · C19 unpaired e⁻ 0→1
4. **Radical 3-centre relay** · C19–C21 1→2 · Break C21–C26 · C19 unpaired e⁻ 1→0 · C26 unpaired e⁻ 0→1

</details>
