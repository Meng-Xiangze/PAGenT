# Case 81

[All questions](../README.md) · [Operation record](record.json)

**reported** · declared target matched · 27 requests

## Original question

Poly(ethylene terephthalate) (PET), repeating unit –O–CH2CH2–O–C(=O)–C6H4–C(=O)–, is exposed to hydroxyl radicals (HO•) in air. The hydroxyl radicals are in unlimited supply. Propose a plausible elementary pathway, initiated by HO•, that leads to oxidative chain scission and forms a carboxylic acid chain end on the PET fragments.

## Starting pool

Submitted SMILES · `[*:1]OCCOC(=O)c1ccc(cc1)C(=O)[*:2].[OH].O=O`

Mapped structures in the initial material pool

`*[O:1][CH2:2][CH2:3][O:4][C:5](=[O:6])[c:7]1[cH:8][cH:9][c:10]([C:13](*)=[O:14])[cH:11][cH:12]1`

`[O:15][H:18]`

`[O:16]=[O:17]` · X3Sigma_g-

### Modelling assumptions

The PET chain is represented by one regular –O–CH2CH2–O–C(=O)–C6H4–C(=O)– repeat with open continuation ports.

Air is modeled as molecular triplet oxygen; hydroxyl radicals are supplied without a finite dose.

Oxidative scission occurs at the ethylene glycol/ester backbone region and the carboxylic acid chain end is obtained after oxidation of the carbon-centered fragment produced by β-scission.

## Retained pathway

![Retained steps](path.svg)

Each row shows the participating species. The engine checked these edits against the material pool. It did not establish kinetics, chemical preference or agreement with the original question.

1. **Radical 3-centre relay** · Form O15–H19 · C3 implicit H 2→1 · C3 unpaired e⁻ 0→1 · O15 unpaired e⁻ 1→0

2. **Homolysis ↔ recombination** · Form C3–O16 · O16–O17 2→1 · C3 unpaired e⁻ 1→0 · O17 unpaired e⁻ 0→1 · O16–O17 triplet→∅

3. **Radical 3-centre relay** · Form O17–H34 · O17 unpaired e⁻ 1→0 · C21 implicit H 2→1 · C21 unpaired e⁻ 0→1

4. **Homolysis ↔ recombination** · Break O16–O17 · O16 unpaired e⁻ 0→1 · O17 unpaired e⁻ 0→1

5. **Radical 3-centre relay** · Break C2–C3 · C3–O16 1→2 · C2 unpaired e⁻ 0→1 · O16 unpaired e⁻ 1→0

6. **Closed-shell 3-centre relay** · C5–O6 2→1 · Form C5–O15 · O6 charge 0→-1 · O15 charge 0→1

7. **Closed-shell 3-centre relay** · Form O6–H18 · Break O15–H18 · O6 charge -1→0 · O15 charge 1→0

8. **4-centre cyclic concerted** · Break O4–C5 · Form O4–H18 · C5–O6 1→2 · Break O6–H18

### Declared endpoint

- cleaved · `[C:1](=[O])(c)-[O:2]-[CH2]`
- chain · `c-C(=O)-[O&H1]`

## Computation

no new calculation

## First answer

## Proposed pathway (verified in the pool)

**Overall idea:** HO• abstracts a backbone H from the ethylene glycol unit; O₂ capture gives a peroxyl radical; H transfer to a neighbouring PET chain gives a hydroperoxide; O–O homolysis gives an alkoxyl radical; β-scission cleaves the backbone and produces a mixed anhydride; hydrolysis of that anhydride gives the aromatic carboxylic acid chain end.

### Elementary steps accepted

1. **Initiation / H abstraction**
   - HO• (O15) abstracts H from methylene C3, the carbon adjacent to ester O4.
   - Verified changes: O15–H19 forms, C3–H breaks; O15 radical disappears, C3 becomes a carbon radical.
   - Products: H₂O and a C3-centred PET radical.

2. **O₂ capture**
   - C3 radical combines with triplet O₂ (O16–O17).
   - Verified changes: C3–O16 forms and O16–O17 bond order decreases; O17 becomes the terminal peroxyl radical.
   - Product: C3–O16–O17•.

3. **Radical-chain H transfer to a second PET chain**
   - Peroxyl O17• abstracts H34 from methylene C21 of a second PET chain.
   - Verified changes: O17–H34 forms, C21–H breaks; radical shifts to C21.
   - Products: C3–O16–O17–H hydroperoxide and a C21 radical on the second chain.\
   - A second PET chain was added as one allowed supply, not as an extra chemical step.

4. **Hydroperoxide O–O homolysis**
   - O16–O17 breaks.
   - Verified changes: O16 and O17 each gain one unpaired electron.
   - Products: C3–O16• alkoxyl radical and regenerated •OH (O17–H34).

5. **Backbone β-scission**
   - The C3–C2 bond breaks while C3–O16 becomes a double bond.
   - Verified changes: C2–C3 1→0; C3–O16 1→2; radical moves from O16 to C2.
   - Products: O1–C2 radical fragment and the mixed anhydride Ar–C5(=O6)–O4–C3(=O16)H.
   - This is the actual C–C scission of the PET repeat.

6–8. **Hydrolysis of the mixed anhydride to the carboxylic acid end**
   - Step 6: water O15 attacks carbonyl C5; C5–O6 2→1; O15 becomes +1 and O6 −1 in a zwitterionic tetrahedral intermediate.
   - Step 7: proton H18 transfers from O15 to O6; both charges return to zero, giving the neutral gem-diol.
   - Step 8: concerted four-centre elimination: H18 transfers from O6 to leaving O4 while C5–O4 breaks and C5=O6 reforms.
   - Verified cleavage: **C5–O4** broken.
   - Verified chain end: **C5(=O6)–O15–H19** attached to aromatic C7, i.e. Ar–C(=O)OH.
   - The O4-containing fragment becomes formic acid, H–C3(=O16)–O4–H18.

## Endpoint verification

`confirm_path` confirmed the declared endpoint:

- **Cleaved bond:** atoms **[4,5]**, the original ester C(=O)–O bond, at step 8.
- **Carboxylic acid chain motif:** atoms **[5,6,7,15]** with O15–H19, corresponding to `c-C(=O)-[O&H1]`.
- **Unlinked cleavages:** none.
- **Steps:** 8 accepted.
- **Supplies added:** 1 (second PET chain for H donation).
- **Expansions:** 0.
- **Withdrawals:** 1. An earlier two-step attempt was intentionally withdrawn because it placed a radical on C2 before β-scission; this was a withdrawal, not a rejected step.
- **Rejected step checks:** 0.
- No unresolved transcription error was reported.

## Uncertainty and scope

The engine verified atom connectivity, electron bookkeeping and the declared structural targets. It does not establish barriers, spin-surface crossing probabilities or kinetic branching. No DFT barrier was computed. The exact competition between intramolecular H transfer, intermolecular H transfer, O₂ trapping of the C2 radical, radical termination and other oxidative routes in real PET remains unresolved. The C2 radical and the C21 radical on the second chain remain unquenched in this declared endpoint; they are plausible propagation/termination intermediates in air but are not required by the stated carboxylic-acid target.
