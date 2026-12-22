# 80 · Hydroxyl radical scission of PP in oxygen-free water

[All cases](../README.md)  ·  [Operation record](record.json)  ·  [← 79](../79/README.md)  ·  [81 →](../81/README.md)

**Answered** · declared target matched · 8 requests

## Original question

Polypropylene is in contact with water containing ample hydroxyl radicals, in the dark and without oxygen. The hydroxyl radicals are in unlimited supply. Propose a plausible elementary pathway in which the chain is cut and a C=C double bond is left at one new chain end. The chain end carrying the C=C double bond must be present at the end.

## Retained pathway

![Retained events in sequence](path.svg)

Brackets with ‡ show proposed bond changes. Electronic labels describe the proposed states.

## First answer

A plausible elementary pathway is **hydroxyl-radical-induced hydrogen abstraction followed by carbon-centred radical β-scission**. This produces a terminal vinylidene group on one of the two polypropylene fragments, without requiring molecular oxygen or light.

Let $`P`$ and $`P'`$ represent the remaining portions of the polypropylene chain.

## Step 1 — Hydrogen abstraction by a hydroxyl radical

The hydroxyl radical abstracts a tertiary hydrogen from the polypropylene backbone.

$$
\begin{aligned}
&\mathrm{P{-}CH_2{-}CH(CH_3){-}CH_2{-}CH(CH_3){-}P'}
+\mathrm{{}^{\bullet}OH}\\
&\quad\longrightarrow
\mathrm{P{-}CH_2{-}C^{\bullet}(CH_3){-}CH_2{-}CH(CH_3){-}P'}
+\mathrm{H_2O}
\end{aligned}
$$

**Mechanistic rationale:**
- The tertiary C–H bond is susceptible to hydrogen abstraction.
- A relatively stable tertiary carbon-centred macroradical is generated.
- A strong O–H bond is formed in water.

## Step 2 — β-Scission of the macroradical

The carbon-centred radical undergoes β-scission, simultaneously breaking a backbone C–C bond and forming a C=C double bond.

$$
\begin{aligned}
&\mathrm{P{-}CH_2{-}C^{\bullet}(CH_3){-}CH_2{-}CH(CH_3){-}P'}\\
&\quad\longrightarrow
\underbrace{\mathrm{P{-}CH_2{-}C(CH_3){=}CH_2}}_{\text{Unsaturated chain end}}
+
\underbrace{\mathrm{{}^{\bullet}CH(CH_3){-}P'}}_{\text{Radical chain end}}
\end{aligned}
$$

During this elementary step:

- One backbone C–C σ bond breaks.
- One electron from that bond combines with the radical electron to form a π bond.
- The other electron remains on the second polymer fragment, generating a secondary carbon-centred radical.

## Final products

The requested unsaturated chain end is a **terminal vinylidene group**:

$$
\boxed{\mathrm{P{-}CH_2{-}C(CH_3){=}CH_2}}
$$

The other fragment retains a carbon-centred radical.

| Requirement | Result |
|---|---|
| Polypropylene backbone cleavage | ✓ |
| C=C formation at a new chain end | ✓ |
| Unsaturated chain end retained in the final structure | ✓ |
| No molecular oxygen required | ✓ |
| No illumination required | ✓ |
| Atom and charge conservation | ✓ |

**Mechanism verification:** Both elementary steps have been structurally verified, including cleavage of the C10–C11 backbone bond and formation of the C2=C11 double bond. The requested terminal alkene remains present in the final material pool.

## Important kinetic qualification

Although this is a chemically plausible pathway, β-scission of a carbon-centred polypropylene radical is an activated process. Its rate relative to radical trapping depends on temperature, polymer morphology and local hydroxyl-radical concentration.

Furthermore, hydroxyl radicals can subsequently add to the newly formed C=C bond. Therefore, an unlimited hydroxyl-radical supply does not guarantee long-term survival of the unsaturated end.

The proposed two-step pathway satisfies your requested structural endpoint **at the completion of the pathway**, without assuming that the terminal double bond is indefinitely stable under continued radical exposure.

<details>
<summary>Starting pool, declared endpoint and event ledger</summary>

### Starting pool

Submitted SMILES · `*CC(C)*.O.[OH]`

Mapped structures in the initial material pool

`*[CH2:1][CH:2](*)[CH3:3]`

`[O:4]([H:6])[H:7]`

`[O:5][H:8]`

### Modelling assumptions

Assume regular head-to-tail polypropylene with unspecified tacticity.

The endpoint is the pool immediately after a finite sequence, not indefinite exposure.

### Declared endpoint

- cleaved · `[CH2:1]-[CH:2]([CH3])`
- chain · `[CH2]=[C]([CH3])-[CH2]`

### Event ledger

1. **Radical 3-centre relay** · Form O5–H12 · C2 implicit H 1→0 · C2 unpaired e⁻ 0→1 · O5 unpaired e⁻ 1→0
2. **Radical 3-centre relay** · C2–C11 1→2 · Break C10–C11 · C2 unpaired e⁻ 1→0 · C10 unpaired e⁻ 0→1

</details>
