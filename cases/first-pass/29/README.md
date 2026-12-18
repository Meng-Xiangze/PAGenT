# Case 29

[All questions](../README.md) · [Operation record](record.json)

**reported** · declared target matched · 17 requests

## Original question

Consider poly(ethylene terephthalate) (PET) undergoing hydrolysis in alkaline aqueous solution. Propose a plausible sequence of elementary reactions that releases free terephthalate.

## Starting pool

Submitted SMILES · `[*:1]OCCOC(=O)c1ccc(C(=O)[*:2])cc1.[OH-].O`

Mapped structures in the initial material pool

`*[O:1][CH2:2][CH2:3][O:4][C:5](=[O:6])[c:7]1[cH:8][cH:9][c:10]([C:11](*)=[O:12])[cH:13][cH:14]1`

`[O-:15][H:17]`

`[O:16]([H:18])[H:19]`

### Modelling assumptions

PET is represented by its standard linear repeat unit; the written window has two open continuation sites at the ether O and the acyl carbon.

Alkaline aqueous solution is modeled with explicit hydroxide ion and water; the medium is bulk water.

Free terephthalate is taken as the terephthalate dianion, since the solution is alkaline.

No oxidation, photochemistry, or other polymer modification is intended.

## Retained pathway

![Retained steps](path.svg)

Each row shows the participating species. The engine checked these edits against the material pool. It did not establish kinetics, chemical preference or agreement with the original question.

1. **Closed-shell 3-centre relay** · C5–O6 2→1 · Form C5–O15 · O6 charge 0→-1 · O15 charge -1→0

2. **Closed-shell 3-centre relay** · Break O4–C5 · C5–O6 1→2 · O4 charge 0→-1 · O6 charge -1→0

3. **Closed-shell 3-centre relay** · Form O4–H17 · Break O15–H17 · O4 charge -1→0 · O15 charge 0→-1

4. **Closed-shell 3-centre relay** · C11–O12 2→1 · Form C11–O34 · O12 charge 0→-1 · O34 charge -1→0

5. **Closed-shell 3-centre relay** · C11–O12 1→2 · Break C11–O25 · O12 charge -1→0 · O25 charge 0→-1

6. **Closed-shell 3-centre relay** · Form O25–H35 · Break O34–H35 · O25 charge -1→0 · O34 charge 0→-1

### Declared endpoint

- free · `[O-]C(=O)c1ccc(C(=O)[O-])cc1`
- cleaved · `[C:1](=O)[O:2]`

## Computation

no new calculation

## First answer

The declared endpoint was reached and verified: `confirm_path` confirms the cleavage of the ester bond O4–C5 (marked pair `[4,5]`) and the appearance of free terephthalate dianion `[O-]C(=O)c1ccc(C(=O)[O-])cc1`. The exploration used 6 accepted elementary steps, 1 chain expansion, 1 added hydroxide supply, 0 withdrawals, and 0 rejected step checks (`n = 7`).

## Proposed sequence in the material pool

Start: one PET repeat unit window `[*:1]O–CH₂–CH₂–O–C(=O)–C₆H₄–C(=O)[*:2]`, plus OH⁻ (O15–H17) and water, in bulk water. The chain was expanded once at s2 to expose the neighbouring repeat unit’s ester oxygen O25, making the inter-unit ester bond C11–O25 explicit. A second OH⁻ (O34–H35) was added as part of the alkaline aqueous supply.

1. **Nucleophilic addition to the C5 ester carbonyl**\
   Hydroxide O15 attacks C5; the C5=O6 π bond opens.\
   `polar_3center_relay`: O15–C5 forms (0→1), C5–O6 becomes single (2→1); O15 −1→0, O6 0→−1.\
   Product: tetrahedral intermediate at C5.

2. **Collapse of the C5 tetrahedral intermediate**\
   O6 reforms C5=O6 while C5–O4 breaks, releasing the glycol alkoxide O4⁻.\
   `polar_3center_relay`: C5–O6 1→2, C5–O4 1→0; O6 −1→0, O4 0→−1.\
   Products: carboxylic acid at C5 (C5–O15–H17) and alkoxide fragment O4⁻–C3–C2–O1.

3. **Proton transfer to the glycol alkoxide**\
   O4⁻ abstracts H17 from C5–O15–H17.\
   `polar_3center_relay`: O4–H17 forms, O15–H17 breaks; O4 −1→0, O15 0→−1.\
   Products: C5 carboxylate (O15⁻) on the aromatic fragment and neutral glycol alcohol O4–H17.

4. **Nucleophilic addition to the C11 ester carbonyl**\
   The second hydroxide O34 attacks C11; C11=O12 π bond opens.\
   `polar_3center_relay`: O34–C11 forms, C11–O12 2→1; O34 −1→0, O12 0→−1.\
   Product: tetrahedral intermediate at C11.

5. **Collapse of the C11 tetrahedral intermediate**\
   O12 reforms C11=O12 while C11–O25 breaks, releasing alkoxide O25⁻ on the next unit.\
   `polar_3center_relay`: C11–O12 1→2, C11–O25 1→0; O12 −1→0, O25 0→−1.\
   Products: carboxylic acid at C11 (C11–O34–H35) and alkoxide fragment O25⁻–C24–C23–O22–C21(=O20)–Ar–C30(site).

6. **Proton transfer to the second alkoxide**\
   O25⁻ abstracts H35 from C11–O34–H35.\
   `polar_3center_relay`: O25–H35 forms, O34–H35 breaks; O25 −1→0, O34 0→−1.\
   Products: terephthalate dianion C5(=O6)O15⁻ / C11(=O12)O34⁻ (free, no open sites) and neutral alcohol O25–H35 on the next unit.

## Final verified pool
- **mol_13**: free terephthalate dianion `[O-]C(=O)c1ccc(C(=O)[O-])cc1` (atoms 5–15,34), matching the declared free product.
- **mol_8**: glycol alcohol HO–C₃–C₂–O₁ with open site s1 on O1.
- **mol_14**: next repeat-unit fragment bearing an alcohol at O25 and open site s1 on C30.
- **mol_3**: water remains unreacted.

## Scope and omissions
The engine verified atom connectivity, charge and electron bookkeeping, and the declared endpoint. It did not test activation barriers, kinetics, or competing pathways; the sequence is a chemically plausible alkaline ester-hydrolysis mechanism, not a claim about the rate-determining step or relative barrier heights. No structural transcription errors remained unresolved.
