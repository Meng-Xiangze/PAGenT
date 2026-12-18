# Case 33

[All questions](../README.md) · [Operation record](record.json)

**reported** · declared target matched · 9 requests

## Original question

Poly(methyl methacrylate) is immersed in aqueous sodium hydroxide. Propose a plausible elementary pathway by which hydroxide hydrolyzes a methyl ester side group and releases free methanol, leaving a carboxylate group on the polymer. Free methanol must be present at the end.

## Starting pool

Submitted SMILES · `[*:8][CH2:1][C:2]([CH3:3])([C:4](=[O:5])[O:6][CH3:7])[*:9].[OH-].[Na+].O`

Mapped structures in the initial material pool

`*[CH2:1][C:2](*)([CH3:3])[C:4](=[O:5])[O:6][CH3:7]`

`[O-:8][H:11]`

`[Na+:9]`

`[O:10]([H:12])[H:13]`

### Modelling assumptions

The aqueous sodium hydroxide medium is represented by one hydroxide ion, its sodium counterion, and one explicit water molecule, with bulk water treated as solvent.

One unspecified methyl ester side group of the otherwise intact PMMA chain undergoes hydrolysis; the polymer backbone and other repeat units remain unchanged.

No temperature, pressure, illumination, or nonthermal activation beyond ordinary aqueous basic conditions is specified.

## Retained pathway

![Retained steps](path.svg)

Each row shows the participating species. The engine checked these edits against the material pool. It did not establish kinetics, chemical preference or agreement with the original question.

1. **Closed-shell 3-centre relay** · C4–O5 2→1 · Form C4–O8 · O5 charge 0→-1 · O8 charge -1→0

2. **Closed-shell 3-centre relay** · C4–O5 1→2 · Break C4–O6 · O5 charge -1→0 · O6 charge 0→-1

3. **Closed-shell 3-centre relay** · Form O6–H11 · Break O8–H11 · O6 charge -1→0 · O8 charge 0→-1

### Declared endpoint

- cleaved · `[C:4](=[O:5])[O:6]`
- chain · `[CH2][C]([CH3])([CX3](=O)[O-])`
- free · `CO`

## Computation

no new calculation

## First answer

A plausible three-step pathway was verified for hydroxide hydrolysis of one PMMA methyl ester side group.

1. **Hydroxide addition to the ester carbonyl.** The hydroxide oxygen O8 adds to carbonyl carbon C4. The C4=O5 double bond becomes a single bond, and the negative charge moves to O5, giving a tetrahedral intermediate with O5⁻, OH on O8, and the original methoxy group O6–C7 still attached to C4.
2. **Tetrahedral-intermediate collapse.** O5 reforms the C4=O5 double bond while the C4–O6 single bond breaks. This releases O6–C7 as methoxide, leaving a carboxylic acid on the polymer: C4(=O5)–O8–H11.
3. **Proton transfer.** The methoxide oxygen O6 accepts H11 from the carboxylic acid oxygen O8. This produces free methanol, O6–C7 with H11 on O6, and leaves the polymer-bound carboxylate C4(=O5)–O8⁻.

The final pool therefore contains the polymer bearing a carboxylate side group and one free methanol molecule. Sodium ion and the explicit water molecule remain spectators.

**Verification and limits:** The engine accepted three steps with no expansions, withdrawals, supplies, or rejected checks. The endpoint check confirmed the C4–O6 cleavage, retention of the substituted polymer chain with the carboxylate group, and the appearance of methanol. The engine verified connectivity, formal charges, and electron bookkeeping; it did not calculate activation barriers or exclude alternative mechanisms. Bulk solvation, sodium-ion pairing, and other repeat units were not modeled atomistically.
