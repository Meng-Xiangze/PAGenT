# 86 · Trapping of a PE alkyl radical by TEMPO

[All cases](../README.md)  ·  [Operation record](record.json)  ·  [← 85](../85/README.md)  ·  [87 →](../87/README.md)

**Answered** · declared target matched · 5 requests

## Original question

A polyethylene chain bears a secondary alkyl radical, –CH2–CH·–CH2–, and 2,2,6,6-tetramethylpiperidin-1-oxyl is present in unlimited supply, in the dark, without oxygen. Propose a plausible elementary pathway by which the radical-bearing carbon on the chain becomes bonded to the oxygen of the nitroxyl radical, giving the corresponding alkoxyamine, and the alkyl radical is consumed.

## Retained pathway

![Retained events in sequence](path.svg)

Brackets with ‡ show proposed bond changes. Electronic labels describe the proposed states.

## First answer

## Proposed mechanism: Direct radical–radical recombination

The polyethylene alkyl radical reacts directly with **TEMPO (2,2,6,6-tetramethylpiperidin-1-oxyl)** in a single elementary step, forming a closed-shell alkoxyamine.

### Elementary step — Radical trapping

$$
\underbrace{\mathrm{-CH_2-\dot{C}H-CH_2-}}_{\text{Polyethylene radical}}
+
\underbrace{\mathrm{{}^{\bullet}O-NR_2}}_{\text{TEMPO}}
\longrightarrow
\underbrace{\mathrm{-CH_2-CH(O-NR_2)-CH_2-}}_{\text{Polymer-bound alkoxyamine}}
$$

Here, $`\mathrm{NR_2}`$ represents the 2,2,6,6-tetramethylpiperidine ring system.

### Electron movement

Two single-headed (fishhook) arrows describe the elementary step:

- One originates from the unpaired electron on the polyethylene carbon.
- The other originates from the unpaired electron represented on the TEMPO oxygen.
- Both converge to form a new **C–O σ bond**.

The original N–O bond remains intact.

### Bond and electronic changes

| Property | Before | After |
|---|---|---|
| Polymer carbon–TEMPO oxygen bond (C2–O4) | Absent | Single bond |
| TEMPO N–O bond | Single | Single |
| Carbon-centred unpaired electrons | 1 | 0 |
| Oxygen-centred unpaired electrons | 1 | 0 |
| Total formal charge | 0 | 0 |
| Polyethylene backbone | Intact | Intact |

### Why this pathway is plausible

TEMPO is a persistent nitroxide radical capable of trapping transient carbon-centred radicals through radical–radical coupling. The resulting alkoxyamine contains the characteristic **C–O–N linkage**.

The reaction requires neither molecular oxygen nor photoexcitation. No hydrogen abstraction, ionic intermediate, chain scission or additional reagent is necessary.

**Verification:** The requested product structure was confirmed in one elementary step, with conserved atoms and charge, complete consumption of both radical centres, and no byproducts. Productive spin coupling and the kinetic barrier remain unverified.

**Reaction classification:** Radical trapping by bimolecular radical–radical recombination (termination).

<details>
<summary>Starting pool, declared endpoint and event ledger</summary>

### Starting pool

Submitted SMILES · `*C[CH]C*.[O]N1C(C)(C)CCCC1(C)C`

Mapped structures in the initial material pool

`*[CH2:1][CH:2][CH2:3]*`

`[O:4][N:5]1[C:6]([CH3:7])([CH3:8])[CH2:9][CH2:10][CH2:11][C:12]1([CH3:13])[CH3:14]`

### Modelling assumptions

One TEMPO molecule from the unlimited supply suffices for the depicted radical site.

### Declared endpoint

- chain · `[CH2]-[CH;X4;+0](-[O;X2;+0]-[N;X3;+0]1C(C)(C)CCCC1(C)C)-[CH2]`

### Event ledger

1. **Homolysis ↔ recombination** · Form C2–O4 · C2 unpaired e⁻ 1→0 · O4 unpaired e⁻ 1→0

</details>
