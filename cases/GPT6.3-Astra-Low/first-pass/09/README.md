# 09 · Tetrafluoroethylene release from PTFE

[All cases](../README.md)  ·  [Operation record](record.json)  ·  [← 08](../08/README.md)  ·  [10 →](../10/README.md)

**Answered** · declared target matched · 8 requests

## Original question

Consider poly(tetrafluoroethylene) (PTFE) heated in the dark without oxygen. Propose a plausible sequence of elementary reactions that releases a free tetrafluoroethylene (CF₂=CF₂) molecule.

## Retained pathway

![Retained events in sequence](path.svg)

Brackets with ‡ show proposed bond changes. Electronic labels describe the proposed states.

## First answer

PTFE can undergo **thermal radical depolymerization (chain unzipping)** in the dark and in the absence of oxygen. A plausible mechanism requires two elementary steps.

### Step 1 — Initiation: thermal homolytic chain scission

At sufficiently high temperatures, a backbone C–C bond undergoes homolytic cleavage, generating two macroradicals.

$$
\begin{aligned}
&\mathrm{P{-}CF_2{-}CF_2{-}CF_2{-}CF_2{-}P'}\\
&\xrightarrow{\Delta}
\mathrm{P{-}CF_2^{\bullet}}
+
\mathrm{{}^{\bullet}CF_2{-}CF_2{-}CF_2{-}P'}
\end{aligned}
$$

Each carbon involved in the broken bond retains one electron.

### Step 2 — Propagation: radical β-scission

The newly generated chain-end radical undergoes β-scission, simultaneously forming a C=C double bond and breaking the next backbone C–C bond.

$$
\mathrm{{}^{\bullet}CF_2{-}CF_2{-}CF_2{-}P'}
\xrightarrow{\Delta}
\boxed{\mathrm{CF_2{=}CF_2}}
+
\mathrm{{}^{\bullet}CF_2{-}P'}
$$

This releases a **free tetrafluoroethylene molecule** and regenerates a radical at the shortened polymer chain end.

### Overall reaction

$$
\begin{aligned}
&\mathrm{P{-}CF_2{-}CF_2{-}CF_2{-}CF_2{-}P'}\\
&\xrightarrow{\Delta}
\mathrm{P{-}CF_2^{\bullet}}
+\mathrm{CF_2{=}CF_2}
+\mathrm{{}^{\bullet}CF_2{-}P'}
\end{aligned}
$$

Here, $`P`$ and $`P'`$ represent the remaining PTFE chain segments.

The propagation step can repeat successively, releasing additional tetrafluoroethylene molecules through an **unzipping mechanism**, effectively reversing radical polymerization.

**Mechanism verification:** Both elementary steps were structurally verified, confirming the release of one independent C₂F₄ molecule, conservation of atoms and charge, and retention of all C–F bonds. Neither oxygen nor light is required. The verification establishes mechanistic consistency, not activation barriers or reaction rates.

<details>
<summary>Starting pool, declared endpoint and event ledger</summary>

### Starting pool

Submitted SMILES · `*C(F)(F)C(F)(F)*`

Mapped structures in the initial material pool

`*[C:1]([F:2])([F:3])[C:4](*)([F:5])[F:6]`

### Modelling assumptions

Use the conventional tetrafluoroethylene-derived repeat of a linear PTFE chain at thermal decomposition temperatures.

### Declared endpoint

- free · `FC(F)=C(F)F`

### Event ledger

1. **Homolysis ↔ recombination** · Break C1–C4 · C1 unpaired e⁻ 0→1 · C4 unpaired e⁻ 0→1
2. **Radical 3-centre relay** · C4–C8 1→2 · Break C8–C10 · C4 unpaired e⁻ 1→0 · C10 unpaired e⁻ 0→1

</details>
