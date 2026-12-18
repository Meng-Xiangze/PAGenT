# Case 77

[All questions](../README.md) · [Operation record](record.json)

**reported** · declared target matched · 11 requests

## Original question

Polyamide 6 (PA6, nylon 6), repeating unit –(CH2)5–C(=O)–NH–, is exposed to hydroxyl radicals (HO•) in air. The hydroxyl radicals are in unlimited supply. Propose a plausible elementary pathway, initiated by HO•, that forms an N-vicinal backbone hydroperoxide, that is a –CH(OOH)–NH–C(=O)– group on the polyamide chain. The hydroperoxide must still be on the PA6 chain at the end.

## Starting pool

Submitted SMILES · `[*:1]NC(=O)CCCCC[*:2].O=O.[OH]`

Mapped structures in the initial material pool

`*[N:1]([C:2](=[O:3])[CH2:4][CH2:5][CH2:6][CH2:7][CH2:8]*)[H:12]`

`[O:9]=[O:10]` · X3Sigma_g-

`[O:11][H:13]`

### Modelling assumptions

PA6 is represented by one regular repeat unit with two open continuation sites; its continuation bond is the amide C–N bond between copies.

Air is represented by triplet dioxygen, written O=O; hydroxyl radicals are represented as neutral HO radicals in unlimited supply.

No temperature, photon dose, or bulk phase condition was specified.

## Retained pathway

![Retained steps](path.svg)

Each row shows the participating species. The engine checked these edits against the material pool. It did not establish kinetics, chemical preference or agreement with the original question.

1. **Radical 3-centre relay** · Form O11–H32 · C8 implicit H 2→1 · C8 unpaired e⁻ 0→1 · O11 unpaired e⁻ 1→0

2. **Homolysis ↔ recombination** · Form C8–O9 · O9–O10 2→1 · C8 unpaired e⁻ 1→0 · O10 unpaired e⁻ 0→1 · O9–O10 triplet→∅

3. **Radical 3-centre relay** · Form O10–H33 · O10 unpaired e⁻ 1→0 · C26 implicit H 2→1 · C26 unpaired e⁻ 0→1

### Declared endpoint

- chain · `[CH2][CH]([OX2H0][OX2H1])[NX3H1]C(=O)[CH2]`

## Computation

no new calculation

## First answer

The pathway was accepted and the declared endpoint was confirmed.

### Elementary pathway (3 accepted steps)

1. **Hydrogen abstraction by HO•**\
   The hydroxyl oxygen O11 abstracts a hydrogen (H32) from the N-vicinal backbone methylene carbon C8 of PA6.\
   - O11–H32 forms; C8–H32 breaks.\
   - Water is formed from O11, H13 and H32.\
   - C8 becomes a carbon-centred radical.\
   C8 is already bonded to the amide nitrogen N21, so it is the required N-vicinal carbon.

2. **O₂ capture by the backbone radical**\
   The C8 radical recombines with triplet dioxygen (O9–O10) to form C8–O9 and leave an unpaired electron on terminal oxygen O10.\
   - This gives the chain-bound peroxy radical C8–O9–O10•.\
   - The O–O linkage is single in the peroxy product.

3. **Hydrogen transfer to the peroxy radical**\
   O10• abstracts H33 from carbon C26 of a neighbouring PA6 chain.\
   - O10–H33 forms; C26–H33 breaks.\
   - This converts C8–O9–O10• into the hydroperoxide C8–O9–O10–H.\
   - The resulting radical on C26 belongs to the neighbouring chain and could propagate further oxidation; its termination is not required by the question.

### Confirmed endpoint

The hydroperoxide remains covalently attached to the PA6 chain at N-vicinal carbon C8. The confirmed motif is:

–CH₂–CH(OOH)–NH–C(=O)–CH₂–

The engine matched the required chain pattern through atoms **7, 8, 9, 10, 14, 15, 16 and 21**: C7–C8(O9–O10–H)–N21–C15(=O14)–C16.

### Accounting and scope

- Accepted steps: **3**
- Chain expansions: **1**
- Added neighbouring PA6 chain supplies: **1**
- Withdrawals: **0**
- Rejected step checks: **0**
- Endpoint check: **confirmed**

The engine verified connectivity, atom and electron bookkeeping, and the declared endpoint. It did not establish barriers, rates, solvent or bulk-polymer effects, radical-pair spin, surface crossings, or excited-state accessibility; no such conditions were supplied. No alternative untested pathway is claimed to have been excluded.
