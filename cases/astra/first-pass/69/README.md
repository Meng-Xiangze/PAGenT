# 69 · Photo-Fries rearrangement of polycarbonate in aqueous acetic acid

[All cases](../README.md)  ·  [Operation record](record.json)  ·  [← 68](../68/README.md)  ·  [70 →](../70/README.md)

**Answered** · declared target matched · 11 requests

## Original question

Bisphenol A polycarbonate is irradiated with ultraviolet light in the absence of oxygen, in contact with liquid water that contains acetic acid. Water and acetic acid are in unlimited supply. Propose a plausible elementary pathway for the photo-Fries rearrangement that forms a phenyl salicylate unit in the polymer. The phenyl salicylate unit must still be in the polymer at the end.

## Retained pathway

![Retained events in sequence](path.svg)

Brackets with ‡ show proposed bond changes. Electronic labels describe the proposed states.

## First answer

A plausible pathway is a **photo-Fries rearrangement through a geminate radical pair, followed by ortho recombination and water-assisted rearomatization**. This produces a phenyl salicylate linkage within the polycarbonate backbone without permanent chain scission.

## 1. Overall transformation

Let $`P_L`$ and $`P_R`$ represent the continuing bisphenol A polycarbonate chains on either side of the reacting carbonate linkage.

**Starting structure:**

$$
\mathrm{P_L{-}C_6H_4{-}O{-}C(=O){-}O{-}C_6H_4{-}P_R}
$$

$$
\underset{\mathrm{H_2O,\ CH_3COOH,\ no\ O_2}}
{\xrightarrow{\qquad h\nu\qquad}}
$$

**Rearranged structure:**

$$
\boxed{\mathrm{P_L{-}C_6H_3(OH){-}C(=O){-}O{-}C_6H_4{-}P_R}}
$$

The newly formed phenolic hydroxyl group is **ortho** to the ester carbonyl group, giving the characteristic phenyl salicylate structure.

## 2. Elementary mechanism

### Step 1 — UV photoexcitation

The carbonate chromophore absorbs a UV photon, producing an electronically excited state.

