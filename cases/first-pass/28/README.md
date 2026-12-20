# Case 28

[All questions](../README.md) · [Operation record](record.json)

**reported** · declared target matched · 22 requests

## Original question

Consider poly(lactic acid) (PLA) undergoing hydrolysis in alkaline aqueous solution. Propose a plausible sequence of elementary reactions that releases free lactate.

## Starting pool

Submitted SMILES · `[*:1][O:2][CH:3]([CH3:4])[C:5](=[O:6])[*:7].[H:8][O:9][H:10].[H:11][O-:12]`

Mapped structures in the initial material pool

`*[O:2][CH:3]([CH3:4])[C:5](*)=[O:6]`

`[H:8][O:9][H:10]`

`[H:11][O-:12]`

### Modelling assumptions

PLA is represented by one lactic-acid repeat unit with two open backbone continuation sites.

The alkaline aqueous medium supplies water and hydroxide ion.

Lactate is released as the lactate anion under alkaline conditions.

The stereochemistry of the lactate unit is not specified by the request.

## Retained pathway

![Retained steps](path.svg)

Each row shows the participating species. The engine checked these edits against the material pool. It did not establish kinetics, chemical preference or agreement with the original question.

1. **Closed-shell 3-centre relay** · C5–O6 2→1 · Form C5–O12 · O6 charge 0→-1 · O12 charge -1→0

2. **Closed-shell 3-centre relay** · C5–O6 1→2 · Break C5–O15 · O6 charge -1→0 · O15 charge 0→-1

3. **Closed-shell 3-centre relay** · Break H8–O9 · Form H8–O15 · O9 charge 0→-1 · O15 charge -1→0

4. **Closed-shell 3-centre relay** · Form O9–H11 · Break H11–O12 · O9 charge -1→0 · O12 charge 0→-1

5. **Closed-shell 3-centre relay** · C21–O22 2→1 · Form C21–O24 · O22 charge 0→-1 · O24 charge -1→0

6. **Closed-shell 3-centre relay** · Break O2–C21 · C21–O22 1→2 · O2 charge 0→-1 · O22 charge -1→0

7. **Closed-shell 3-centre relay** · Form O2–H10 · Break O9–H10 · O2 charge -1→0 · O9 charge 0→-1

8. **Closed-shell 3-centre relay** · Form O9–H23 · Break H23–O24 · O9 charge -1→0 · O24 charge 0→-1

### Declared endpoint

- cleaved · `[C:1](=[O:2])[O:3]`
- free · `CC(O)C(=O)[O-]`

## Computation

no new calculation

## First answer

A plausible alkaline-hydrolysis sequence for PLA was executed and confirmed in the material pool. The initial pool contained one lactic-acid repeat unit with both backbone sites open, water, and hydroxide; both sites were expanded to reveal the adjacent ester bonds. The final confirmed path contains **8 accepted elementary steps, 2 expansions, 1 added hydroxide supply, 0 withdrawals, and 0 rejected step checks**.

Using the numbered pool:

1. **Hydroxide addition to the first ester carbonyl**\
   Hydroxide O12 attacks carbonyl C5. The C5=O6 double bond becomes C5–O6, and O6 becomes the oxyanion. This produces the tetrahedral intermediate.

2. **Collapse of the tetrahedral intermediate**\
   C5=O6 reforms and C5–O15 breaks. O15 is expelled as an alkoxide, while the lactic carboxyl fragment remains attached through O2 to the left-hand acyl unit.

3. **Protonation of the departing alkoxide**\
   Water O9–H8 protonates O15−, giving O15–H and regenerating hydroxide at O9.

4. **Deprotonation of the lactic carboxylic acid**\
   The regenerated hydroxide O9− removes H11 from O12, giving the lactate carboxylate O12− and water.

5. **Second hydroxide addition**\
   A second hydroxide, O24–H23, attacks the remaining ester carbonyl C21, forming C21–O24 and reducing C21=O22 to C21–O22.

6. **Second collapse and detachment**\
   C21=O22 reforms and the C21–O2 bond breaks. This detaches the lactic unit from the left-hand acyl fragment; O2 becomes the lactate alkoxide.

7. **Protonation of the lactate alkoxide**\
   Water O9–H10 protonates O2− to O2–H, yielding the free lactate anion `CC(O)C(=O)[O-]` (atoms 2, 3, 4, 5, 6, 12) and regenerating hydroxide.

8. **Deprotonation of the neighbouring carboxylate**\
   The regenerated hydroxide removes H23 from O24, converting the left-hand acyl fragment to its carboxylate and returning water. This closes the proton and charge bookkeeping in alkaline medium.

The engine confirmed:
- **Cleavage:** the required `[C](=[O])[O]` cleavage was matched by the broken O2–C21 bond at step 6.
- **Free lactate:** `CC(O)C(=O)[O-]` is present once at the end, with atoms 2, 3, 4, 5, 6, and 12.
- The first ester cleavage, C5–O15, occurred at step 2 and is also necessary to free the lactic unit; the confirm_path product steps are 1–7, while step 8 adjusts the remaining carboxylate.

Unchecked by the engine: barriers, solvent reorganization, possible lower-energy water-relay pathways, and stereochemistry. The direct proton transfers here are reasonable in water, but the engine verifies connectivity, bookkeeping, and declared targets rather than kinetics.
