# 82 · Photoinduced superoxide formation by a PE ketone

[All cases](../README.md)  ·  [Operation record](record.json)  ·  [← 81](../81/README.md)  ·  [83 →](../83/README.md)

**Answered** · declared target matched · 9 requests

## Original question

A polyethylene chain containing one isolated in-chain ketone group, –CH2–C(=O)–CH2–, is irradiated with UV light in air. Oxygen is in unlimited supply. Propose a plausible elementary pathway that forms superoxide anion (O₂•⁻). The superoxide anion must be present at the end.

## Retained pathway

![Retained events in sequence](path.svg)

Brackets with ‡ show proposed bond changes. Electronic labels describe the proposed states.

## First answer

A possible pathway is **photoinduced single-electron transfer (SET)** from the ketone-containing polyethylene chain to molecular oxygen, producing a polymer radical cation and a superoxide radical anion.

Let $`P`$ and $`P'`$ represent the remaining polyethylene chain segments.

### Step 1. Photoexcitation of the ketone–oxygen encounter complex

Molecular oxygen approaches the carbonyl group. Absorption of a sufficiently energetic UV photon prepares a charge-transfer (CT) excited state.

$$
\begin{aligned}
&[\mathrm{P{-}CH_2{-}C(=O){-}CH_2{-}P'
\cdots {}^3O_2}]\\
&\qquad\xrightarrow{h\nu}
[\mathrm{P{-}CH_2{-}C(=O){-}CH_2{-}P'
\cdots O_2}]_{\mathrm{CT}}^{*}
\end{aligned}
$$

The carbonyl oxygen acts as the electron donor, while molecular oxygen acts as the electron acceptor.

### Step 2. Single-electron transfer and radical-ion pair formation

The excited state evolves into a radical-ion pair through electron transfer to oxygen.

$$
\begin{aligned}
&[\mathrm{P{-}CH_2{-}C(=O){-}CH_2{-}P'
\cdots O_2}]_{\mathrm{CT}}^{*}\\
&\qquad\longrightarrow
\mathrm{P{-}CH_2{-}C(=O^{\bullet+}){-}CH_2{-}P'}
+\boxed{\mathrm{O_2^{\bullet-}}}
\end{aligned}
$$

The oxygen reduction half-reaction is:

$$
\mathrm{O_2+e^-\longrightarrow O_2^{\bullet-}}
$$

The transferred electron occupies an antibonding $`\pi^*`$ orbital of molecular oxygen, producing superoxide.

### Overall reaction

$$
\boxed{
\mathrm{P{-}CH_2{-}C(=O){-}CH_2{-}P'+O_2}
\xrightarrow{h\nu}
\mathrm{P{-}CH_2{-}C(=O^{\bullet+}){-}CH_2{-}P'}
+\mathrm{O_2^{\bullet-}}
}
$$

### Pathway verification

| Requirement | Result |
|---|---|
| UV photon absorption | ✓ One photon |
| Elementary steps | 2 |
| Superoxide formed | ✓ |
| Superoxide present at the endpoint | ✓ |
| Atom and charge conservation | ✓ |
| Additional reagents required | None |
| Polyethylene backbone retained | ✓ |

**Important mechanistic qualification:** This is a conditional photochemical pathway. It requires UV radiation capable of accessing the ketone–oxygen charge-transfer state. Ordinary ketone $`n\rightarrow\pi^*`$ absorption does not by itself establish that this electron transfer is energetically accessible. Moreover, the low dielectric constant of polyethylene disfavors separated ions, so a transient contact radical-ion pair is more plausible than freely separated ions, and rapid back-electron transfer may compete.

The pathway has been structurally verified to produce and retain **$`\mathrm{O_2^{\bullet-}}`$** at the endpoint, but its excitation accessibility, spin evolution, and kinetic competitiveness remain unverified.

<details>
<summary>Starting pool, declared endpoint and event ledger</summary>

### Starting pool

Submitted SMILES · `*CC(=O)C*.O=O`

Mapped structures in the initial material pool

`*[CH2:1][C:2](=[O:3])[CH2:4]*`

`[O:5]=[O:6]` · X3Sigma_g-

### Modelling assumptions

The UV spectrum overlaps ketone absorption.

No added solvent or electron donor is assumed.

### Declared endpoint

- free · `[O-][O]`
- present · `[O-][O]`

### Event ledger

1. **hν · Absorption · CT** · ground → * · 3, 5
2. **Single-electron transfer** · Excitation from step 1 · O5–O6 2→1 · O3 charge 0→1 · O3 unpaired e⁻ 0→1 · O5 charge 0→-1 · O6 unpaired e⁻ 0→1 · O5–O6 triplet→∅

</details>
