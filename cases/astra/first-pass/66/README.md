# 66 · Peroxide-initiated photooxidation of polyisoprene

[All cases](../README.md)  ·  [Operation record](record.json)  ·  [← 65](../65/README.md)  ·  [67 →](../67/README.md)

**Answered** · declared target matched · 14 requests

## Original question

Polyisoprene, repeating unit –CH2–C(CH3)=CH–CH2–, undergoes photo-oxidation under UV light in air. A hydroperoxide group is already present on the chain as the starting point for the photochemistry. Propose a plausible elementary pathway that forms an allylic hydroperoxide group (C–OOH) on the polyisoprene chain. The hydroperoxide must still be on the chain at the end.

## Retained pathway

![Retained events in sequence](path.svg)

Brackets with ‡ show proposed bond changes. Electronic labels describe the proposed states.

## First answer

A plausible mechanism is **UV-initiated radical autoxidation of polyisoprene**, involving photolysis of a pre-existing hydroperoxide, allylic hydrogen abstraction, oxygen addition, and hydrogen abstraction by a peroxyl radical.

Assume the pre-existing hydroperoxide is located on one of the allylic methylene carbons.

## Step 1. Photoexcitation of the hydroperoxide

The existing hydroperoxide absorbs UV radiation, exciting an oxygen lone-pair electron into the O–O antibonding orbital ($`n\rightarrow\sigma^*`$).

$$
\mathrm{P{-}OOH \xrightarrow{h\nu} (P{-}OOH)^*}
$$

Here, P represents a polymer-bound carbon framework.

## Step 2. Homolytic cleavage of the O–O bond

The excited hydroperoxide undergoes homolysis, generating a polymer-bound alkoxyl radical and a hydroxyl radical.

$$
\mathrm{(P{-}OOH)^* \longrightarrow P{-}O^\bullet
+ {}^\bullet OH}
$$

Explicitly:

```text
–CH(OOH)–C(CH₃)=CH–CH₂–
             ↓ photolysis
–CH(O•)–C(CH₃)=CH–CH₂–  +  •OH
```

This is the **radical initiation** process.

## Step 3. Allylic hydrogen abstraction

The hydroxyl radical abstracts a hydrogen atom from an allylic methylene group, forming water and a resonance-stabilized allylic carbon radical.

```text
–CH(O•)–C(CH₃)=CH–CH₂–  +  •OH
             ↓
–CH(O•)–C(CH₃)=CH–CH•–  +  H₂O
```

Allylic hydrogen abstraction is plausible because the resulting carbon-centered radical is stabilized by resonance with the adjacent double bond.

## Step 4. Addition of molecular oxygen

The allylic carbon radical reacts with molecular oxygen from air to form a polymer-bound peroxyl radical.

```text
–CH(O•)–C(CH₃)=CH–CH•–  +  O₂
             ↓
–CH(O•)–C(CH₃)=CH–CH(OO•)–
```

In general:

$$
\mathrm{P^\bullet + O_2 \longrightarrow P{-}OO^\bullet}
$$

## Step 5. Hydroperoxide formation (propagation)

The peroxyl radical abstracts an allylic hydrogen atom from a neighboring polyisoprene chain, represented by $`\mathrm{P'{-}H}`$.

$$
\mathrm{P{-}OO^\bullet + P'{-}H
\longrightarrow P{-}OOH + P'^\bullet}
$$

Explicitly:

```text
–CH(O•)–C(CH₃)=CH–CH(OO•)–  +  P′–H
             ↓
–CH(O•)–C(CH₃)=CH–CH(OOH)–  +  P′•
```

This generates a **new allylic hydroperoxide** while propagating the radical chain reaction.

## Final product

The resulting oxidized polymer segment is:

$$
\boxed{
\mathrm{-CH(O^\bullet)-C(CH_3)=CH-CH(OOH)-}
}
$$

The newly formed hydroperoxide satisfies all the requested structural conditions:

- **Allylic position:** The carbon bearing –OOH is adjacent to the C=C double bond.
- **Chain retention:** The –OOH group remains covalently attached to the polymer backbone.
- **Oxygen incorporation:** Both oxygen atoms of the new hydroperoxide originate from atmospheric molecular oxygen.
- **Backbone preservation:** No polymer backbone scission is required.
- **Hydroperoxide retention:** The pathway stops before further photolysis of the newly formed hydroperoxide.

The original alkoxyl radical and the newly generated neighboring-chain radical remain available for subsequent reactions.

**Verification:** The five elementary events, including one photon absorption, were structurally confirmed with atom and electron bookkeeping. The proposed pathway is chemically plausible, although wavelength-dependent excitation, radical spin dynamics, and competing reaction rates remain unverified.

<details>
<summary>Starting pool, declared endpoint and event ledger</summary>

### Starting pool

Submitted SMILES · `*C(OO)C(C)=CC*.O=O`

Mapped structures in the initial material pool

`*[CH:1]([O:2][O:3][H:10])[C:4]([CH3:5])=[CH:6][CH2:7]*`

`[O:8]=[O:9]` · X3Sigma_g-

### Modelling assumptions

The initial hydroperoxide replaces one H on the first allylic methylene of one repeat only.

The final chain must bear a newly formed allylic hydroperoxide, not necessarily the original O–O bond.

### Declared endpoint

- chain · `C=C-[CX4]-[O+0H0]-[O+0H1]`

### Event ledger

1. **hν · Absorption · n→σ*** · ground → S* · 2, 3
2. **Homolysis ↔ recombination** · Excitation from step 1 · Break O2–O3 · O2 unpaired e⁻ 0→1 · O3 unpaired e⁻ 0→1
3. **Radical 3-centre relay** · Form O3–H11 · O3 unpaired e⁻ 1→0 · C7 implicit H 2→1 · C7 unpaired e⁻ 0→1
4. **Homolysis ↔ recombination** · Form C7–O8 · O8–O9 2→1 · C7 unpaired e⁻ 1→0 · O9 unpaired e⁻ 0→1 · O8–O9 triplet→∅
5. **Radical 3-centre relay** · Form O9–H17 · O9 unpaired e⁻ 1→0 · C12 implicit H 2→1 · C12 unpaired e⁻ 0→1

</details>
