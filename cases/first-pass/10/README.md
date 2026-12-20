# Case 10

[All questions](../README.md) · [Operation record](record.json)

**reported** · declared target matched · 5 requests

## Original question

A hydroxyl-terminated polylactic acid chain undergoes thermal depolymerization without added reagents. Propose a plausible reaction pathway that releases lactide.

## Starting pool

Submitted SMILES · `[OH:1][CH:2]([CH3:3])[C:4](=[O:5])[O:6][CH:7]([CH3:8])[C:9](=[O:10])[O:11][CH:12]([CH3:13])[C:14](=[O:15])[O:16]*`

Mapped structures in the initial material pool

`*[O:16][C:14]([CH:12]([O:11][C:9]([CH:7]([O:6][C:4]([CH:2]([O:1][H:17])[CH3:3])=[O:5])[CH3:8])=[O:10])[CH3:13])=[O:15]`

### Modelling assumptions

The polymer is represented by a three-lactate window bearing the required terminal hydroxyl; the far end continues beyond the written * port and is not capped.

Stereochemistry of the lactate Units is not specified, so it is omitted; the resulting lactide stereochemistry is likewise unspecified.

Thermal depolymerization means heating without added catalyst, solvent or reagent, and without illumination.

The likely pathway is intramolecular backbiting of the terminal hydroxyl on the second ester carbonyl from the hydroxyl end, cleaving the acyl-O bond and releasing a six-membered lactide ring.

## Retained pathway

![Retained steps](path.svg)

Each row shows the participating species. The engine checked these edits against the material pool. It did not establish kinetics, chemical preference or agreement with the original question.

1. **4-centre cyclic concerted** · Form O1–C9 · Break O1–H17 · Break C9–O11 · Form O11–H17

### Declared endpoint

- free · `CC1OC(=O)C(C)OC1=O`
- cleaved · `[C:9](=[O:10])-[O:11]`

## Computation

no new calculation

## First answer

A plausible thermal route is **intramolecular backbiting of the terminal hydroxyl group onto the second ester carbonyl from the chain end**, releasing lactide without added reagent.

In the verified elementary event:

- The terminal hydroxyl oxygen **O1–H17** attacks carbonyl carbon **C9**.
- The **O1–H17** bond breaks as **O1–C9** forms.
- The acyl–oxygen bond **C9–O11** breaks.
- The transferred hydrogen forms **O11–H17**, regenerating a hydroxyl end on the shortened polymer chain.

This is a concerted four-centre transesterification in the model. It forms the six-membered lactide ring **O1–C2–C4–O6–C7–C9** and releases one lactide molecule, `CC1OC(=O)C(C)OC1=O`. The remaining chain retains its continuation at the open site on O16. The event is neutral and closed-shell throughout: no radicals or formal charges are created, and one molecule becomes two.

The path check passed: the required **C9–O11** cleavage was matched to the lactide product, and the product count matched one released lactide. Operation counts were **1 committed elementary step, 0 expansions, 0 supplies, 0 withdrawals, and 0 rejected checks**.

The main uncertainty is geometric and kinetic. The sampled pre-reaction conformers did not place O1 close to C9—minimum/median sampled distances were about 4.62/4.95 Å—so the chain must fold substantially, and this tight four-centre path may have a substantial barrier. No transition state or barrier was computed, so this is a structurally consistent proposal rather than a demonstrated low-barrier mechanism. A stepwise ionic route or a six-centre relay was not established in the pool; the engine did not exclude such alternatives.
