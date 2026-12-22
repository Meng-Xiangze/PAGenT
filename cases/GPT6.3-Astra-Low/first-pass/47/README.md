# 47 · Allylic oxidation of natural rubber

[All cases](../README.md)  ·  [Operation record](record.json)  ·  [← 46](../46/README.md)  ·  [48 →](../48/README.md)

**Answered** · declared target matched · 12 requests

## Original question

Natural rubber, that is polyisoprene, with the repeating unit –CH2–C(CH3)=CH–CH2–, undergoes thermo-oxidative aging in air, in the dark. Propose a plausible elementary pathway that forms an allylic hydroperoxide group (C–OOH) on an allylic carbon of a backbone methylene. The hydroperoxide must still be on the polyisoprene chain at the end.

## Retained pathway

![Retained events in sequence](path.svg)

Brackets with ‡ show proposed bond changes. Electronic labels describe the proposed states.

## First answer

## Proposed mechanism: radical autoxidation of natural rubber

Thermo-oxidative aging of natural rubber in air can proceed through a **free-radical chain mechanism**, involving allylic hydrogen abstraction, molecular oxygen addition, and hydroperoxide formation. No light is required.

Consider the following segment of cis-1,4-polyisoprene:

$$
\mathrm{-CH_2-C(CH_3)=CH-\underset{\text{allylic}}{CH_2}-CH_2-}
$$

The allylic methylene is susceptible to oxidation because hydrogen abstraction produces a resonance-stabilized allylic radical.

### Step 1. Initiation — allylic hydrogen abstraction

A possible thermal initiation event is hydrogen abstraction by ground-state molecular oxygen:

$$
\begin{aligned}
&\mathrm{-CH_2-C(CH_3)=CH-CH_2-CH_2-}
+\mathrm{O_2}\\
&\quad\xrightarrow{\Delta}
\mathrm{-CH_2-C(CH_3)=CH-\dot{C}H-CH_2-}
+\mathrm{HOO^\bullet}
\end{aligned}
$$

An allylic carbon-centered macroradical and a hydroperoxyl radical are generated.

Direct hydrogen abstraction by molecular oxygen is energetically demanding and may be very slow. It is a possible initiation route under heating, rather than an established dominant initiation mechanism.

### Step 2. Propagation — oxygen addition

The allylic macroradical reacts with another molecule of oxygen from air, forming a polymer-bound peroxyl radical:

$$
\begin{aligned}
&\mathrm{-CH_2-C(CH_3)=CH-\dot{C}H-CH_2-}
+\mathrm{O_2}\\
&\quad\longrightarrow
\mathrm{-CH_2-C(CH_3)=CH-CH(OO^\bullet)-CH_2-}
\end{aligned}
$$

A new C–O bond forms, and the radical center moves to the terminal oxygen atom.

### Step 3. Propagation — hydroperoxide formation

The peroxyl radical abstracts an allylic hydrogen from a neighboring polyisoprene chain, represented by $`\mathrm{P'-H}`$:

$$
\begin{aligned}
&\mathrm{-CH_2-C(CH_3)=CH-CH(OO^\bullet)-CH_2-}\\
&\qquad+\mathrm{P'-H}\\
&\quad\longrightarrow
\mathrm{-CH_2-C(CH_3)=CH-CH(OOH)-CH_2-}\\
&\qquad+\mathrm{P'^\bullet}
\end{aligned}
$$

This produces the desired hydroperoxide and generates another allylic macroradical capable of continuing the oxidation chain.

## Final product

$$
\boxed{
\mathrm{-CH_2-C(CH_3)=CH-CH(OOH)-CH_2-}
}
$$

The local structural transformation is:

$$
\mathrm{-CH=CH_2}\quad\text{(not required)}
$$

More specifically, the original allylic backbone methylene undergoes:

$$
\boxed{\mathrm{-CH_2-\ \longrightarrow\ -CH(OOH)-}}
$$

**The requested structural endpoint has been verified** through three elementary reaction steps:

- The hydroperoxide is attached to an originally allylic backbone methylene carbon.
- The adjacent C=C double bond is retained.
- The polymer backbone remains intact.
- The –OOH group remains covalently attached to the polymer chain.
- No photochemical excitation is involved.

The pathway is atom-balanced and electronically consistent. Its structural verification does not establish activation barriers, radical-pair spin dynamics, or kinetic preference over competing oxidation pathways.

<details>
<summary>Starting pool, declared endpoint and event ledger</summary>

### Starting pool

Submitted SMILES · `*C/C(C)=C\C*.O=O`

Mapped structures in the initial material pool

`*[CH2:1]/[C:2]([CH3:3])=[CH:4]\[CH2:5]*`

`[O:6]=[O:7]` · X3Sigma_g-

### Modelling assumptions

Natural rubber is modeled as cis-1,4-polyisoprene.

Air supplies ground-state oxygen; no preexisting initiator is assumed.

### Declared endpoint

- chain · `C-[CH]([O;H0;+0]-[OH;+0])-C=C`

### Event ledger

1. **Radical 3-centre relay** · O6–O7 2→1 · Form O6–H13 · C5 implicit H 2→1 · C5 unpaired e⁻ 0→1 · O7 unpaired e⁻ 0→1 · O6–O7 triplet→∅
2. **Homolysis ↔ recombination** · Form C5–O14 · O14–O15 2→1 · C5 unpaired e⁻ 1→0 · O15 unpaired e⁻ 0→1 · O14–O15 triplet→∅
3. **Radical 3-centre relay** · Form O15–H21 · O15 unpaired e⁻ 1→0 · C20 implicit H 2→1 · C20 unpaired e⁻ 0→1

</details>
