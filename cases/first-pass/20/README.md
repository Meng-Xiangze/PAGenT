# Case 20

[All questions](../README.md) · [Operation record](record.json)

**reported** · declared target matched · 22 requests

## Original question

Consider poly(lactic acid) (PLA) undergoing hydrolysis in acidic aqueous solution. Propose a plausible sequence of elementary reactions that releases free lactic acid.

## Starting pool

Submitted SMILES · `[*:1]OC(C)C(=O)[*:2]`

Mapped structures in the initial material pool

`*[O:1][CH:2]([CH3:3])[C:4](*)=[O:5]`

### Modelling assumptions

Lactic-acid repeat stereochemistry and polymer tacticity were not specified, so the repeat is written without stereochemical annotation.

The acidic aqueous medium is represented as bulk water with proton catalysis from the acid; no separate acid counterion is treated as a stoichiometric reactant.

The required polymer bond cleavage is the ester C-O bond on the carbonyl side, consistent with acid-catalyzed acyl-oxygen hydrolysis.

## Retained pathway

![Retained steps](path.svg)

Each row shows the participating species. The engine checked these edits against the material pool. It did not establish kinetics, chemical preference or agreement with the original question.

1. **Closed-shell 3-centre relay** · Form O5–H17 · Break O16–H17 · O5 charge 0→1 · O16 charge 1→0

2. **Closed-shell 3-centre relay** · C4–O5 2→1 · Form C4–O20 · O5 charge 1→0 · O20 charge 0→1

3. **6-centre cyclic concerted** · C4–O5 1→2 · Break C4–O8 · Break O5–H17 · Form O8–H24 · Form H17–O23 · Break O23–H24

4. **Closed-shell 3-centre relay** · Form O16–H21 · Break O20–H21 · O16 charge 0→1 · O20 charge 1→0

5. **Closed-shell 3-centre relay** · Form O15–H18 · Break O16–H18 · O15 charge 0→1 · O16 charge 1→0

6. **Closed-shell 3-centre relay** · C14–O15 2→1 · Form C14–O23 · O15 charge 1→0 · O23 charge 0→1

7. **6-centre cyclic concerted** · Break O1–C14 · Form O1–H19 · C14–O15 1→2 · Break O15–H18 · Form O16–H18 · Break O16–H19

8. **Closed-shell 3-centre relay** · Form O16–H17 · Break H17–O23 · O16 charge 0→1 · O23 charge 1→0

### Declared endpoint

- cleaved · `[C:1](=[O])[O:2]`
- free · `CC(O)C(=O)O`

## Computation

no new calculation

## First answer

The path is confirmed: the one net new free molecule is lactic acid (mol_16: atoms C3–C2(O1–H19)–C4(=O5)–O20–H22), and the required ester C(=O)–O bond loss is verified at step 7 (bond 1–14 gone completely; the analogous C4–O8 loss occurred at step 3).

## Mechanism actually executed (8 elementary steps)

**Hydrolysis of the right ester bond C4–O8**
1. **Carbonyl protonation** – hydronium H17 → O5 (3-centre polar relay): O5 becomes +1, hydronium becomes water. Free ester activation in acid.
2. **Water addition** – lone pair of water O20 → C4; C4=O5 π pair → O5: tetrahedral intermediate, neutral O5–H and oxonium O20 (+1).
3. **Collapse by a six-centre water relay** (H17–O5–C4–O8–H24–O23): C4=O5 reformed (1→2), C4–O8 broken, O8 protonated by H24 from water O23, O23 re-protonated by H17 from O5. Addition and C–O cleavage were kept as separate steps (A3), and the two protons moved through a water carrier rather than a tight four-centre transfer (H1).
4. **Deprotonation** of O20 (acid) by water O16 → hydronium regenerated; C4 becomes –C(=O)O20H.

**Hydrolysis of the left ester bond C14–O1**
5. Hydronium H18 → O15 (protonation of the second carbonyl).
6. Water O23 → C14; C14=O15 → single: second tetrahedral intermediate (O23 +1).
7. **Six-centre water relay** (O1–C14–O15–H18–O16–H19): C14=O15 reformed, **C14–O1 broken**, O1 protonated by H19. This is the step that severs the last polymer bond holding the central residue, so O1–C2 becomes an –OH of the free lactic acid while C4 already carried –C(=O)–O20H from step 4. The two ends were hydrolysed independently, as required — no merging of cleavage with trapping.
8. Deprotonation of O23 by water O16 → neutral carboxylic acid ends on the residual fragments, hydronium catalyst restored.

**Bookkeeping:** 2 chain expansions (neighbours at both ports), 3 supplies (one H3O⁺, two H₂O), 8 accepted steps, 0 withdrawals, 0 rejected checks. Net: one interior residue released as free lactic acid; the two neighbouring residues remain as chain fragments bearing a new –OH (O8–H24) and a new –COOH (C14(=O15)O23H25).

## What is and is not established
- The engine verified bonds, electron/charge bookkeeping and the declared targets only. No barrier was computed here; the choice of the water-relayed six-centre collapse over a direct four-centre proton transfer rests on the H1 comparison, not on a calculation for this polymer, and the alternative was not tested.
- I assumed bulk acidic water with hydronium as a regenerated catalyst (one explicit H₃O⁺); a real acid counterion, proton inventory and pH dependence are not modelled. Each hydrolysis also consumes a water molecule stoichiometrically.
- Only acyl–oxygen (C(=O)–O) cleavage is traced. Alkyl–oxygen (O–Cα) cleavage, which would give a different product set, was not explored; the substrate was truncated stereochemistry-free and to one neighbour on each side, so chain-length and stereochemical (L/D) consequences on rates are unassessed.
