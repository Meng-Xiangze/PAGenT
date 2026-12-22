# 67 · Photooxidation of PEO with tert-butyl hydroperoxide

[All cases](../README.md)  ·  [Operation record](record.json)  ·  [← 66](../66/README.md)  ·  [68 →](../68/README.md)

**Answered** · declared target matched · 14 requests

## Original question

Poly(ethylene oxide) (PEO, repeating unit *CCO*) undergoes photo-oxidation under UV light in air. Assume a discrete trace of tert-butyl hydroperoxide (t-BuOOH, CC(C)(C)OO) is already present as a peroxide photoinitiator. Propose a plausible elementary pathway that forms a backbone α-ether hydroperoxide group (–CH(OOH)–O–) on the PEO chain. The hydroperoxide must still be on the polymer at the end.

## Retained pathway

![Retained events in sequence](path.svg)

Brackets with ‡ show proposed bond changes. Electronic labels describe the proposed states.

## First answer

A plausible pathway is **peroxide-initiated radical autoxidation of PEO**, involving photochemical initiation, hydrogen abstraction, oxygen addition, and radical-chain propagation.

The proposed pathway forms the required backbone hydroperoxide without breaking the PEO backbone.

## 1. Photochemical initiation

### Step 1 — UV absorption by tert-butyl hydroperoxide

The peroxide photoinitiator absorbs a UV photon, undergoing an $`n\rightarrow\sigma^*`$ excitation associated with its peroxide bond.

$$
\mathrm{(CH_3)_3C{-}O{-}OH}
\xrightarrow{h\nu}
\mathrm{[(CH_3)_3C{-}O{-}OH]^*}
$$

### Step 2 — Homolytic O–O bond cleavage

The electronically excited hydroperoxide dissociates into a tert-butoxyl radical and a hydroxyl radical.

$$
\mathrm{[(CH_3)_3C{-}O{-}OH]^*}
\longrightarrow
\mathrm{(CH_3)_3CO^\bullet}
+
\mathrm{{}^\bullet OH}
$$

This provides reactive radicals without requiring direct photolysis of the PEO backbone.

## 2. Formation of the PEO macroradical

### Step 3 — α-Ether hydrogen abstraction

The hydroxyl radical abstracts a hydrogen atom from a backbone methylene group adjacent to an ether oxygen.

$$
\begin{aligned}
&\mathrm{{-}CH_2{-}CH_2{-}O{-} + {}^\bullet OH}\\
&\qquad\longrightarrow
\mathrm{{-}CH_2{-}\dot{C}H{-}O{-} + H_2O}
\end{aligned}
$$

The resulting carbon-centred macroradical is stabilized by the adjacent ether oxygen, making this a chemically plausible abstraction site.

## 3. Oxygen addition

### Step 4 — Formation of a polymer peroxyl radical

The carbon-centred macroradical captures molecular oxygen from air.

$$
\begin{aligned}
&\mathrm{{-}CH_2{-}\dot{C}H{-}O{-} + {}^3O_2}\\
&\qquad\longrightarrow
\mathrm{{-}CH_2{-}CH(OO^\bullet){-}O{-}}
\end{aligned}
$$

This forms a polymer-bound peroxyl radical. Both oxygen atoms of the eventual hydroperoxide originate from atmospheric oxygen.

## 4. Hydroperoxide formation

### Step 5 — Interchain hydrogen abstraction

The polymer peroxyl radical abstracts an α-ether hydrogen atom from a neighboring PEO chain.

Denoting that neighboring hydrogen-donating chain by $`\mathrm{P'{-}H}`$:

$$
\begin{aligned}
&\mathrm{{-}CH_2{-}CH(OO^\bullet){-}O{-}+P'{-}H}\\
&\qquad\longrightarrow
\boxed{\mathrm{{-}CH_2{-}CH(OOH){-}O{-}}}
+\mathrm{P'^\bullet}
\end{aligned}
$$

This is a **chain-propagation step**: it produces the desired hydroperoxide while generating another macroradical capable of continuing oxidation.

## Final polymer structure

The local structural transformation is:

$$
\underbrace{\mathrm{{-}CH_2{-}CH_2{-}O{-}}}_{\text{Original PEO}}
\quad\xrightarrow[\text{t-BuOOH}]{h\nu,\;O_2}\quad
\underbrace{\mathrm{{-}CH_2{-}CH(OOH){-}O{-}}}_{\text{α-Ether hydroperoxide}}
$$

**Product SMILES:** `*CC(OO)O*`

| Requirement | Result |
|---|---|
| UV-driven initiation | ✓ |
| Discrete t-BuOOH photoinitiator | ✓ |
| Atmospheric oxygen incorporation | ✓ |
| Hydroperoxide at an α-ether carbon | ✓ |
| PEO backbone connectivity retained | ✓ |
| Hydroperoxide retained on the polymer | ✓ |

The material-pool verification confirmed all five elementary events, with one photon absorbed and one additional PEO chain serving as the hydrogen donor. The remaining tert-butoxyl radical and neighboring PEO macroradical are retained in the product pool.

The pathway deliberately stops before subsequent hydroperoxide photolysis or backbone scission. Its structural and electron bookkeeping is verified; the assumed UV absorption, excited-state dynamics, radical escape, and kinetic competition have not been independently established.

<details>
<summary>Starting pool, declared endpoint and event ledger</summary>

### Starting pool

Submitted SMILES · `*CCO*.CC(C)(C)OO.O=O`

Mapped structures in the initial material pool

`*[CH2:1][CH2:2][O:3]*`

`[CH3:4][C:5]([CH3:6])([CH3:7])[O:8][O:9][H:12]`

`[O:10]=[O:11]` · X3Sigma_g-

### Modelling assumptions

One discrete initiator molecule represents the trace.

The UV spectrum permits peroxide photolysis.

### Declared endpoint

- chain · `[C]-[CH]([O;H0;+0]-[OH;+0])-[O;H0;+0]`

### Event ledger

1. **hν · Absorption · n→σ*** · ground → S* · 8, 9
2. **Homolysis ↔ recombination** · Excitation from step 1 · Break O8–O9 · O8 unpaired e⁻ 0→1 · O9 unpaired e⁻ 0→1
3. **Radical 3-centre relay** · Form O9–H13 · C2 implicit H 2→1 · C2 unpaired e⁻ 0→1 · O9 unpaired e⁻ 1→0
4. **Homolysis ↔ recombination** · Form C2–O10 · O10–O11 2→1 · C2 unpaired e⁻ 1→0 · O11 unpaired e⁻ 0→1 · O10–O11 triplet→∅
5. **Radical 3-centre relay** · Form O11–H17 · O11 unpaired e⁻ 1→0 · C15 implicit H 2→1 · C15 unpaired e⁻ 0→1

</details>
