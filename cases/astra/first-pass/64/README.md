# 64 · Norrish type I cleavage of PET

[All cases](../README.md)  ·  [Operation record](record.json)  ·  [← 63](../63/README.md)  ·  [65 →](../65/README.md)

**Answered** · declared target matched · 49 requests

## Original question

Consider poly(ethylene terephthalate) (PET) exposed to light in air. Propose a plausible sequence of elementary reactions that releases free terephthalic acid. The pathway must include a Norrish type I cleavage.

## Retained pathway

![Retained events in sequence](path.svg)

Brackets with ‡ show proposed bond changes. Electronic labels describe the proposed states.

## First answer

A plausible pathway is **Norrish type I photolysis followed by photooxidation, Norrish type II chain scission, and peroxide decomposition**, ultimately releasing free terephthalic acid (TPA).

The key is that both ester linkages surrounding the **same terephthalate unit** must be cleaved while preserving its aromatic ring and both carboxyl carbons.

Assume that the incident light contains UV radiation absorbed by PET and that atmospheric oxygen is available.

## 1. Starting PET structure

Consider the following segment of PET:

$$
\mathrm{
P-O-CH_2-CH_2-O-C(O)-C_6H_4-C(O)-O-CH_2-CH_2-O-P'
}
$$

where $`P`$ and $`P'`$ represent the remaining polymer chains, and the aromatic ring is para-substituted.

## 2. Norrish type I cleavage

**Step 1 — Photoexcitation**

An ester carbonyl absorbs a UV photon, promoting a nonbonding electron into an antibonding orbital:

$$
\mathrm{Ar-C(=O)-OR}
\xrightarrow{h\nu}
\mathrm{[Ar-C(=O)-OR]^*}
$$

**Step 2 — Homolytic α-cleavage**

The excited ester undergoes Norrish type I cleavage of the acyl–oxygen bond:

$$
\mathrm{[Ar-C(=O)-OR]^*}
\longrightarrow
\mathrm{Ar-C^{\bullet}(=O)+{}^{\bullet}OR}
$$

This produces:

- An **aroyl radical** on the terephthalate-containing fragment.
- An **alkoxy radical** on the ethylene glycol-containing fragment.

The first polymer-chain scission has now occurred.

## 3. Reaction with atmospheric oxygen

**Step 3 — Oxygen addition**

The aroyl radical reacts with molecular oxygen to form an acylperoxyl radical:

$$
\mathrm{Ar-C^{\bullet}(=O)+O_2}
\longrightarrow
\mathrm{Ar-C(=O)-OO^{\bullet}}
$$

**Step 4 — Radical disproportionation**

Hydrogen transfer from the alkoxy radical fragment to the acylperoxyl radical produces a peroxycarboxylic acid and an aldehyde chain end:

$$
\begin{aligned}
&\mathrm{Ar-C(=O)-OO^{\bullet}}
+\mathrm{{}^{\bullet}O-CH_2-CH_2-O-P}\\
&\longrightarrow
\mathrm{Ar-C(=O)-OOH}
+\mathrm{OHC-CH_2-O-P}
\end{aligned}
$$

The terephthalate-containing intermediate is now:

