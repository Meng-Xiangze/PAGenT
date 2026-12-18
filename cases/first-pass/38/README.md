# Case 38

[All questions](../README.md) · [Operation record](record.json)

**reported** · declared target matched · 16 requests

## Original question

A nylon-6 article is stored in moist air in a closed space with a material that is giving off acetic acid. Propose a plausible elementary pathway by which that acetic acid leads to cleavage of a backbone amide bond.

## Starting pool

Submitted SMILES · `[*:1]NCCCCC(=O)[*:2].O.O=O.CC(=O)O`

Mapped structures in the initial material pool

`*[N:1]([CH2:2][CH2:3][CH2:4][CH2:5][C:6](*)=[O:7])[H:15]`

`[O:8]([H:16])[H:17]`

`[O:9]=[O:10]` · X3Sigma_g-

`[CH3:11][C:12](=[O:13])[O:14][H:18]`

### Modelling assumptions

The article is represented by a regular linear nylon-6 chain with its normal amide linkage.

Moist air is represented by water vapor and triplet dioxygen; bulk liquid water is not assumed.

Acetic acid is present as a separate molecular species available to the nylon surface.

No temperature, illumination, or other catalyst was specified.

## Retained pathway

![Retained steps](path.svg)

Each row shows the participating species. The engine checked these edits against the material pool. It did not establish kinetics, chemical preference or agreement with the original question.

1. **Closed-shell 3-centre relay** · Form O7–H18 · Break O14–H18 · O7 charge 0→1 · O14 charge 0→-1

2. **Closed-shell 3-centre relay** · C6–O7 2→1 · Form C6–O8 · O7 charge 1→0 · O8 charge 0→1

3. **Closed-shell 3-centre relay** · Break O8–H16 · Form O14–H16 · O8 charge 1→0 · O14 charge -1→0

4. **Closed-shell 3-centre relay** · Break O14–H16 · Form H16–N25 · O14 charge 0→-1 · N25 charge 0→1

5. **Closed-shell 3-centre relay** · C6–O7 1→2 · Break C6–N25 · O7 charge 0→1 · N25 charge 1→0

6. **Closed-shell 3-centre relay** · Break O7–H18 · Form O14–H18 · O7 charge 1→0 · O14 charge -1→0

### Declared endpoint

- cleaved · `[#6][CX3:1](=[OX1])-[NX3H1:2]-[#6]`

## Computation

no new calculation

## First answer

The verified sequence is a six-step, acid-catalysed hydrolysis of one nylon-6 backbone amide, with acetic acid acting as a proton shuttle and being regenerated.

Starting linkage: the backbone amide carbonyl **C6(=O7)–N25(H26)–C24**. Acetic acid supplies the acidic proton on **O14–H18**; water is **O8(H16)(H17)**.

1. **Protonation of the amide carbonyl.** Acetic acid transfers H18 to the amide carbonyl oxygen O7: O14–H18 breaks, O7–H18 forms, giving protonated amide carbonyl O7⁺ and acetate O14⁻.
2. **Water attack.** Water oxygen O8 attacks C6. The C6=O7 π bond drops from order 2 to 1, and C6–O8 forms; O8 becomes the oxonium ion (+1) in a tetrahedral intermediate.
3. **Deprotonation of the oxonium.** Acetate O14⁻ removes H16 from O8: O8–H16 breaks, O14–H16 forms. This gives the neutral tetrahedral intermediate C6(OH)(OH)–N25 and regenerates acetic acid.
4. **Protonation of the amide nitrogen.** Acetic acid transfers H16 to N25: O14–H16 breaks, N25–H16 forms, giving N25⁺ and acetate O14⁻. This makes the nitrogen a better leaving group.
5. **Collapse and C–N cleavage.** The O7 lone pair forms the C6=O7 π bond (order 1→2), and the **C6–N25 σ bond breaks** (order 1→0). N25 becomes a neutral amine, while O7 becomes the protonated carboxylic acid. This is the confirmed backbone-amide cleavage, broken bond **[6,25]**.
6. **Neutralisation.** Acetate O14⁻ removes H18 from protonated O7: O7–H18 breaks, O14–H18 forms. The products are a neutral backbone carboxylic-acid terminus C6(=O7)–O8–H and a neutral amine terminus N25H₂–C24; acetic acid is restored.

Net result: one water is consumed, the amide bond is hydrolysed, and acetic acid is regenerated. Triplet O₂ in the pool was not used.

The path confirmation verified cleavage of the declared amide pattern with 6 accepted elementary steps, 1 chain expansion to expose the neighbouring amide N, 0 added supplies, 0 withdrawals and 0 rejected step checks. The engine checks connectivity, bond orders, charge and electron bookkeeping; it does not establish a barrier, rate, surface role or the absence of alternative routes. In particular, the ion-pair proton-transfer steps would need stabilisation in the moist-condensed-phase/surface environment, and neither radical/O₂ pathways nor untested relay alternatives were excluded.
