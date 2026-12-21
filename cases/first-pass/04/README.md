# Case 04

[All questions](../README.md) · [Operation record](record.json)

**reported** · declared target matched · 15 requests

## Original question

Consider a PVC chain whose backbone contains the segment –CH=CH–CH=CH–CHCl–CH2–CHCl–, with hydrogen chloride present, kept in the dark without oxygen. Propose a plausible elementary pathway by which that hydrogen chloride leads to the release of another hydrogen chloride molecule and extends the diene to a triene.

## Starting pool

Submitted SMILES · `*CC=CC=CC(Cl)CC(Cl)*.[H]Cl`

Mapped structures in the initial material pool

`*[CH2:1][CH:2]=[CH:3][CH:4]=[CH:5][CH:6]([Cl:7])[CH2:8][CH:9](*)[Cl:10]`

`[H:11][Cl:12]`

### Modelling assumptions

The quoted segment is treated as a local window in a PVC backbone; both continuations are represented by open * sites and no chain-end structure is assumed.

The two chlorinated carbons are taken to arise from an otherwise regular PVC sequence, so one normal -CH2- neighbor is included at the left boundary; the right boundary is the shown CHCl carbon and continues into PVC.

HCl is the only stated reagent; no oxygen is present and photochemical initiation is excluded.

Any base required for deprotonation is not an added species; it is represented by reversible proton transfer/ion-pair collapse involving the HCl-derived chloride.

Only the local conversion of the shown diene/chloride segment is considered; remote polymer structure is unchanged.

## Retained pathway

![Retained steps](path.svg)

Each row shows the participating species. The engine checked these edits against the material pool. It did not establish kinetics, chemical preference or agreement with the original question.

1. **6-centre cyclic concerted** · Break C6–Cl7 · C6–C8 1→2 · Form Cl7–H11 · Break H11–Cl12 · Form Cl12–H13 · C8 implicit H 2→1

### Declared endpoint

- chain · `C=C-C=C-C=C`
- free · `[H]Cl`

## Computation

no new calculation

## First answer

A plausible route is a single concerted six-centre proton/chloride relay, requiring no radicals, light or oxygen.

In the numbered pool, the added HCl is H11–Cl12. The reacting part of the chain is C6–Cl7, with C8 as the adjacent CH2 (one hydrogen is H13), attached to C9–Cl10. The verified step uses the cyclic six-centre order

\[
\mathrm{C8,\ C6,\ Cl7,\ H11,\ Cl12,\ H@C8}.
\]

In one elementary step:

- H11–Cl12 breaks and Cl7–H11 forms;
- the C8–H13 bond breaks and Cl12–H13 forms;
- C6–Cl7 breaks while C6–C8 changes from single to double.

Thus one HCl molecule, H11Cl, is formed from the departing polymeric chlorine Cl7 and the hydrogen of the added HCl, while a second HCl molecule, Cl12H13, is formed from the added chloride and the β-hydrogen removed from C8. Since there was one HCl before the step and two afterward, there is a net release of one additional HCl.

The original diene bonds C2=C3–C4=C5 remain intact, and the new C6=C8 bond gives the conjugated triene C2=C3–C4=C5–C6=C8. The other chlorine, C9–Cl10, and the polymer continuations remain. The confirmed chain match was on atoms 2, 3, 4, 5, 6 and 8; the free-HCl count changed from 1 to 2.

This concerted relay is attractive in the stated dark, oxygen-free PVC setting because it avoids a discrete allylic carbocation/chloride ion pair, a tight four-centre elimination, or a chlorine atom with two bonds. The engine verified connectivity, atom balance, charge and radical bookkeeping. It did not verify a barrier or exclude untested ionic, stepwise or radical alternatives; no electronic-structure calculation was run.

Operationally, the confirmed path used 1 elementary step, 0 chain expansions and 0 extra supplies. Two uncommitted proposals were withdrawn, and two check attempts were rejected before the successful call: one for an unsupported two-coordinate chlorine and one for incorrect role naming in the six-centre call. Those did not enter the accepted path.
