# Case 28

[All questions](../README.md) · [Operation record](record.json)

**reported** · declared target matched · 19 requests

## Original question

Consider poly(lactic acid) (PLA) undergoing hydrolysis in alkaline aqueous solution. Propose a plausible sequence of elementary reactions that releases free lactate.

## Starting pool

Submitted SMILES · `[*:1]OC(C)C(=O)[*:2].[OH-]`

Mapped structures in the initial material pool

`*[O:1][CH:2]([CH3:3])[C:4](*)=[O:5]`

`[O-:6][H:7]`

### Modelling assumptions

The PLA repeat is the unspecified lactic-acid polyester unit [-O-CH(CH3)-C(=O)-], with stereochemistry not specified.

Alkaline aqueous solution supplies water in excess and hydroxide; the released lactate is represented as the lactate anion prevailing under alkaline conditions.

A generic high polymer is represented by one periodic repeat with open continuation ports; multiple ester cleavages are allowed in the mechanism.

## Retained pathway

![Retained steps](path.svg)

Each row shows the participating species. The engine checked these edits against the material pool. It did not establish kinetics, chemical preference or agreement with the original question.

1. **Closed-shell 3-centre relay** · C4–O5 2→1 · Form C4–O6 · O5 charge 0→-1 · O6 charge -1→0

2. **Closed-shell 3-centre relay** · C4–O5 1→2 · Break C4–O10 · O5 charge -1→0 · O10 charge 0→-1

3. **Closed-shell 3-centre relay** · Break O6–H7 · Form H7–O10 · O6 charge 0→-1 · O10 charge -1→0

4. **Closed-shell 3-centre relay** · C16–O17 2→1 · Form C16–O18 · O17 charge 0→-1 · O18 charge -1→0

5. **Closed-shell 3-centre relay** · Break O1–C16 · C16–O17 1→2 · O1 charge 0→-1 · O17 charge -1→0

6. **Closed-shell 3-centre relay** · Form O1–H19 · Break O18–H19 · O1 charge -1→0 · O18 charge 0→-1

### Declared endpoint

- cleaved · `[C:1](=[O])-[O:2]`
- free · `CC(O)C(=O)[O-]`

## Computation

no new calculation

## First answer

The endpoint is confirmed against the pool. Here is what the engine verified and how I read it.

## The sequence (6 elementary steps, all accepted)

**Setup before any chemistry:** the periodic repeat `CC(O[*:1])C(=O)[*:2]` (O–C junction) was extended at both ports, so the central lactic unit sits between two real ester bonds: C16(=O17)–O1 on the left and C4(=O5)–O10 on the right. Hydroxide was the supply (medium: water).

**First ester (C4 side):**
1. **Nucleophilic addition** – hydroxide O6 attacks carbonyl C4: C4–O5 2→1, new C4–O6 bond. Verified product: four-coordinate C4 with O5(−1) and O6–H7 (tetrahedral intermediate).
2. **Collapse** – O5's lone pair re-forms C4=O5 and the ester σ C4–O10 breaks: C4–O5 1→2, C4–O10 1→0, O10 becomes −1. The chain separates (2 molecules).
3. **Proton transfer** – H7 moves from O6 to the alkoxide O10: O6–H7 breaks, O10–H7 forms. Result: the right-hand fragment ends in O10–H (alcohol) and the lactate unit now has a carboxylate C4(=O5)–O6(−).

**Second ester (C16 side), with a second hydroxide O18–H19:**
4. **Addition** – O18 attacks C16: C16–O17 2→1, new C16–O18 bond → second tetrahedral intermediate (O17 −1, O18–H19).
5. **Collapse** – C16–O17 1→2 and C16–O1 1→0, O1 becomes −1 (the lactate's hydroxyl oxygen).
6. **Proton transfer** – H19 goes from O18 to O1: O1–H19 forms, O18–H19 breaks → O18 is the carboxylate oxygen of the neighbouring residue.

**Verified endpoint:** the cleaved requirement matched the loss of the ester bond [4,10] (and, additionally, [16,1] was broken), and the free species check matched exactly one new molecule `CC(O)C(=O)[O-]` (mol_12: O1–H19, C2(H)(CH3), C4(=O5)–O6(−)). Operations: 6 steps, 2 chain expansions, 1 supplement, 0 withdrawals, 0 rejected step checks.

## Reading of the mechanism and what remains unchecked
- This is the standard alkaline saponification picture: addition → tetrahedral intermediate → elimination → proton transfer, run once per ester bond flanking the unit. Each addition/elimination pair was taken as two separate steps rather than one concerted substitution; the card A3 comparison supports that splitting addition from acyl–O cleavage can matter for the barrier, and the engine only checked bond/electron bookkeeping of each separate step.
- The proton transfers (steps 3 and 6) were entered as direct 3-centre transfers from a carboxylic acid O–H to an alkoxide. The card H1 comparison suggests a water relay can have a lower calculated barrier in aqueous medium; that alternative route was not computed here, so which transfer path is actually preferred in water remains an open question.
- The engine verified bonds, electron/charge balance and the declared structural targets only. No barriers, no solvent stabilization and no kinetics were calculated, so "plausible" here means structurally and electronically consistent, not proven feasible or uniquely preferred. Withdrawals: none; rejections: none — a withdrawal is discarding a proposal, and none occurred.
- Because a generic high polymer was modelled as one repeat between two ports, isolating the unit required cleaving both flanking esters; a real chain end would release a lactate anion by a single cleavage.
