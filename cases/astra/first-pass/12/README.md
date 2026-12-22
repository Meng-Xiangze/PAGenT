# 12 · Urethane dissociation in HDI-based polyurethane

[All cases](../README.md)  ·  [Operation record](record.json)  ·  [← 11](../11/README.md)  ·  [13 →](../13/README.md)

**Answered** · declared target matched · 5 requests

## Original question

A linear polyurethane made from hexamethylene diisocyanate and 1,4-butanediol is heated in the dark without oxygen. Propose a plausible elementary pathway by which a urethane linkage dissociates into an isocyanate chain end (–N=C=O) and a hydroxyl chain end.

## Retained pathway

![Retained events in sequence](path.svg)

Brackets with ‡ show proposed bond changes. Electronic labels describe the proposed states.

## First answer

A plausible pathway is **thermal retro-urethane dissociation** through a concerted, four-centre cyclic transition state. This is the reverse of the reaction between an isocyanate and an alcohol that forms a urethane linkage.

### 1. Overall reaction

The polyurethane repeat unit is

$$
\left[
-\mathrm{O(CH_2)_4O-C(=O)-NH-(CH_2)_6-NH-C(=O)-}
\right]_n
$$

Upon heating, an internal urethane linkage undergoes chain scission:

$$
\boxed{
\mathrm{R-O-C(=O)-NH-R'}
\xrightarrow{\Delta}
\mathrm{R-OH}+\mathrm{O=C=N-R'}
}
$$

where $`R`$ and $`R'`$ represent the remaining polymer chain segments.

### 2. Elementary mechanism

The dissociation proceeds through a proposed **four-membered cyclic transition state** involving the urethane nitrogen, its hydrogen, the alkoxy oxygen and the carbonyl carbon.

```text
                      H
                    ⋯   ⋯
                   O     N
                  / \   / \
                 R    C    R'
                      ║
                      O

              Four-centre transition state
```

Four bond changes occur simultaneously in a single elementary step:

| Bond | Change | Consequence |
|---|---|---|
| N9–H19 | Broken | Hydrogen leaves the urethane nitrogen |
| O6–H19 | Formed | Hydroxyl chain end is generated |
| O6–C7 | Broken | Polymer backbone undergoes scission |
| C7–N9 | Single → double | Isocyanate group is generated |

The original carbonyl bond (C7=O8) remains intact.

### 3. Resulting polymer chain ends

**Hydroxyl-terminated fragment:**

$$
\mathrm{\cdots-O-(CH_2)_4-OH}
$$

**Isocyanate-terminated fragment:**

$$
\mathrm{O=C=N-(CH_2)_6-NH-C(=O)-\cdots}
$$

### 4. Why this pathway is plausible

- It is a nonoxidative, thermally activated molecular dissociation.
- It requires neither oxygen nor irradiation.
- It avoids the formation of free radicals and separated ionic intermediates.
- It directly regenerates the functional groups involved in polyurethane synthesis.
- It produces no additional small-molecule byproducts.

**Verification:** The proposed mechanism was structurally verified in one elementary step. Both requested chain ends and the urethane C–O bond cleavage were confirmed, with conservation of atoms and charge.

The four-centre transition state is geometrically constrained and may have a substantial activation barrier. Its kinetic accessibility and dominance over competing thermal degradation pathways have not been established by this structural verification.

<details>
<summary>Starting pool, declared endpoint and event ledger</summary>

### Starting pool

Submitted SMILES · `*OCCCCOC(=O)NCCCCCCNC(=O)*`

Mapped structures in the initial material pool

`*[O:1][CH2:2][CH2:3][CH2:4][CH2:5][O:6][C:7](=[O:8])[N:9]([CH2:10][CH2:11][CH2:12][CH2:13][CH2:14][CH2:15][N:16]([C:17](*)=[O:18])[H:20])[H:19]`

### Modelling assumptions

Consider an internal urethane in an ideal alternating chain without added catalyst or solvent.

### Declared endpoint

- cleaved · `[NH][C:1](=O)[O:2]C`
- chain · `C[NH0]=C=O`
- chain · `C[OH1]`

### Event ledger

1. **4-centre cyclic concerted** · Break O6–C7 · Form O6–H19 · C7–N9 1→2 · Break N9–H19

</details>
