# Case 22

[All questions](../README.md) · [Operation record](record.json)

**reported** · declared target matched · 15 requests

## Original question

Consider a polyurethane made from 4,4′-methylene diphenyl diisocyanate (MDI) and 1,4-butanediol undergoing hydrolysis in acidic aqueous solution. Propose a plausible sequence of elementary reactions that cleaves a urethane linkage.

## Starting pool

Submitted SMILES · `[*:1]OCCCCOC(=O)Nc1ccc(Cc2ccc(NC(=O)[*:2])cc2)cc1.[OH3+]`

Mapped structures in the initial material pool

`*[O:1][CH2:2][CH2:3][CH2:4][CH2:5][O:6][C:7](=[O:8])[N:9]([c:10]1[cH:11][cH:12][c:13]([CH2:14][c:15]2[cH:16][cH:17][c:18]([N:19]([C:20](*)=[O:21])[H:28])[cH:22][cH:23]2)[cH:24][cH:25]1)[H:27]`

`[O+:26]([H:29])([H:30])[H:31]`

### Modelling assumptions

The polyurethane is represented as a regular linear repeat containing one MDI residue and one 1,4-butanediol residue.

The acidic aqueous medium is represented by hydronium ion and bulk water; no specific acid concentration or temperature was stated.

The proposed sequence considers acid-catalyzed hydrolysis of a urethane linkage without fixing whether C-O or C-N cleavage occurs first.

## Retained pathway

![Retained steps](path.svg)

Each row shows the participating species. The engine checked these edits against the material pool. It did not establish kinetics, chemical preference or agreement with the original question.

1. **Closed-shell 3-centre relay** · Form O8–H29 · Break O26–H29 · O8 charge 0→1 · O26 charge 1→0

2. **Closed-shell 3-centre relay** · C7–O8 2→1 · Form C7–O26 · O8 charge 1→0 · O26 charge 0→1

3. **Closed-shell 3-centre relay** · Break O26–H30 · Form H30–O32 · O26 charge 1→0 · O32 charge 0→1

4. **6-centre cyclic concerted** · Break O6–C7 · Form O6–H36 · C7–O8 1→2 · Break O8–H29 · Form H29–O35 · Break O35–H36

5. **4-centre cyclic concerted** · Break C7–N9 · C7–O26 1→2 · Form N9–H31 · Break O26–H31

### Declared endpoint

- cleaved · `[NH:1][C:2](=[O])[O:3]`

## Computation

no new calculation

## First answer

Confirmed: the declared endpoint (cleavage of `[NH:1][C:2](=[O])[O:3]`, broken bond N9–C7) was verified on the 5-step path, with 2 water additions, 0 expansions, 0 withdrawals and 0 rejected step checks.

## Mechanism actually verified in the pool

Starting repeat: `[*:1]O1–C2–C3–C4–C5–O6–C7(=O8)–N9(H27)–Ar…N19(H28)–C20(=O21)–[*:2]` plus H₃O⁺ (O26) and two water molecules (O32, O35). Medium: water.

1. **Carbonyl protonation (3-centre relay).** Hydronium O26–H29 donates H29 to the urethane carbonyl oxygen O8: O26–H29 1→0, O8–H29 0→1; O8 0→+1, O26 +1→0 (water). Acid catalysis: the C7=O8 bond is now activated.
2. **Water addition to C7 (3-centre relay).** The water oxygen O26 uses its lone pair on C7: C7–O26 0→1, C7–O8 2→1; O26 0→+1, O8 +1→0. Product is the tetrahedral intermediate C7(OH8H)(O26H₂⁺)(O6R)(N9HAr) — addition kept separate from cleavage.
3. **Deprotonation of the oxonium (3-centre relay).** O26–H30 goes to a solvent water O32: O26–H30 1→0, O32–H30 0→1; O26 +1→0, O32 0→+1. This gives neutral C7(OH)(OH)(OR)(NHR) and regenerates H₃O⁺ (acid is catalytic over the cycle).
4. **Acyl–O cleavage by a six-centre water relay.** Ring H29–O35–H36–O6–C7–O8: O35–H36 breaks, O6–H36 forms, O6–C7 (the urethane C–O bond) breaks, C7–O8 goes 1→2, O8–H29 breaks and O35–H29 forms. Net: the alkoxy oxygen O6 leaves as R–OH (the 1,4-butanediol-derived end, now the alcohol terminus of that fragment) while C7 becomes the carbamic acid `ArNH–C7(=O8)–O26H`. The water relay avoids a direct four-centre proton transfer on the collapsing tetrahedral carbon; the relay water O35 is recovered unchanged (mol_12, O35 with H29 and H37).
5. **Carbamic acid decarboxylation (4-centre ring).** Ring O26–H31–N9–C7: H31 moves O26→N9, C7–O26 goes 1→2, and C7–N9 breaks. Products: CO₂ (mol_13: O8=C7=O26) and the aryl amine (mol_14): N9 now carries H27 and H31 (ArNH₂), with the second urethane N19–C20(=O21)–[*:2] untouched.

**Net result:** the urethane linkage is destroyed; the drawn repeat is split into a HO–(CH₂)₄–O–[*:1] fragment (mol_10), CO₂, and an ArNH₂ termini-bearing MDI fragment still carrying the other carbamate (mol_14). Overall `urethane + H₂O → amine + CO₂ + alcohol`, with H⁺ relayed through water and returned (O32 as H₃O⁺ at the end). All steps were closed-shell (0 unpaired electrons, no radicals, no charge change per step; total charge remains +1).

## What the engine did and did not check

- The engine verified atom roles, connectivity, bond and electron bookkeeping, element balance per step, and the declared endpoint (N9–C7 absent in the final pool). Five steps accepted, five `none_needed` electronic-state decisions, no withdrawals or rejections (rejection ≠ withdrawal; none occurred here).
- Not verified: activation barriers, solvent-mediated proton-transfer energetics, and whether C–O(alkyl) cleavage with a carbamic acid intermediate is preferred over C–N cleavage giving an amine plus a carbonic-acid monoester; that the 4-centre decarboxylation or the 6-centre water relay is lower in energy than alternatives (e.g. stepwise proton transfers via extra solvent shells) was not tested. Relevant comparisons in the supplied data — water-relay vs direct proton transfer in tetrahedral-intermediate breakdown (H1), keeping addition and acyl–O cleavage as separate steps (A3), water attack with proton transfer to solvent in acid amide hydrolysis (H2) — point the same direction qualitatively, but analogy alone does not establish a barrier here.
- Polymer-level consequences (end-group statistics, degree of depolymerization, subsequent hydrolysis of the surviving urethane N19–C20(=O21)) were not explored.
