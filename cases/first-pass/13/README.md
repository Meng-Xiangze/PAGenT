# Case 13

[All questions](../README.md) · [Operation record](record.json)

**reported** · declared target matched · 5 requests

## Original question

Consider poly(vinyl acetate) (PVAc) heated in the dark without oxygen or added reagents. Propose a plausible elementary pathway that releases a free, closed-shell acetic acid molecule and leaves an unsaturation on the polymer backbone.

## Starting pool

Submitted SMILES · `[*:1]CC([*:2])OC(C)=O`

Mapped structures in the initial material pool

`*[CH2:1][CH:2](*)[O:3][C:4]([CH3:5])=[O:6]`

### Modelling assumptions

The polymer is represented by one regular vinyl acetate repeat with open continuation ports; the rest of the chain is spectroscopically and chemically inert under the stated conditions.

One backbone beta-hydrogen from the methylene adjacent to the acetoxy-bearing methine is transferred intramolecularly to an acetate oxygen.

The acetic acid product is the closed-shell singlet free molecule; no oxygen, water, radical initiator, catalyst, or added reagent participates.

Heating in the dark supplies thermal energy only.

## Retained pathway

![Retained steps](path.svg)

Each row shows the participating species. The engine checked these edits against the material pool. It did not establish kinetics, chemical preference or agreement with the original question.

1. **6-centre cyclic concerted** · C1–C2 1→2 · Break C2–O3 · O3–C4 1→2 · C4–O6 2→1 · Form O6–H7 · C1 implicit H 2→1

### Declared endpoint

- free · `CC(=O)O`
- chain · `[C&H1]=[C&H1]`
- cleaved · `[CH:1][O:2]C(=O)C`

## Computation

no new calculation

## First answer

A plausible elementary pathway is a **concerted six-membered cyclic ester elimination** within a single vinyl acetate repeat unit.

In the numbered pool, atoms C1 and C2 are adjacent backbone carbons, with C2 bearing the acetoxy group through O3. The acetate carbonyl carbon is C4, its carbonyl oxygen is O6, and the transferred hydrogen is H7 on C1. The verified step proceeds through the six-membered ring **C1–C2–O3–C4–O6–H7** and makes these simultaneous changes:

- C1–C2 bond order increases from 1 to 2, producing the backbone C=C unsaturation.
- The C2–O3 bond is broken, releasing the acetate fragment.
- C1–H7 is broken, and H7 forms a bond to O6.
- O3–C4 increases from single to double, while C4–O6 decreases from double to single.

Thus the two acetate oxygens exchange roles: O3 becomes the carbonyl oxygen and O6 becomes the hydroxyl oxygen, giving the closed-shell molecule **CH₃C(=O)OH**. The polymer retains its backbone connections through the open sites on C1 and C2.

The path was confirmed with **one elementary step, zero chain expansions, zero supplemental supplies, and zero withdrawals**. The engine matched the required C=C backbone motif, the broken C2–O3 connection, and the net formation of one free acetic acid molecule. No photon was involved, consistent with thermal elimination in the dark.

This is a thermally plausible pericyclic-type ester pyrolysis route because all bond-making and bond-breaking is balanced within one neutral, closed-shell six-center transition structure. The sampled starting conformer placed C1 and O6 about 3.29 Å apart. That is only a geometric feasibility check: no transition-state barrier or rate was calculated, and the engine does not establish kinetic accessibility. Other pathways were not ruled out.
