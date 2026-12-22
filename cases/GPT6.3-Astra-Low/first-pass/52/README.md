# 52 · Thermal oxidation of PMMA

[All cases](../README.md)  ·  [Operation record](record.json)  ·  [← 51](../51/README.md)  ·  [53 →](../53/README.md)

**Answered** · declared target matched · 11 requests

## Original question

Poly(methyl methacrylate) (PMMA), repeating unit –CH2–C(CH3)(COOCH3)–, undergoes thermo-oxidative aging in air in the dark, with no irradiation. Propose a plausible elementary pathway that forms a hydroperoxide group (C–OOH) on the PMMA backbone. The hydroperoxide must still be on the polymer at the end.

## Retained pathway

![Retained events in sequence](path.svg)

Brackets with ‡ show proposed bond changes. Electronic labels describe the proposed states.

## First answer

A plausible pathway is **thermally initiated radical autoxidation of PMMA**, involving backbone homolysis, oxygen addition and hydrogen abstraction. No irradiation or photosensitizer is required.

Let $`P`$ and $`P'`$ represent the remaining PMMA chain segments and $`E=\mathrm{COOCH_3}`$.

### Step 1. Thermal initiation — backbone homolysis

At sufficiently elevated temperature, a backbone C–C bond undergoes homolytic cleavage:

$$
\begin{aligned}
&\mathrm{P{-}CH_2{-}C(CH_3)(E){-}CH_2{-}P'}\\
&\xrightarrow{\Delta}
\mathrm{P{-}CH_2{-}C^{\bullet}(CH_3)(E)}
+\mathrm{{}^{\bullet}CH_2{-}P'}
\end{aligned}
$$

This generates two carbon-centred macroradicals. The substituted radical is stabilized by the adjacent ester carbonyl.

### Step 2. Oxygen addition — peroxyl radical formation

The substituted macroradical captures ground-state triplet oxygen from air:

$$
\begin{aligned}
&\mathrm{P{-}CH_2{-}C^{\bullet}(CH_3)(E)}
+\mathrm{{}^{3}O_2}\\
&\longrightarrow
\mathrm{P{-}CH_2{-}C(CH_3)(E){-}OO^{\bullet}}
\end{aligned}
$$

A new C–O bond forms, producing a polymer-bound peroxyl radical.

### Step 3. Hydrogen abstraction — hydroperoxide formation

The peroxyl radical abstracts a hydrogen atom from a backbone methylene group on the other PMMA fragment:

$$
\begin{aligned}
&\mathrm{P{-}CH_2{-}C(CH_3)(E){-}OO^{\bullet}}\\
&\quad+\mathrm{{-}CH_2{-}C(CH_3)(E){-}}\\
&\longrightarrow
\mathrm{P{-}CH_2{-}C(CH_3)(E){-}OOH}\\
&\quad+\mathrm{{-}CH^{\bullet}{-}C(CH_3)(E){-}}
\end{aligned}
$$

This is a radical-chain propagation step: a hydroperoxide is formed while another carbon-centred radical is generated.

### Final polymer-bound product

$$
\boxed{\mathrm{P{-}CH_2{-}C(CH_3)(COOCH_3){-}OOH}}
$$

The hydroperoxide is covalently attached to a PMMA backbone carbon at a newly generated chain end. It is **not** a free hydrogen peroxide molecule or a detached small-molecule hydroperoxide.

### Mechanistic verification

| Requirement | Result |
|---|---|
| Thermal initiation in the dark | Satisfied |
| Oxygen supplied by air | Satisfied |
| No photon absorption | Satisfied |
| C–O–O–H connectivity | Verified |
| Hydroperoxide retained on the polymer | Verified |
| Atom and charge conservation | Verified |
| Elementary reaction steps | 3 |

The pathway is structurally verified. Its kinetic feasibility depends on temperature, oxygen accessibility and competition with PMMA depolymerization. In particular, direct backbone homolysis may be slow under mild aging conditions.

The mechanism deliberately stops after hydroperoxide formation, before any subsequent thermal O–O bond cleavage, so the requested **polymer-bound hydroperoxide remains intact**.

<details>
<summary>Starting pool, declared endpoint and event ledger</summary>

### Starting pool

Submitted SMILES · `*CC(C)(C(=O)OC)*.O=O`

Mapped structures in the initial material pool

`*[CH2:1][C:2](*)([CH3:3])[C:4](=[O:5])[O:6][CH3:7]`

`[O:8]=[O:9]` · X3Sigma_g-

### Modelling assumptions

No stereoregularity is specified.

Heating is sufficient for rare thermal initiation.

### Declared endpoint

- chain · `[C]([C])([C])-[O;H0;+0]-[O;H1;+0]`

### Event ledger

1. **Homolysis ↔ recombination** · Break C1–C14 · C1 unpaired e⁻ 0→1 · C14 unpaired e⁻ 0→1
2. **Homolysis ↔ recombination** · O8–O9 2→1 · Form O8–C14 · O9 unpaired e⁻ 0→1 · C14 unpaired e⁻ 1→0 · O8–O9 triplet→∅
3. **Radical 3-centre relay** · Form O9–H24 · O9 unpaired e⁻ 1→0 · C23 implicit H 2→1 · C23 unpaired e⁻ 0→1

</details>
