# 55 · Carboxylic acid formation from a PE hydroperoxide

[All cases](../README.md)  ·  [Operation record](record.json)  ·  [← 54](../54/README.md)  ·  [56 →](../56/README.md)

**Answered** · declared target matched · 11 requests

## Original question

Consider a polyethylene chain carrying one secondary hydroperoxide group, –CH2–CH(OOH)–CH2–, heated in humid air in the dark. Propose a plausible elementary pathway that forms a carboxylic acid group on the chain.

## Retained pathway

![Retained events in sequence](path.svg)

Brackets with ‡ show proposed bond changes. Electronic labels describe the proposed states.

## First answer

A plausible pathway is **thermal hydroperoxide decomposition followed by alkoxy-radical β-scission and radical termination**, producing a carboxylic acid at a newly formed polyethylene chain end.

Let $`P`$ and $`P'`$ represent the remaining polyethylene chain segments.

### Step 1. Thermal homolysis of the hydroperoxide

Heating causes homolytic cleavage of the relatively weak O–O bond:

$$
\mathrm{P{-}CH_2{-}CH(OOH){-}CH_2{-}P'}
\xrightarrow{\Delta}
\mathrm{P{-}CH_2{-}CH(O^\bullet){-}CH_2{-}P'}
+\mathrm{{}^\bullet OH}
$$

This generates a secondary alkoxy radical and a hydroxyl radical. No light is required.

### Step 2. β-Scission of the alkoxy radical

The alkoxy radical undergoes backbone C–C bond cleavage, accompanied by carbonyl formation:

$$
\mathrm{P{-}CH_2{-}CH(O^\bullet){-}CH_2{-}P'}
\rightarrow
\mathrm{P{-}CH_2{-}CHO}
+
\mathrm{{}^\bullet CH_2{-}P'}
$$

This produces an **aldehyde chain end** and a primary carbon-centered macroradical.

### Step 3. Abstraction of the aldehydic hydrogen

The newly formed macroradical can abstract the relatively weak aldehydic hydrogen from the neighboring fragment:

$$
\mathrm{P{-}CH_2{-}CHO}
+
\mathrm{{}^\bullet CH_2{-}P'}
\rightarrow
\mathrm{P{-}CH_2{-}C^\bullet{=}O}
+
\mathrm{CH_3{-}P'}
$$

An acyl radical and a saturated polyethylene chain end are formed.

### Step 4. Radical recombination to form the carboxylic acid

The acyl radical recombines with the hydroxyl radical generated in Step 1:

$$
\mathrm{P{-}CH_2{-}C^\bullet{=}O}
+
\mathrm{{}^\bullet OH}
\rightarrow
\boxed{\mathrm{P{-}CH_2{-}C(=O)OH}}
$$

This termination step produces the desired carboxylic acid group.

### Overall reaction

$$
\boxed{
\mathrm{P{-}CH_2{-}CH(OOH){-}CH_2{-}P'}
\xrightarrow{\Delta}
\mathrm{P{-}CH_2{-}COOH}
+
\mathrm{CH_3{-}P'}
}
$$

### Mechanistic considerations

- **Heat:** initiates peroxide O–O homolysis.
- **Darkness:** excludes photochemical initiation but does not prevent thermal radical chemistry.
- **Oxygen:** can compete by trapping carbon-centered and acyl radicals, leading to further autoxidation.
- **Humidity:** water is available but is not stoichiometrically required in this particular pathway.
- **Chain degradation:** formation of the acid is accompanied by backbone scission and a decrease in molecular weight.

**All four elementary steps have been structurally verified**, including atom conservation, radical bookkeeping, and formation of the chain-bound neutral carboxylic acid. Both oxygen atoms in the acid originate from the original hydroperoxide.

The main kinetic uncertainty is whether the hydroxyl radical remains available long enough for Step 4 and whether Step 3 occurs before oxygen trapping. Thus, this is a plausible local radical pathway, not a demonstration that it is the dominant mechanism in humid air.

<details>
<summary>Starting pool, declared endpoint and event ledger</summary>

### Starting pool

Submitted SMILES · `*CC(OO)C*.O=O.O`

Mapped structures in the initial material pool

`*[CH2:1][CH:2]([O:3][O:4][H:9])[CH2:5]*`

`[O:6]=[O:7]` · X3Sigma_g-

`[O:8]([H:10])[H:11]`

### Modelling assumptions

The hydroperoxide is isolated on an otherwise linear chain.

Humidity supplies water without implying bulk aqueous solution.

### Declared endpoint

- chain · `[#6]-[CX3](=[OX1])-[OH1+0]`

### Event ledger

1. **Homolysis ↔ recombination** · Break O3–O4 · O3 unpaired e⁻ 0→1 · O4 unpaired e⁻ 0→1
2. **Radical 3-centre relay** · C2–O3 1→2 · Break C2–C5 · O3 unpaired e⁻ 1→0 · C5 unpaired e⁻ 0→1
3. **Radical 3-centre relay** · Form C5–H12 · C2 implicit H 1→0 · C2 unpaired e⁻ 0→1 · C5 unpaired e⁻ 1→0
4. **Homolysis ↔ recombination** · Form C2–O4 · C2 unpaired e⁻ 1→0 · O4 unpaired e⁻ 1→0

</details>
