# 10 · Lactide release from hydroxyl-terminated PLA

[All cases](../README.md)  ·  [Operation record](record.json)  ·  [← 09](../09/README.md)  ·  [11 →](../11/README.md)

**Answered** · declared target matched · 9 requests

## Original question

A hydroxyl-terminated polylactic acid chain undergoes thermal depolymerization without added reagents. Propose a plausible reaction pathway that releases lactide.

## Retained pathway

![Retained events in sequence](path.svg)

Brackets with ‡ show proposed bond changes. Electronic labels describe the proposed states.

## First answer

A plausible pathway is **intramolecular transesterification (chain-end backbiting)**, in which the terminal hydroxyl group attacks an ester linkage within the same polylactic acid (PLA) chain, releasing lactide, a six-membered cyclic diester.

## 1. Overall reaction

$$
\boxed{\mathrm{HO{-}PLA_n \xrightarrow{\Delta}
Lactide + HO{-}PLA_{n-2}}}
$$

Each depolymerization cycle removes two lactic acid repeat units and regenerates a hydroxyl-terminated polymer chain.

## 2. Proposed reaction mechanism

Consider the hydroxyl-terminated PLA segment:

$$
\mathrm{HO{-}CH(CH_3){-}C(=O){-}O{-}CH(CH_3){-}C(=O){-}O{-}P}
$$

where $`P`$ represents the remainder of the polymer chain.

### Step 1 — Intramolecular nucleophilic attack (backbiting)

Upon heating, the polymer chain adopts a conformation that allows the terminal hydroxyl oxygen to attack the second ester carbonyl carbon from the hydroxyl end.

- The terminal hydroxyl oxygen (O1) attacks carbonyl carbon C10.
- The carbonyl π bond shifts onto oxygen O11.
- The hydroxyl proton H6 transfers to O11.

This produces a **six-membered cyclic tetrahedral intermediate**.

$$
\begin{array}{c}
\mathrm{\phantom{CH_3{-}}O{-}CH(CH_3){-}C(=O)}\\[-2pt]
\mathrm{\phantom{CH_3{-}}|\hspace{93pt}|}\\[-2pt]
\mathrm{P{-}O{-}C(OH){-}CH(CH_3){-}O}
\end{array}
$$

### Step 2 — Collapse of the tetrahedral intermediate

The intermediate collapses through elimination of the shortened polymer chain.

- The carbonyl bond C10=O11 is restored.
- The ester bond C10–O14 connecting the cyclic intermediate to the remaining polymer breaks.
- Proton H6 transfers to the departing polymer oxygen O14, regenerating a terminal hydroxyl group.

This releases **lactide (3,6-dimethyl-1,4-dioxane-2,5-dione)** and a shortened PLA chain.

### Product: Lactide

```text
             O
             ║
        O ── C
       /      \
  CH₃–CH      CH–CH₃
       \      /
        C ── O
        ║
        O
```

- Molecular formula: **C₆H₈O₄**
- Ring size: six members
- Functional groups: two cyclic ester linkages
- SMILES: `CC1OC(=O)C(C)OC1=O`

## 3. Why this pathway is plausible

- **Intramolecular reaction:** The terminal hydroxyl group acts as the nucleophile without requiring an added reagent.
- **Favorable ring size:** Backbiting at the second ester carbonyl produces a relatively low-strain six-membered ring.
- **Regeneration of the reactive chain end:** The shortened polymer retains a hydroxyl group, allowing successive depolymerization cycles.
- **No external reactants:** Neither water nor oxygen is consumed, and no radical initiation is required.

Repeated backbiting can therefore produce an **unzipping depolymerization mechanism**:

$$
\mathrm{PLA_n \rightarrow PLA_{n-2}+Lactide}
$$

$$
\mathrm{PLA_{n-2}\rightarrow PLA_{n-4}+Lactide}
$$

## 4. Mechanism verification

The proposed two-step pathway was structurally verified.

| Verification criterion | Result |
|---|---|
| Lactide released as a separate molecule | Confirmed |
| Six-membered cyclic diester formed | Confirmed |
| Hydroxyl-terminated residual chain | Confirmed |
| Atom and charge conservation | Confirmed |
| Additional reagents required | None |
| Elementary reaction steps | 2 |

**Mechanistic qualification:** The direct proton transfers proposed here involve relatively constrained four-centre transition geometries and may have appreciable activation barriers. The structural verification establishes chemical bookkeeping and product connectivity, not activation energies or kinetic dominance. The precise proton-transfer pathway remains uncertain.

Thus, **thermal chain-end backbiting through intramolecular transesterification** provides a plausible reagent-free mechanism for lactide formation from hydroxyl-terminated PLA.

<details>
<summary>Starting pool, declared endpoint and event ledger</summary>

### Starting pool

Submitted SMILES · `OC(C)C(=O)*`

Mapped structures in the initial material pool

`*[C:4]([CH:2]([O:1][H:6])[CH3:3])=[O:5]`

### Modelling assumptions

Stereochemistry is unspecified; the chain continues beyond the terminal residue.

### Declared endpoint

- free · `O=C1OC(C)C(=O)OC1C`

### Event ledger

1. **4-centre cyclic concerted** · Break O1–H6 · Form O1–C10 · Form H6–O11 · C10–O11 2→1
2. **4-centre cyclic concerted** · Break H6–O11 · Form H6–O14 · C10–O11 1→2 · Break C10–O14

</details>
