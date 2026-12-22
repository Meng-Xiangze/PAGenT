# 45 · PE oxidation initiated by tert-butyl hydroperoxide

[All cases](../README.md)  ·  [Operation record](record.json)  ·  [← 44](../44/README.md)  ·  [46 →](../46/README.md)

**Answered** · declared target matched · 12 requests

## Original question

An unoxidized polyethylene article is kept in heated air next to an unlimited supply of tert-butyl hydroperoxide. Propose a plausible elementary pathway by which tert-butyl hydroperoxide leads to a hydroperoxide group on the polyethylene chain.

## Retained pathway

![Retained events in sequence](path.svg)

Brackets with ‡ show proposed bond changes. Electronic labels describe the proposed states.

## First answer

A plausible pathway is **free-radical-initiated autoxidation of polyethylene**, in which tert-butyl hydroperoxide (TBHP) acts as both a radical initiator and a hydrogen-atom donor.

Let:
- $`\mathrm{P-H}`$ represent a polyethylene backbone site.
- $`\mathrm{P^\bullet}`$ represent a polyethylene macroradical.
- $`\mathrm{tBuOOH}`$ represent tert-butyl hydroperoxide, $`\mathrm{(CH_3)_3COOH}`$.

### Step 1. Thermal initiation

Heating causes homolytic cleavage of the relatively weak O–O bond in tert-butyl hydroperoxide:

$$
\mathrm{tBuOOH \xrightarrow{\Delta} tBuO^\bullet + {}^\bullet OH}
$$

This generates a tert-butoxyl radical and a hydroxyl radical.

### Step 2. Hydrogen abstraction from polyethylene

The hydroxyl radical abstracts a hydrogen atom from a polyethylene backbone methylene group:

$$
\mathrm{{}^\bullet OH + P-H \rightarrow H_2O + P^\bullet}
$$

Structurally,

$$
\mathrm{
{-}CH_2{-}CH_2{-}CH_2{-}
+ {}^\bullet OH
\rightarrow
{-}CH_2{-}CH^\bullet{-}CH_2{-}
+ H_2O
}
$$

This creates a carbon-centred polyethylene macroradical.

### Step 3. Oxygen addition

The polyethylene macroradical reacts with molecular oxygen from the surrounding air to form a polymer peroxyl radical:

$$
\mathrm{P^\bullet + O_2 \rightarrow POO^\bullet}
$$

$$
\mathrm{
{-}CH_2{-}CH^\bullet{-}CH_2{-}
+ O_2
\rightarrow
{-}CH_2{-}CH(OO^\bullet){-}CH_2{-}
}
$$

### Step 4. Hydroperoxide formation

The polymer peroxyl radical abstracts the hydroperoxidic hydrogen from another molecule of tert-butyl hydroperoxide:

$$
\mathrm{POO^\bullet + tBuOOH
\rightarrow POOH + tBuOO^\bullet}
$$

Consequently, the polyethylene chain acquires the desired hydroperoxide functionality:

$$
\boxed{\mathrm{{-}CH_2{-}CH(OOH){-}CH_2{-}}}
$$

This hydrogen exchange is plausible given the excess TBHP, although it may be reversible.

### Overall pathway

$$
\mathrm{
P-H
\xrightarrow[\text{H abstraction}]{{}^\bullet OH}
P^\bullet
\xrightarrow{O_2}
POO^\bullet
\xrightarrow{tBuOOH}
POOH
}
$$

**The important distinction is that both oxygen atoms of the newly formed polyethylene hydroperoxide originate from atmospheric oxygen**, whereas the terminal hydrogen originates from a second TBHP molecule in this pathway.

All four elementary steps have been checked for atom balance, charge balance, radical bookkeeping and formation of the requested chain-bound hydroperoxide. Their kinetic dominance is not established; the pathway assumes sufficient heating and access of TBHP and oxygen to the polyethylene surface.

<details>
<summary>Starting pool, declared endpoint and event ledger</summary>

### Starting pool

Submitted SMILES · `*CC*.O=O.CC(C)(C)OO`

Mapped structures in the initial material pool

`*[CH2:1][CH2:2]*`

`[O:3]=[O:4]` · X3Sigma_g-

`[CH3:5][C:6]([CH3:7])([CH3:8])[O:9][O:10][H:11]`

### Modelling assumptions

The hydroperoxide and oxygen can reach the polymer surface.

Heating is sufficient for some peroxide decomposition.

### Declared endpoint

- chain · `[CH]-[O;H0]-[OH]`

### Event ledger

1. **Homolysis ↔ recombination** · Break O9–O10 · O9 unpaired e⁻ 0→1 · O10 unpaired e⁻ 0→1
2. **Radical 3-centre relay** · Form O10–H12 · C1 implicit H 2→1 · C1 unpaired e⁻ 0→1 · O10 unpaired e⁻ 1→0
3. **Homolysis ↔ recombination** · Form C1–O3 · O3–O4 2→1 · C1 unpaired e⁻ 1→0 · O4 unpaired e⁻ 0→1 · O3–O4 triplet→∅
4. **Radical 3-centre relay** · Form O4–H19 · Break O18–H19 · O4 unpaired e⁻ 1→0 · O18 unpaired e⁻ 0→1

</details>
