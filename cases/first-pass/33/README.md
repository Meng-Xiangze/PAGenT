# Case 33

[All questions](../README.md) · [Operation record](record.json)

**reported** · declared target matched · 9 requests

## Original question

Poly(methyl methacrylate) is immersed in aqueous sodium hydroxide. Propose a plausible elementary pathway by which hydroxide hydrolyzes a methyl ester side group and releases free methanol, leaving a carboxylate group on the polymer. Free methanol must be present at the end.

## Starting pool

Submitted SMILES · `[*:1]CC([*:2])(C)C(=O)OC.[Na+].[OH-]`

Mapped structures in the initial material pool

`*[CH2:1][C:2](*)([CH3:3])[C:4](=[O:5])[O:6][CH3:7]`

`[Na+:8]`

`[O-:9][H:10]`

### Modelling assumptions

A single written repeat unit of linear PMMA is used as a representative window; the two * ports mark the regular C-C continuations.

The aqueous NaOH is represented as fully dissociated Na+ and OH−, with bulk water supplied by the aqueous medium.

No other reagents, catalysts, or illumination are assumed.

## Retained pathway

![Retained steps](path.svg)

Each row shows the participating species. The engine checked these edits against the material pool. It did not establish kinetics, chemical preference or agreement with the original question.

1. **Closed-shell 3-centre relay** · C4–O5 2→1 · Form C4–O9 · O5 charge 0→-1 · O9 charge -1→0

2. **Closed-shell 3-centre relay** · C4–O5 1→2 · Break C4–O6 · O5 charge -1→0 · O6 charge 0→-1

3. **Closed-shell 3-centre relay** · Form O6–H10 · Break O9–H10 · O6 charge -1→0 · O9 charge 0→-1

### Declared endpoint

- cleaved · `[CH3:1][O:2][C:3](=O)C`
- chain · `[C&X4]-[C&X3](-[O&-])=O`
- free · `CO`

## Computation

no new calculation

## First answer

## Plausible elementary pathway

The verified pathway has **three accepted elementary steps** and produces the polymer-bound carboxylate plus **free methanol**:

1. **Hydroxide addition to the ester carbonyl.**\
   Hydroxide oxygen O9 attacks carbonyl carbon C4. The C4=O5 π bond becomes C4–O5 single, and the negative charge moves to O5:
   \[
   \ce{R-C(=O)-OCH3 + OH- -> R-C(O-)(OH)-OCH3}
   \]

2. **Collapse of the tetrahedral intermediate.**\
   O5 lone pair re-forms the C4=O5 double bond, and the C4–O6 σ bond breaks. The methoxy fragment departs as methoxide:
   \[
   \ce{R-C(O-)(OH)-OCH3 -> R-C(=O)-OH + CH3O-}
   \]

3. **Proton transfer to methoxide.**\
   The hydrogen H10 on polymer-bound O9 transfers to methoxide oxygen O6:
   \[
   \ce{R-C(=O)-OH + CH3O- -> R-C(=O)-O- + CH3OH}
   \]
   This gives the carboxylate on the polymer and free methanol.

## What the engine verified

- Step 1: formed **C4–O9**, changed **C4–O5 2→1**, charge moved O9(−1)→0 and O5(0)→−1.
- Step 2: formed **C4=O5**, broke **C4–O6**, giving O6− and regenerating the carbonyl.
- Step 3: formed **O6–H10**, broke **O9–H10**, leaving O9− on the polymer carboxylate.
- `confirm_path` confirmed:
  - cleavage of the **C4–O6** ester bond at step 2;
  - retained chain carboxylate containing atoms **[2,4,5,9]**;
  - net production of free methanol containing **O6, C7, H10**.
- Operation counts: **3 steps, 0 expansions, 0 supplemental molecules, 0 withdrawals, 0 rejected checks**.
- Final pool contains the PMMA carboxylate (`mol_7`), free methanol (`mol_8`), and Na⁺ (`mol_2`).

## Qualifications

The engine verifies bond and electron bookkeeping and the declared structural endpoint; it does **not** establish a barrier or prove kinetic feasibility. In bulk water, proton transfers may be solvent-assisted rather than the direct two-molecule transfer shown here, but that does not change the net bond changes or products. No barrier calculation or experimental comparison was performed, and no transcription errors remain.
