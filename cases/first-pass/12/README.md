# Case 12

[All questions](../README.md) · [Operation record](record.json)

**reported** · declared target matched · 5 requests

## Original question

A linear polyurethane made from hexamethylene diisocyanate and 1,4-butanediol is heated in the dark without oxygen. Propose a plausible elementary pathway by which a urethane linkage dissociates into an isocyanate chain end (–N=C=O) and a hydroxyl chain end.

## Starting pool

Submitted SMILES · `*[O:1][CH2:2][CH2:3][CH2:4][CH2:5][O:6][C:7](=[O:8])[NH:9][CH2:10][CH2:11][CH2:12][CH2:13][CH2:14][CH2:15][NH:16][C:17](=[O:18])*`

Mapped structures in the initial material pool

`*[O:1][CH2:2][CH2:3][CH2:4][CH2:5][O:6][C:7](=[O:8])[N:9]([CH2:10][CH2:11][CH2:12][CH2:13][CH2:14][CH2:15][N:16]([C:17](*)=[O:18])[H:20])[H:19]`

### Modelling assumptions

The polymer is represented by one regular hexamethylene diisocyanate/1,4-butanediol repeat with open continuation ports at the urethane junctions.

The urethane linkages are neutral and no catalyst or added reagent is specified.

Heating in the dark without oxygen is treated as a purely thermal, non-photoexcited and non-oxidative condition.

## Retained pathway

![Retained steps](path.svg)

Each row shows the participating species. The engine checked these edits against the material pool. It did not establish kinetics, chemical preference or agreement with the original question.

1. **4-centre cyclic concerted** · Break O6–C7 · Form O6–H19 · C7–N9 1→2 · Break N9–H19

### Declared endpoint

- cleaved · `[CH2:1][NH:2][C:3](=[O:4])[O:5][CH2:6]`
- chain · `[N&H0]=[C&H0]=[O&H0]`
- chain · `[O&H1]-C`

## Computation

no new calculation

## First answer

A plausible pathway is a direct **thermal retro-urethane elimination** through a four-center cycle. It requires no oxygen, light, ions, catalyst, or added proton donor/acceptor.

### Accepted elementary step

The reacting atoms are the urethane N–H, carbonyl carbon, and alkoxy oxygen:

- **O6–C7** single bond breaks.
- **N9–H19** breaks.
- **O6–H19** forms.
- **C7–N9** increases from single to double.
- The original **C7=O8** double bond remains unchanged.

In cyclic order the four-center transition state is **[H19–O6–C7–N9]**. Thus the urethane

\[
\mathrm{\cdots O6-C7(=O8)-N9(H19)\cdots}
\]

separates into

\[
\mathrm{HO6\cdots}
\]

on the butanediol side and

\[
\mathrm{O8=C7=N9\cdots}
\]

on the diisocyanate side.

### Verified outcome

The single committed step gave two molecules with unchanged overall composition, C₁₂H₂₂N₂O₄, and with zero net charge and zero unpaired electrons:

- **mol_2:** the hydroxyl-terminated butanediol-side fragment, containing **O6–H19** and having O6 still bonded to C5.
- **mol_3:** the isocyanate-terminated hexamethylene-side fragment, containing **N9=C7=O8**, with N9 still bonded to C10.

`confirm_path` succeeded: the original urethane bond O6–C7 is disconnected, and the required motifs **[N&H0]=[C&H0]=[O&H0]** and **[O&H1]–C** were found through the atoms changed in step 1.

### Qualifications

The geometric check placed O6 and N9 about 2.21 Å apart and showed no hypercoordination, but it does not supply an activation barrier. A concerted four-center proton transfer is geometrically constrained, so this route may require appreciable heating; no barrier was calculated. Stepwise ionic alternatives or pathways assisted by another species were not tested, and the engine’s success establishes bond and electron bookkeeping plus the declared endpoint, not kinetic preference. No photons were used, consistent with the dark condition. No withdrawals or failed step checks occurred; this was one accepted step with no chain expansion or supplementary reagent.
