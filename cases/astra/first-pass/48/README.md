# 48 · Oxidation next to an ether oxygen in PEO

[All cases](../README.md)  ·  [Operation record](record.json)  ·  [← 47](../47/README.md)  ·  [49 →](../49/README.md)

**Answered** · declared target matched · 11 requests

## Original question

Poly(ethylene oxide), with the repeating unit –CH2CH2–O–, undergoes thermo-oxidative aging in air, in the dark. Propose a plausible elementary pathway that forms a hydroperoxide group (C–OOH) on a CH2 carbon next to an ether oxygen. The hydroperoxide must still be on the poly(ethylene oxide) chain at the end.

## Retained pathway

![Retained events in sequence](path.svg)

Brackets with ‡ show proposed bond changes. Electronic labels describe the proposed states.

## First answer

A plausible pathway is **free-radical autoxidation of poly(ethylene oxide) (PEO)**, involving hydrogen abstraction, molecular oxygen addition, and a subsequent hydrogen-transfer reaction.

Consider a segment of the PEO backbone:

$$
\mathrm{-CH_2-CH_2-O-CH_2-CH_2-O-}
$$

The C–H bonds adjacent to ether oxygen are susceptible to oxidative attack because the resulting carbon-centered radical is stabilized by the neighboring oxygen.

### Step 1 — Thermal initiation: hydrogen abstraction

Ground-state molecular oxygen abstracts a hydrogen atom from a methylene group adjacent to an ether oxygen.

$$
\mathrm{-CH_2-CH_2-O-CH_2-CH_2-O- + O_2}
$$

$$
\xrightarrow{\Delta}
\mathrm{-CH_2-CH_2-O-\dot{C}H-CH_2-O- + HO_2^{\bullet}}
$$

This produces a carbon-centered polymer radical and a hydroperoxyl radical.

Direct hydrogen abstraction by triplet oxygen is energetically demanding and may be very slow. It is proposed here as a possible thermal initiation event, not necessarily the dominant initiation route in a real PEO sample.

### Step 2 — Propagation: oxygen addition

The carbon-centered radical reacts with another oxygen molecule from air to form a polymer-bound peroxyl radical.

$$
\mathrm{-CH_2-CH_2-O-\dot{C}H-CH_2-O- + O_2}
$$

$$
\longrightarrow
\mathrm{-CH_2-CH_2-O-CH(OO^{\bullet})-CH_2-O-}
$$

Oxygen addition to carbon-centered radicals is generally rapid when oxygen is accessible.

### Step 3 — Propagation: hydroperoxide formation

The peroxyl radical abstracts a hydrogen atom from a nearby methylene group on the same PEO chain.

$$
\mathrm{-CH_2-CH_2-O-CH(OO^{\bullet})-CH_2-O-}
$$

$$
\longrightarrow
\mathrm{-CH_2-\dot{C}H-O-CH(OOH)-CH_2-O-}
$$

This intramolecular hydrogen transfer can proceed through a six-membered cyclic transition-state arrangement. It converts the peroxyl radical into a **chain-bound hydroperoxide** while generating a new carbon-centered radical capable of continuing oxidation.

### Final product

The requested hydroperoxide-containing structural motif is:

$$
\boxed{\mathrm{-O-CH(OOH)-CH_2-O-}}
$$

| Requirement | Result |
|---|---|
| Hydroperoxide group (C–OOH) formed | ✓ |
| Originally a methylene carbon | ✓ |
| Carbon adjacent to an ether oxygen | ✓ |
| Hydroperoxide retained on the PEO chain | ✓ |
| Polymer backbone remains intact | ✓ |
| No light or photochemical excitation required | ✓ |

**Mechanism verification:** All three elementary steps passed atom, bond, charge, and radical bookkeeping checks, and the final chain-bound hydroperoxide structure was confirmed. The kinetic accessibility of thermal initiation and the intramolecular hydrogen-transfer barrier remain unverified.

<details>
<summary>Starting pool, declared endpoint and event ledger</summary>

### Starting pool

Submitted SMILES · `*CCO*.O=O`

Mapped structures in the initial material pool

`*[CH2:1][CH2:2][O:3]*`

`[O:4]=[O:5]` · X3Sigma_g-

### Modelling assumptions

Only reactive oxygen is represented from air.

### Declared endpoint

- chain · `C-[O;H0]-[CH](-[O;H0]-[O;H1])-[CH2]-O`

### Event ledger

1. **Radical 3-centre relay** · O4–O5 2→1 · Form O4–H9 · C1 implicit H 2→1 · C1 unpaired e⁻ 0→1 · O5 unpaired e⁻ 0→1 · O4–O5 triplet→∅
2. **Homolysis ↔ recombination** · Form C1–O10 · O10–O11 2→1 · C1 unpaired e⁻ 1→0 · O11 unpaired e⁻ 0→1 · O10–O11 triplet→∅
3. **Radical 3-centre relay** · Form O11–H12 · C6 implicit H 2→1 · C6 unpaired e⁻ 0→1 · O11 unpaired e⁻ 1→0

</details>
