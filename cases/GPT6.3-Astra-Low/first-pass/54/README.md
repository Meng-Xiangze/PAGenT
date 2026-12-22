# 54 · Oxidative PP scission to a ketone end

[All cases](../README.md)  ·  [Operation record](record.json)  ·  [← 53](../53/README.md)  ·  [55 →](../55/README.md)

**Answered** · declared target matched · 12 requests

## Original question

Consider isotactic polypropylene heated in air, without irradiation. Propose a plausible reaction pathway in which the polymer backbone breaks and forms a ketone end group.

## Retained pathway

![Retained events in sequence](path.svg)

Brackets with ‡ show proposed bond changes. Electronic labels describe the proposed states.

## First answer

A plausible pathway is **thermo-oxidative degradation of isotactic polypropylene through hydroperoxide formation, followed by alkoxy radical β-scission**. This mechanism produces backbone cleavage and a methyl ketone end group without requiring irradiation.

Let $`P`$ and $`P'`$ represent the remaining portions of the polymer chain.

### Step 1. Thermal initiation — hydrogen abstraction

Polypropylene contains tertiary C–H bonds, which are more susceptible to hydrogen abstraction than primary or secondary C–H bonds.

At sufficiently high temperatures, a possible initiation event is hydrogen abstraction by molecular oxygen:

$$
\begin{aligned}
&\mathrm{P{-}CH_2{-}CH(CH_3){-}CH_2{-}P' + O_2}\\
&\xrightarrow{\Delta}
\mathrm{P{-}CH_2{-}C^{\bullet}(CH_3){-}CH_2{-}P'
+ HOO^{\bullet}}
\end{aligned}
$$

This produces a tertiary polymer radical and a hydroperoxyl radical.

### Step 2. Hydroperoxide formation

The two radicals can recombine, provided their spin states permit association, to form a tertiary polymer hydroperoxide:

$$
\begin{aligned}
&\mathrm{P{-}CH_2{-}C^{\bullet}(CH_3){-}CH_2{-}P'
+ HOO^{\bullet}}\\
&\longrightarrow
\mathrm{P{-}CH_2{-}C(CH_3)(OOH){-}CH_2{-}P'}
\end{aligned}
$$

### Step 3. Thermal decomposition of the hydroperoxide

Heating causes homolytic cleavage of the relatively weak O–O bond, generating a tertiary alkoxy radical and a hydroxyl radical:

$$
\begin{aligned}
&\mathrm{P{-}CH_2{-}C(CH_3)(OOH){-}CH_2{-}P'}\\
&\xrightarrow{\Delta}
\mathrm{P{-}CH_2{-}C(CH_3)(O^{\bullet}){-}CH_2{-}P'
+ {}^{\bullet}OH}
\end{aligned}
$$

### Step 4. β-Scission — backbone cleavage and ketone formation

This is the **key chain-breaking step**. The alkoxy radical undergoes β-scission, in which an adjacent backbone C–C bond breaks while a carbonyl double bond forms.

$$
\begin{aligned}
&\mathrm{P{-}CH_2{-}C(CH_3)(O^{\bullet}){-}CH_2{-}P'}\\
&\xrightarrow{\beta\text{-scission}}
\underbrace{\mathrm{P{-}CH_2{-}C(=O){-}CH_3}}
_{\text{Methyl ketone end group}}
+
\underbrace{\mathrm{{}^{\bullet}CH_2{-}P'}}
_{\text{Polymer radical}}
\end{aligned}
$$

The formation of a strong carbonyl bond provides a driving force for this fragmentation.

### Overall outcome

| Feature | Result |
|---|---|
| Degradation mechanism | Thermo-oxidative radical degradation |
| Key intermediate | Tertiary alkoxy radical |
| Backbone-breaking reaction | β-Scission |
| New functional group | Methyl ketone, $`\mathrm{-C(=O)CH_3}`$ |
| Other chain end | Primary carbon-centered radical |
| Molecular weight | Decreases |
| Irradiation required | No |

**Mechanistic qualification:** Direct hydrogen abstraction by molecular oxygen is energetically demanding, and radical-pair recombination depends on spin coupling. In practical polypropylene thermal aging, pre-existing hydroperoxides and radical-chain autoxidation commonly contribute to initiation and hydroperoxide accumulation. The hydroperoxide decomposition and subsequent β-scission are the central features of the proposed degradation pathway.

The four-step pathway has been structurally verified for atom balance, backbone C–C bond cleavage and formation of the methyl ketone chain end. This verification does not establish activation barriers or kinetic dominance.

<details>
<summary>Starting pool, declared endpoint and event ledger</summary>

### Starting pool

Submitted SMILES · `*C[C@H](C)*.O=O`

Mapped structures in the initial material pool

`*[CH2:1][C@@H:2](*)[CH3:3]`

`[O:4]=[O:5]` · X3Sigma_g-

### Modelling assumptions

A regular head-to-tail chain repeats the same stereochemical orientation.

The ketone end is interpreted as a methyl ketone.

### Declared endpoint

- cleaved · `[CH2:1]-[CH:2]([CH3])`
- chain · `[CH2]-[C](=[O])-[CH3]`

### Event ledger

1. **Radical 3-centre relay** · O4–O5 2→1 · Form O4–H9 · C2 implicit H 1→0 · C2 unpaired e⁻ 0→1 · O5 unpaired e⁻ 0→1 · O4–O5 triplet→∅
2. **Homolysis ↔ recombination** · Form C2–O5 · C2 unpaired e⁻ 1→0 · O5 unpaired e⁻ 1→0
3. **Homolysis ↔ recombination** · Break O4–O5 · O4 unpaired e⁻ 0→1 · O5 unpaired e⁻ 0→1
4. **Radical 3-centre relay** · C2–O5 1→2 · Break C2–C8 · O5 unpaired e⁻ 1→0 · C8 unpaired e⁻ 0→1

</details>
