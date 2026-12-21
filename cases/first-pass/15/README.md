# Case 15

[All questions](../README.md) · [Operation record](record.json)

**reported** · declared target matched · 5 requests

## Original question

A cellulose chain composed of β-1,4-linked glucopyranosyl units, each bearing hydroxyl groups at C2, C3 and C6, undergoes inert thermal pyrolysis under nitrogen, with no O2 and no irradiation. Propose a plausible elementary pathway that thermally eliminates water from a glucose unit, losing the C6 hydroxyl and forming a carbon–carbon double bond between C5 and C6. Water must be released as a product, and the double bond must remain on the polymer.

## Starting pool

Submitted SMILES · `OC[C@H]1O[C@@H](O[*:1])[C@H](O)[C@@H](O)[C@@H]1[*:2]`

Mapped structures in the initial material pool

`*[O:6][C@@H:5]1[O:4][C@H:3]([CH2:2][O:1][H:12])[C@@H:11](*)[C@H:9]([O:10][H:14])[C@H:7]1[O:8][H:13]`

### Modelling assumptions

The polymer is represented by one β-1,4-linked glucopyranosyl repeat with open ports at the anomeric glycosidic oxygen and C4.

The stated thermal pyrolysis is under an inert nitrogen atmosphere with no O2 and no irradiation; no other reagent is supplied.

The water-forming hydrogen is taken from C5, while the C6 hydroxyl oxygen leaves as water, leaving a C5=C6 double bond on the polymer.

## Retained pathway

![Retained steps](path.svg)

Each row shows the participating species. The engine checked these edits against the material pool. It did not establish kinetics, chemical preference or agreement with the original question.

1. **6-centre cyclic concerted** · Break O1–C2 · Form O1–H13 · C2–C3 1→2 · Break O8–H13 · Form O8–H15 · C3 implicit H 1→0

### Declared endpoint

- cleaved · `[CH2:1][OH:2]`
- chain · `[C&H0:1]=[C&H2:2]`
- free · `O`

## Computation

no new calculation

## First answer

A one-step neutral pathway accounts for all three required outcomes: loss of the C6 hydroxyl, formation of a C5=C6 bond retained on the chain, and release of water.

**Proposed elementary step: six-centre cyclic concerted elimination through a neighbouring hydroxyl relay**

Numbering from the verified pool:

- C6 = atom 2; C5 = atom 3.
- The C6–OH group is O1–H12, with O1 bonded to C6.
- A neighbouring C2–OH group is O8–H13, with O8 bonded to C7.
- The C5 hydrogen is H@3, represented after the step as H15.

In one neutral six-centre relay:

1. O1–C2 (the C6–O bond) breaks.
2. C2–C3 changes from single to double: **C6=C5** forms.
3. C3–H15 breaks, transferring the C5 hydrogen to O8.
4. The C2 hydroxyl proton H13 transfers from O8 to O1.
5. O1–H13 forms, while O8–H15 forms, so O8 is regenerated as a hydroxyl.
6. The original C6–OH oxygen O1 leaves as H₂O with H12 and H13.

Thus the water oxygen is the former C6 hydroxyl oxygen, but one of its hydrogens comes from the neighbouring C2 hydroxyl; the C5 hydrogen replaces that proton on O8. This avoids a separated ion pair in the stated gas-phase, dark, oxygen-free medium. No radical or formal charge is generated, and the polymer links at atoms 6 and 11 remain intact.

The engine verified the graph changes, electron bookkeeping, polymer retention, and all endpoint requirements: the C6–O bond is absent, water is produced, and the retained polymer contains a `[C&H0]=[C&H2]` alkene segment. One step, zero expansions, zero supplements, and zero withdrawals were used.

This is a structurally verified proposal, not a demonstrated kinetic preference. The six-centre transition structure is bridged within the existing pyranose framework, and no barrier was calculated; a direct four-centre elimination or stepwise radical/ionic alternatives were not tested. A barrier calculation or isotopic tracing of the hydroxyl protons would distinguish them.
