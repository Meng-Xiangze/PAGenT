# Case 38

[All questions](../README.md) · [Operation record](record.json)

**reported** · declared target matched · 9 requests

## Original question

A nylon-6 article is stored in moist air in a closed space with a material that is giving off acetic acid. Propose a plausible elementary pathway by which that acetic acid leads to cleavage of a backbone amide bond.

## Starting pool

Submitted SMILES · `[*:1]C(=O)NCCCCC[*:2].CC(=O)O.O.O=O`

Mapped structures in the initial material pool

`*[C:1](=[O:2])[N:3]([CH2:4][CH2:5][CH2:6][CH2:7][CH2:8]*)[H:16]`

`[CH3:9][C:10](=[O:11])[O:12][H:17]`

`[O:13]([H:18])[H:19]`

`[O:14]=[O:15]` · X3Sigma_g-

### Modelling assumptions

The nylon-6 article is represented as a regular linear polymer with one complete repeat shown and open continuation ports.

Acetic acid, water and oxygen are included as representatives of the stated moist air and acetic-acid-emitting material.

Closed space means no net loss of volatile species; the exact air composition and acetic-acid partial pressure are not specified.

No named organic product is required; the requested outcome is cleavage of a backbone amide bond.

## Retained pathway

![Retained steps](path.svg)

Each row shows the participating species. The engine checked these edits against the material pool. It did not establish kinetics, chemical preference or agreement with the original question.

1. **6-centre cyclic concerted** · C1–O2 2→1 · Form C1–O13 · Form O2–H17 · Break O12–H17 · Form O12–H18 · Break O13–H18

2. **6-centre cyclic concerted** · C1–O2 1→2 · Break C1–N3 · Break O2–H17 · Form N3–H18 · Form O12–H17 · Break O12–H18

### Declared endpoint

- cleaved · `[C:1](=[O])-[N:2]`

## Computation

no new calculation

## First answer

A plausible route is acid-catalyzed amide hydrolysis confined to the material pool, using acetic acid as a neutral proton shuttle rather than as a source of separated ions.

**Step 1 — water addition through a neutral six-center relay.**\
Acetic acid, water, and the nylon-6 amide form a cyclic six-center arrangement. The water oxygen O13 attacks the amide carbonyl carbon C1 while the C1=O2 π bond is reduced to a single bond. Simultaneously, O13–H18 breaks, O12–H18 forms, O12–H17 breaks, and O2–H17 forms. The net result is a neutral tetrahedral *gem*-diol, C1(OH)(OH)–N3, with acetic acid regenerated.

**Step 2 — C–N cleavage through a second neutral six-center relay.**\
The same relay chemistry transfers the O2–H17 proton to the amide nitrogen N3 via acetic acid while C1–O2 returns to a double bond and the C1–N3 bond breaks. The bond changes are C1–O2 1→2, C1–N3 1→0, O2–H17 1→0, N3–H18 0→1, O12–H17 0→1, and O12–H18 1→0. This gives a backbone carboxylic acid at C1 and a backbone amine at N3, with acetic acid regenerated again.

**Verified outcome.**\
The path confirmed cleavage of the backbone amide bond C1–N3. The product fragments are the carboxylic-acid-bearing repeat fragment and the amine-bearing repeat fragment; both open chain continuations are retained. The operation record is two committed steps, zero expansions, zero added supplies, one withdrawal, and zero rejected step checks.

**Unchecked points.**\
This is a structurally and electron-bookkeeping verified pathway, not a barrier calculation. The six-center transitions may be high-energy; the engine did not establish their barriers, adsorption geometry, or a surface-catalyzed alternative. In the gas phase I deliberately avoided discrete acetate/protonated-amide ions; that earlier direct proton-transfer proposal was withdrawn, not rejected. Triplet O₂ remained unchanged and was not needed for this polar hydrolysis route. Other ionic, water-cluster, or radical routes were not tested.