$$
\boxed{
\mathrm{HOO-C(=O)-C_6H_4-C(=O)-O-CH_2-CH_2-O-P'}
}
$$

It is still attached to the polymer through its second ester linkage.

## 4. Norrish type II cleavage of the second ester

**Step 5 — Photoexcitation**

The remaining ester carbonyl absorbs another UV photon.

**Step 6 — Intramolecular γ-hydrogen abstraction**

The excited carbonyl oxygen abstracts a γ-hydrogen through a six-membered transition-state arrangement, generating a 1,4-biradical.

Let $`X=\mathrm{HOO-C(=O)-C_6H_4}`$. Then:

$$
\begin{aligned}
&\mathrm{[X-C(=O)-O-CH_2-CH_2-O-P']^*}\\
&\longrightarrow
\mathrm{X-C^{\bullet}(OH)-O-CH_2-CH^{\bullet}-O-P'}
\end{aligned}
$$

**Step 7 — β-Scission of the biradical**

Fragmentation produces a carboxylic acid group and a vinyl ester polymer chain end:

$$
\begin{aligned}
&\mathrm{X-C^{\bullet}(OH)-O-CH_2-CH^{\bullet}-O-P'}\\
&\longrightarrow
\mathrm{X-C(=O)-OH}
+\mathrm{CH_2=CH-O-P'}
\end{aligned}
$$

The aromatic species is now completely detached from the polymer:

$$
\boxed{
\mathrm{HOO-C(=O)-C_6H_4-C(=O)-OH}
}
$$

This is the **monoperoxyacid derivative of terephthalic acid**, not yet terephthalic acid itself.

## 5. Conversion of the peroxyacid into terephthalic acid

**Step 8 — Photoexcitation of the peroxide bond**

The weak peroxide O–O bond undergoes electronic excitation:

$$
\mathrm{-C(=O)-OOH}
\xrightarrow{h\nu}
\mathrm{[-C(=O)-OOH]^*}
$$

**Step 9 — O–O homolysis**

$$
\begin{aligned}
&\mathrm{[HOO-C(=O)-C_6H_4-COOH]^*}\\
&\longrightarrow
\mathrm{{}^{\bullet}O-C(=O)-C_6H_4-COOH}
+\mathrm{{}^{\bullet}OH}
\end{aligned}
$$

**Step 10 — Hydrogen abstraction**

The resulting aroyloxy radical abstracts the aldehydic hydrogen from the aldehyde chain end formed in step 4:

$$
\begin{aligned}
&\mathrm{{}^{\bullet}O-C(=O)-C_6H_4-COOH}
+\mathrm{OHC-CH_2-O-P}\\
&\longrightarrow
\mathrm{HOOC-C_6H_4-COOH}
+\mathrm{{}^{\bullet}C(=O)-CH_2-O-P}
\end{aligned}
$$

This gives the desired product:

$$
\boxed{\mathrm{HOOC-C_6H_4-COOH}}
$$

**Free terephthalic acid ($`\mathrm{C_8H_6O_4}`$).**

## Overall mechanistic summary

| Steps | Process | Chemical consequence |
|---|---|---|
| 1–2 | Norrish type I cleavage | First chain scission and formation of an aroyl radical |
| 3–4 | Oxygen addition and disproportionation | Formation of a peroxyacid group |
| 5–7 | Norrish type II cleavage | Second chain scission and formation of a carboxylic acid group |
| 8–9 | Peroxide photolysis | Formation of an aroyloxy radical |
| 10 | Hydrogen abstraction | Release of free terephthalic acid |

The proposed sequence has been checked for atom conservation, charge balance, radical bookkeeping, the required Norrish type I bond cleavage, and the formation of one independent molecule of terephthalic acid. It comprises ten elementary events, including three photon absorptions.

**Mechanistic qualification:** This is a chemically plausible proposed pathway, not a demonstration that it is the dominant PET photodegradation mechanism. Radical disproportionation, excited-state accessibility, and hydrogen abstraction competing with aroyloxy radical decarboxylation remain kinetic uncertainties. No water or external hydrolysis reagent is required in this particular proposal.

<details>
<summary>Starting pool, declared endpoint and event ledger</summary>

### Starting pool

Submitted SMILES · `*OCCOC(=O)c1ccc(C(=O)*)cc1.O=O`

Mapped structures in the initial material pool

`*[O:1][CH2:2][CH2:3][O:4][C:5](=[O:6])[c:7]1[cH:8][cH:9][c:10]([C:11](*)=[O:12])[cH:13][cH:14]1`

`[O:15]=[O:16]` · X3Sigma_g-

### Modelling assumptions

Light includes UV absorbed by PET.

Air supplies oxygen; no water is assumed.

### Declared endpoint

- cleaved · `[c:1]-[C:2](=O)-[O:3]`
- free · `OC(=O)c1ccc(C(=O)O)cc1`

### Event ledger

1. **hν · Absorption · n→π*** · ground → S* · 17, 18
2. **Radical 3-centre relay** · Excitation from step 1 · O17–C18 1→2 · Break C18–O19 · O17 unpaired e⁻ 1→0 · O19 unpaired e⁻ 0→1
3. **Homolysis ↔ recombination** · O15–O16 2→1 · Form O15–C18 · O16 unpaired e⁻ 0→1 · C18 unpaired e⁻ 1→0 · O15–O16 triplet→∅
4. **Radical 3-centre relay** · Form O16–H45 · O19–C20 1→2 · O16 unpaired e⁻ 1→0 · O19 unpaired e⁻ 1→0 · C20 implicit H 2→1
5. **hν · Absorption · n→π*** · ground → S* · 28, 27
6. **Radical 3-centre relay** · Excitation from step 5 · Form O28–H46 · O28 unpaired e⁻ 1→0 · C34 implicit H 2→1 · C34 unpaired e⁻ 0→1
7. **Radical 3-centre relay** · C27–O36 1→2 · C34–C35 1→2 · Break C35–O36 · C27 unpaired e⁻ 1→0 · C34 unpaired e⁻ 1→0
8. **hν · Absorption · n→σ*** · ground → S* · 15, 16
9. **Homolysis ↔ recombination** · Excitation from step 8 · Break O15–O16 · O15 unpaired e⁻ 0→1 · O16 unpaired e⁻ 0→1
10. **Radical 3-centre relay** · Form O15–H47 · O15 unpaired e⁻ 1→0 · C20 implicit H 1→0 · C20 unpaired e⁻ 0→1

</details>