$$
\mathrm{Ar{-}O{-}C(=O){-}O{-}Ar'}
\xrightarrow{h\nu}
\mathrm{[Ar{-}O{-}C(=O){-}O{-}Ar']^*}
$$

Here, $`\mathrm{Ar}`$ and $`\mathrm{Ar'}`$ are polymer-bound aromatic groups.

An excitation with carbonyl $`n\rightarrow\pi^*`$ character is assumed for this proposed pathway.

### Step 2 — Photochemical homolytic cleavage

The excited carbonate undergoes homolytic cleavage of the bond between the phenoxy oxygen and the carbonate carbonyl carbon.

$$
\mathrm{[Ar{-}O{-}C(=O){-}O{-}Ar']^*}
\longrightarrow
\mathrm{Ar{-}O^\bullet}
+
\mathrm{{}^\bullet C(=O){-}O{-}Ar'}
$$

This generates a geminate radical pair consisting of:

- A **phenoxyl radical**.
- An **aryloxycarbonyl radical**.

The surrounding polymer matrix can restrict radical diffusion, allowing the two fragments to remain in close proximity.

The phenoxyl radical is resonance-delocalized, with radical character at the ortho and para ring positions. The ortho resonance contributor is used in the following step. Redistribution by resonance is not a separate elementary reaction.

### Step 3 — Ortho radical recombination

The aryloxycarbonyl radical recombines with an ortho carbon of the phenoxyl radical.

This forms a new carbon–carbon bond between:

- The original carbonate carbonyl carbon, **C6**.
- The ortho aromatic carbon, **C18**.

The resulting intermediate is a nonaromatic, substituted cyclohexadienone.

$$
\mathrm{ArO^\bullet + {}^\bullet C(=O)OAr'}
\longrightarrow
\mathrm{ortho\text{-}substituted\ cyclohexadienone}
$$

Both polymer fragments are now covalently reconnected. The new ester functionality is already present, but the phenolic ring has not yet regained aromaticity.

### Step 4 — Water-assisted rearomatization

A water molecule facilitates keto–enol tautomerization through a concerted six-centre proton relay.

The following changes occur simultaneously:

- Water accepts the hydrogen from the ortho carbon C18.
- Water donates one of its own hydrogens to the dienone oxygen O5.
- The C4–O5 double bond becomes a single bond.
- A C4=C18 double bond forms, restoring aromaticity.

$$
\mathrm{Cyclohexadienone + H_2O}
\longrightarrow
\mathrm{Phenyl\ salicylate\ unit + H_2O}
$$

Rearomatization provides a strong thermodynamic driving force. The water molecule is regenerated, although its hydrogen identity changes.

The final polymer segment is:

$$
\boxed{
\mathrm{P_L{-}C_6H_3(OH){-}C(=O){-}O{-}C_6H_4{-}P_R}
}
$$

## 3. Role of the reaction environment

| Component | Role in the proposed pathway |
|---|---|
| UV light | Initiates carbonate excitation and photochemical cleavage. |
| Absence of oxygen | Prevents molecular oxygen from trapping the radicals and diverting them into peroxyl chemistry. |
| Liquid water | Provides the proton shuttle for rearomatization. |
| Acetic acid | Provides an acidic environment and could assist proton-transfer chemistry, but is not consumed or explicitly required in this particular pathway. |
| Polymer matrix | Can favor cage recombination by restricting radical separation. |

## 4. Verification of the final product

The four elementary events have been structurally checked and the requested endpoint confirmed.

| Requirement | Result |
|---|---|
| UV absorption | One photon recorded |
| Original carbonate acyl–oxygen bond cleavage | Confirmed |
| New ortho carbon–carbon bond | Confirmed |
| Phenolic hydroxyl formation | Confirmed |
| Phenyl salicylate ester linkage | Confirmed |
| Both polymer-chain continuations retained | Confirmed |
| Net water consumption | None |
| Net acetic acid consumption | None |
| Oxygen required | No |
| Permanent chain scission | None |

**The phenyl salicylate unit remains covalently incorporated into the polymer backbone at the end of the pathway.** The mechanism stops at this first photo-Fries product, before any subsequent photorearrangement or hydrolysis.

The structural and electron bookkeeping checks establish consistency, not kinetic dominance. The precise excited-state accessibility, radical-pair spin evolution, cage recombination probability, and proton-transfer barrier remain unverified.

<details>
<summary>Starting pool, declared endpoint and event ledger</summary>

### Starting pool

Submitted SMILES · `*c1ccc(OC(=O)Oc2ccc(C(C)(C)*)cc2)cc1.O.CC(=O)O`

Mapped structures in the initial material pool

`*[c:1]1[cH:2][cH:3][c:4]([O:5][C:6](=[O:7])[O:8][c:9]2[cH:10][cH:11][c:12]([C:13](*)([CH3:14])[CH3:15])[cH:16][cH:17]2)[cH:18][cH:19]1`

`[O:20]([H:25])[H:26]`

`[CH3:21][C:22](=[O:23])[O:24][H:27]`

### Modelling assumptions

One molecule each represents unlimited water and acetic acid.

UV excites the polymer directly under oxygen-free conditions.

### Declared endpoint

- chain · `[OH]c1ccccc1C(=O)Oc2ccccc2`

### Event ledger

1. **hν · Absorption · n→π*** · ground → S* · 7, 6
2. **Radical 3-centre relay** · Excitation from step 1 · C4–O5 1→2 · C4–C18 2→1 · Break O5–C6 · C6–O7 1→2 · O7 unpaired e⁻ 1→0 · C18 unpaired e⁻ 0→1
3. **Homolysis ↔ recombination** · Form C6–C18 · C6 unpaired e⁻ 1→0 · C18 unpaired e⁻ 1→0
4. **6-centre cyclic concerted** · C4–O5 2→1 · C4–C18 1→2 · Form O5–H25 · Break O20–H25 · Form O20–H28 · C18 implicit H 1→0

</details>
