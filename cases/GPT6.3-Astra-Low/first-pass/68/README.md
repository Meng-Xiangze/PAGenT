# 68 · Photooxidation of cellulose with tert-butyl hydroperoxide

[All cases](../README.md)  ·  [Operation record](record.json)  ·  [← 67](../67/README.md)  ·  [69 →](../69/README.md)

**Answered** · declared target matched · 14 requests

## Original question

A cellulose chain composed of β-1,4-linked glucopyranosyl units, each bearing hydroxyl groups at C2, C3 and C6, undergoes photo-oxidation under UV light in air. A discrete amount of tert-butyl hydroperoxide is already present as a peroxide photoinitiator and is not replenished. Propose a plausible elementary pathway that forms a hydroperoxide group (C–OOH) on a ring carbon of the sugar unit. The hydroperoxide must still be on the cellulose chain at the end.

## Retained pathway

![Retained events in sequence](path.svg)

Brackets with ‡ show proposed bond changes. Electronic labels describe the proposed states.

## First answer

A plausible pathway is **UV-initiated free-radical autoxidation of cellulose**, leading to a hydroperoxide at the **C5 ring carbon** of a glucopyranosyl unit, without breaking the cellulose backbone.

Let $`\mathrm{Cell{-}C_5H}`$ represent the reactive C5 site of a cellulose unit, with its other bonds left implicit.

## 1. Photoexcitation of tert-butyl hydroperoxide

The photoinitiator absorbs UV light, populating an excited state associated with the peroxide O–O bond.

$$
\mathrm{(CH_3)_3C{-}OOH}
\xrightarrow{h\nu}
\mathrm{[(CH_3)_3C{-}OOH]^*}
$$

This assumes that the incident UV spectrum overlaps the peroxide absorption band.

## 2. Homolytic cleavage of the peroxide bond

The excited hydroperoxide undergoes O–O bond homolysis, generating a tert-butoxyl radical and a hydroxyl radical.

$$
\mathrm{[(CH_3)_3C{-}OOH]^*}
\longrightarrow
\mathrm{(CH_3)_3CO^\bullet + {}^\bullet OH}
$$

The original photoinitiator molecule is consumed and **is not replenished**.

## 3. Hydrogen abstraction from cellulose

The hydroxyl radical abstracts a hydrogen atom from the C5 ring carbon.

$$
\mathrm{Cell{-}C_5H + {}^\bullet OH}
\longrightarrow
\mathrm{Cell{-}C_5^\bullet + H_2O}
$$

C5 is a plausible abstraction site because it is adjacent to the endocyclic ether oxygen, which can stabilize the resulting carbon-centred radical.

## 4. Addition of atmospheric oxygen

The cellulose carbon-centred radical captures molecular oxygen from air, producing a cellulose-bound peroxyl radical.

$$
\mathrm{Cell{-}C_5^\bullet + O_2}
\longrightarrow
\mathrm{Cell{-}C_5{-}OO^\bullet}
$$

This step establishes the carbon–oxygen bond of the desired hydroperoxide.

## 5. Hydrogen abstraction and hydroperoxide formation

The cellulose peroxyl radical abstracts a hydrogen atom from an accessible C–H site on a neighbouring cellulose chain.

$$
\begin{aligned}
&\mathrm{Cell{-}C_5{-}OO^\bullet
+ Cell'{-}C_5H}\\
&\quad\longrightarrow
\mathrm{\boxed{Cell{-}C_5{-}OOH}
+ Cell'{-}C_5^\bullet}
\end{aligned}
$$

This is a **radical propagation step**. It produces the requested hydroperoxide while generating another cellulose radical capable of continuing oxidation without additional photoinitiator.

## Overall structural transformation

$$
\boxed{
\mathrm{
Cell{-}C_5H
\xrightarrow[\text{air}]{UV,\;t\!-\!BuOOH}
Cell{-}C_5{-}OOH
}
}
$$

The local structural change at C5 is:

```text
       CH₂OH                       CH₂OH
         |                           |
  O₅ ── C₅ ── C₄       →     O₅ ── C₅ ── C₄
         |                           |
         H                          O─O─H
```

Both structures represent part of the intact glucopyranosyl ring.

### Verification of the requested endpoint

| Requirement | Result |
|---|---|
| Hydroperoxide attached directly to a ring carbon | ✓ C5–OOH |
| Hydroperoxide retained on cellulose | ✓ |
| Glucopyranosyl ring remains intact | ✓ |
| β-1,4-glycosidic backbone remains intact | ✓ |
| Original hydroxyl groups at C2, C3 and C6 retained | ✓ |
| Atmospheric oxygen incorporated | ✓ |
| No replenishment of tert-butyl hydroperoxide | ✓ |

The five elementary events have been structurally verified, including atom balance and radical bookkeeping. Both oxygen atoms of the newly formed hydroperoxide originate from atmospheric oxygen.

**The pathway stops at hydroperoxide formation.** Subsequent photolysis or decomposition of the cellulose hydroperoxide is deliberately excluded so that the required group remains on the chain. The pathway is chemically plausible, although its site selectivity, excited-state accessibility, spin dynamics and kinetic competition with other oxidation pathways are not established by structural verification alone.

<details>
<summary>Starting pool, declared endpoint and event ledger</summary>

### Starting pool

Submitted SMILES · `*O[C@@H]1O[C@H](CO)[C@@H](*)[C@H](O)[C@H]1O.O=O.CC(C)(C)OO`

Mapped structures in the initial material pool

`*[O:1][C@@H:2]1[O:3][C@H:4]([CH2:5][O:6][H:20])[C@@H:7](*)[C@H:8]([O:9][H:21])[C@H:10]1[O:11][H:22]`

`[O:12]=[O:13]` · X3Sigma_g-

`[CH3:14][C:15]([CH3:16])([CH3:17])[O:18][O:19][H:23]`

### Modelling assumptions

Use β-D-glucopyranose and one initial initiator molecule for a representative event.

### Declared endpoint

- chain · `[C;R]1(-[O;H0;+0]-[O;H1;+0])~*~*~*~*~*~1`

### Event ledger

1. **hν · Absorption · n→σ*** · ground → S* · 18, 19
2. **Homolysis ↔ recombination** · Excitation from step 1 · Break O18–O19 · O18 unpaired e⁻ 0→1 · O19 unpaired e⁻ 0→1
3. **Radical 3-centre relay** · Form O19–H24 · C4 implicit H 1→0 · C4 unpaired e⁻ 0→1 · O19 unpaired e⁻ 1→0
4. **Homolysis ↔ recombination** · Form C4–O12 · O12–O13 2→1 · C4 unpaired e⁻ 1→0 · O13 unpaired e⁻ 0→1 · O12–O13 triplet→∅
5. **Radical 3-centre relay** · Form O13–H39 · O13 unpaired e⁻ 1→0 · C28 implicit H 1→0 · C28 unpaired e⁻ 0→1

</details>
