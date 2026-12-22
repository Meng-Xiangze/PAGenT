# 07 · Styrene release from PS

[All cases](../README.md)  ·  [Operation record](record.json)  ·  [← 06](../06/README.md)  ·  [08 →](../08/README.md)

**Answered** · declared target matched · 9 requests

## Original question

Polystyrene is heated in the dark without oxygen. Propose a plausible reaction pathway that releases styrene.

## Retained pathway

![Retained events in sequence](path.svg)

Brackets with ‡ show proposed bond changes. Electronic labels describe the proposed states.

## First answer

A plausible pathway is **thermal radical depolymerization through random chain scission followed by β-scission (unzipping)**. This mechanism requires neither oxygen nor light.

Let Ph denote a phenyl group ($`\mathrm{C_6H_5}`$) and P and P′ denote the remaining polymer chains.

### Step 1 — Initiation: thermal homolysis

At sufficiently high temperatures, a backbone C–C bond undergoes homolytic cleavage, producing two macroradicals.

$$
\begin{aligned}
&\mathrm{P{-}CH_2{-}CH(Ph){-}CH_2{-}CH(Ph){-}P'}\\
&\xrightarrow{\Delta}
\mathrm{P{-}CH_2{-}\dot{C}H(Ph)}
+
\mathrm{{}^{\bullet}CH_2{-}CH(Ph){-}P'}
\end{aligned}
$$

One of these products is a **benzylic radical**, which is resonance-stabilized by the adjacent phenyl ring.

### Step 2 — Propagation: β-scission and styrene release

The benzylic chain-end radical undergoes β-scission. A backbone C–C bond breaks while a C=C double bond forms, releasing a styrene molecule.

$$
\begin{aligned}
&\mathrm{P{-}CH_2{-}CH(Ph){-}CH_2{-}\dot{C}H(Ph)}\\
&\xrightarrow{\Delta}
\mathrm{P{-}CH_2{-}\dot{C}H(Ph)}
+
\underbrace{\mathrm{CH_2{=}CH{-}Ph}}_{\text{Styrene}}
\end{aligned}
$$

Importantly, this reaction regenerates a benzylic radical on the shortened polymer chain, allowing successive styrene molecules to be released.

### Step 3 — Continued unzipping

The propagation reaction can repeat:

$$
\mathrm{P_n^{\bullet}
\longrightarrow P_{n-1}^{\bullet}
+ CH_2{=}CH{-}Ph}
$$

Eventually, radical recombination, disproportionation, or hydrogen transfer can interrupt the unzipping process.

### Why this pathway is plausible

- **Thermal energy** enables backbone bond homolysis.
- **Resonance stabilization** favors the benzylic radical intermediates.
- **β-scission** is the reverse of radical chain-growth propagation.
- **Oxygen-free conditions** prevent oxygen trapping of the carbon-centered radicals.
- **Dark conditions** exclude the need for photochemical initiation.

### Mechanism verification

The two elementary reactions leading to the first styrene molecule were structurally verified.

| Step | Bond changes | Result |
|---|---|---|
| 1. Homolysis | Break C2–C22 | Two polymer radicals |
| 2. β-scission | Break C1–C13; convert C1–C2 to C1=C2 | Free styrene and a shortened benzylic radical |

**Verified product:** Styrene ($`\mathrm{C_8H_8}`$), SMILES `C=Cc1ccccc1`.

The pathway conserves atoms and charge and requires no additional reactants or photons. Its structural verification establishes mechanistic consistency, not activation barriers, reaction rates, or exclusive product selectivity.

<details>
<summary>Starting pool, declared endpoint and event ledger</summary>

### Starting pool

Submitted SMILES · `*CC(c1ccccc1)*`

Mapped structures in the initial material pool

`*[CH2:1][CH:2](*)[c:3]1[cH:4][cH:5][cH:6][cH:7][cH:8]1`

### Modelling assumptions

Assume regular head-to-tail connectivity and heating sufficient for pyrolysis.

### Declared endpoint

- free · `C=Cc1ccccc1`

### Event ledger

1. **Homolysis ↔ recombination** · Break C2–C22 · C2 unpaired e⁻ 0→1 · C22 unpaired e⁻ 0→1
2. **Radical 3-centre relay** · C1–C2 1→2 · Break C1–C13 · C2 unpaired e⁻ 1→0 · C13 unpaired e⁻ 0→1

</details>
