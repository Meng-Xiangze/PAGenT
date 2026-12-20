# Case 04

[All questions](../README.md) · [Operation record](record.json)

**reported** · declared target matched · 9 requests

## Original question

Consider a PVC chain whose backbone contains the segment –CH=CH–CH=CH–CHCl–CH2–CHCl–, with hydrogen chloride present, kept in the dark without oxygen. Propose a plausible elementary pathway by which that hydrogen chloride leads to the release of another hydrogen chloride molecule and extends the diene to a triene.

## Starting pool

Submitted SMILES · `[*:1][CH:1]([Cl:11])[CH2:2][CH:3]=[CH:4][CH:5]=[CH:6][CH:7]([Cl:12])[CH2:8][CH:9]([Cl:13])[CH2:10][*:2].[H:15][Cl:14]`

Mapped structures in the initial material pool

`*[CH:1]([CH2:2][CH:3]=[CH:4][CH:5]=[CH:6][CH:7]([CH2:8][CH:9]([CH2:10]*)[Cl:13])[Cl:12])[Cl:11]`

`[Cl:14][H:15]`

### Modelling assumptions

The given backbone segment is embedded in a PVC window that includes one pristine -CHCl-CH2- repeat on the left and one -CH2- on the right so that both open cuts lie at equivalent repeat boundaries.

The hydrogen chloride is catalytic: it is consumed in a protonation/addition step and regenerated in the elimination step.

The extended triene is the six-carbon conjugated sequence formed by dehydrochlorination from the allylic CHCl and the adjacent CH2.

No bulk solvent is specified; the medium is not assumed aqueous or gaseous.

No oxygen or light is present, so no radical or photo-oxidation pathway is considered.

The initial HCl is represented as an explicit H-Cl molecule.

## Retained pathway

![Retained steps](path.svg)

Each row shows the participating species. The engine checked these edits against the material pool. It did not establish kinetics, chemical preference or agreement with the original question.

1. **6-centre cyclic concerted** · C7–C8 1→2 · Break C7–Cl12 · Form Cl12–H15 · Break Cl14–H15 · Form Cl14–H16 · C8 implicit H 2→1

### Declared endpoint

- cleaved · `[CH:7]-[Cl:12]`
- chain · `[C&H1]=[C&H1]-[C&H1]=[C&H1]-[C&H1]=[C&H1]`
- present · `Cl`
- free · `Cl`

## Computation

no new calculation

## First answer

A plausible single-step pathway is a concerted six-centre proton-relay elimination, with the added HCl acting as a shuttle rather than as a source of free ions.

Using the numbered pool, the key atoms are C7 bearing Cl12, the adjacent C8 bearing a β-hydrogen H16, and the external HCl composed of Cl14–H15. In one closed-shell elementary step:

- C7–C8 changes from single to double, producing the new C7=C8 bond.
- C7–Cl12 breaks.
- The β-H16 transfers from C8 to Cl14.
- The original Cl14–H15 bond breaks.
- H15 transfers to the departing Cl12, forming Cl12–H15.

Thus the two resulting HCl molecules are Cl12–H15 and Cl14–H16. One external HCl was consumed, so the overall change is net release of one HCl while the C3=C4–C5=C6 diene is extended through C7=C8 to a six-carbon conjugated triene, C3=C4–C5=C6–C7=C8. The other chlorides and the rest of the PVC chain remain unchanged.

The engine confirmed cleavage of C7–Cl12, the C3–C8 triene segment, and an increase from one to two HCl molecules. It also verified conservation of atoms, no radical formation, zero net charge, and no hypercoordinate intermediate. The operation count is one committed step and one withdrawal; there were no rejected step checks. The withdrawn proposal was an uncommitted, charge-separated protonation of C-bound chlorine to give R–ClH⁺ and Cl⁻; it was discarded before reaction, not recorded as a failure of that chemistry. No barrier or solid-state conformational accessibility was calculated, so the relay is structurally and electron-bookkeeping plausible but its barrier in the PVC matrix remains unverified.
