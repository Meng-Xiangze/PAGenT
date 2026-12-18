# Case 10

[All questions](../README.md) · [Operation record](record.json)

**reported** · declared target matched · 5 requests

## Original question

A hydroxyl-terminated polylactic acid chain undergoes thermal depolymerization without added reagents. Propose a plausible reaction pathway that releases lactide.

## Starting pool

Submitted SMILES · `OC(C)C(=O)OC(C)C(=O)OC(C)C(=O)O*`

Mapped structures in the initial material pool

`*[O:16][C:14]([CH:12]([O:11][C:9]([CH:7]([O:6][C:4]([CH:2]([O:1][H:17])[CH3:3])=[O:5])[CH3:8])=[O:10])[CH3:13])=[O:15]`

### Modelling assumptions

The stated hydroxyl-terminated PLA is represented by a terminal HO-CH(CH3)-C(=O)- segment and an unspecified continuation beyond the open site.

The other chain end and the tacticity are unspecified, so no distant end group or stereochemistry is imposed on the reactive window.

No catalyst, solvent, or added reagent is present; the backbiting pathway is proposed as a plausible thermal route rather than as a unique elementary mechanism.

## Retained pathway

![Retained steps](path.svg)

Each row shows the participating species. The engine checked these edits against the material pool. It did not establish kinetics, chemical preference or agreement with the original question.

1. **4-centre cyclic concerted** · Form O1–C9 · Break O1–H17 · Break C9–O11 · Form O11–H17

### Declared endpoint

- cleaved · `[CX3:1](=[OX1])-[OX2:2]`
- free · `CC1OC(=O)C(C)OC1=O`

## Computation

no new calculation

## First answer

## Plausible pathway: hydroxyl-end backbiting with lactide release

The verified route is a single intramolecular backbiting transesterification of the hydroxyl-terminated PLA window.

### Verified atom changes

Using the numbered atoms in the material pool:

- The terminal hydroxyl oxygen **O1** attacks the ester carbonyl carbon **C9** of the second lactyl unit.
- The O1–H bond to **H17** breaks, and H17 transfers to the departing ester oxygen **O11**.
- The former ester C–O bond **C9–O11** breaks.
- The new **O1–C9** bond closes a six-membered ring containing\
  **O1–C2–C4–O6–C7–C9**.

This ring is the lactide product, `CC1OC(=O)C(C)OC1=O`. The remaining fragment, carrying atoms O11–C12…C14(=O)–O16, is left with **O11–H17**, i.e. a regenerated hydroxyl end and the original chain continuation at the open site.

Overall in that step:

| Change | Result |
|---|---|
| Bonds broken | O1–H17 and C9–O11 |
| Bonds formed | O1–C9 and O11–H17 |
| Net charge / radicals | unchanged; 0 → 0 |
| Element balance | C₉H₁₃O₇ before and after |
| Molecules | one chain → lactide + hydroxyl-terminated remainder |

The mechanism is a concerted cyclic four-centre transesterification embedded in the forming six-membered lactide ring. It requires no added acid, base, solvent, reagent or photon under the recorded thermal/dark conditions.

### Verification record

- **Accepted steps:** 1
- **Chain expansions:** 0
- **Added supplies:** 0
- **Withdrawals:** 0
- **Rejected step checks:** 0
- **Confirmed endpoint matches:**\
  - required ester bond cleavage: **C9–O11 broken**
  - required free lactide: **present after the step**

The engine verified connectivity, atom and charge balance, electron bookkeeping and the declared endpoint only. It does not establish the actual barrier or prove this route is uniquely preferred; stepwise ionic or relay-assisted alternatives were not tested and are not excluded. Stereochemistry/tacticity and the unspecified remote chain end remain outside the declared structural scope.
