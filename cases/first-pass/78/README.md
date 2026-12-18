# Case 78

[All questions](../README.md) · [Operation record](record.json)

**reported** · declared target matched · 18 requests

## Original question

Poly(ethylene oxide) (PEO), repeating unit –CH2CH2–O–, is exposed to hydroxyl radicals (HO•) in air. The hydroxyl radicals are in unlimited supply. Propose a plausible elementary pathway, initiated by HO•, that forms a backbone α-ether hydroperoxide (–CH(OOH)–O–) on the PEO chain. The hydroperoxide must still be on the polymer at the end.

## Starting pool

Submitted SMILES · `[*:1]CCO[*:2].[OH].O=O`

Mapped structures in the initial material pool

`*[CH2:1][CH2:2][O:3]*`

`[O:4][H:7]`

`[O:5]=[O:6]` · X3Sigma_g-

### Modelling assumptions

Air is represented as molecular oxygen O=O in its default triplet state; no water, light, temperature, or pressure was stated.

Hydroxyl radical is represented as neutral [OH] and is assumed to be replenishable without limit as stated.

The PEO chain is represented by one regular repeat period with open continuations at both ends; the inter-repeat bond is O-C.

## Retained pathway

![Retained steps](path.svg)

Each row shows the participating species. The engine checked these edits against the material pool. It did not establish kinetics, chemical preference or agreement with the original question.

1. **Radical 3-centre relay** · Form O4–H8 · C2 implicit H 2→1 · C2 unpaired e⁻ 0→1 · O4 unpaired e⁻ 1→0

2. **Homolysis ↔ recombination** · Form C2–O5 · O5–O6 2→1 · C2 unpaired e⁻ 1→0 · O6 unpaired e⁻ 0→1 · O5–O6 triplet→∅

3. **Homolysis ↔ recombination** · Form O9–O11 · O9 unpaired e⁻ 1→0 · O11 unpaired e⁻ 1→0

4. **Radical 3-centre relay** · Form O6–H10 · Break O9–H10 · O6 unpaired e⁻ 1→0 · O9 unpaired e⁻ 0→1

5. **Radical 3-centre relay** · O9–O11 1→2 · Break O11–H12 · Form H12–O13 · O9 unpaired e⁻ 1→0 · O13 unpaired e⁻ 1→0 · O9–O11 ∅→unknown

### Declared endpoint

- chain · `[C;H1]([O;X2][O;H1])([O;X2][C;X4])[C;X4]`

## Computation

no new calculation

## First answer

The pathway was verified and the declared endpoint is confirmed (`path_id` fabf731678f9). The hydroperoxide remains covalently attached to the PEO chain.

**Verified elementary sequence (5 steps)**

1. **Initiation by HO• — α-H abstraction.**\
   The hydroxyl radical O4 abstracts one H from the backbone carbon C2 adjacent to ether O3.\
   Changes: C2–H is broken; O4–H is formed. Products: H₂O (mol_5) + a polymer α-ether carbon radical at C2.

2. **O₂ addition to the polymer radical.**\
   C2• adds one end of triplet O₂ (O5–O6, drawn as •O–O•).\
   Changes: C2–O5 forms; O5–O6 bond order 2→1; the unpaired electron ends on terminal O6. Product: polymer peroxy radical –C(OO•)–O–.

3. **In-situ H₂O₂ formation from unlimited HO•.**\
   Two additional HO• radicals recombine: O9• + O11• → O9–O11. Product: H₂O₂ (mol_9).

4. **H-atom transfer to the peroxy radical.**\
   The polymer peroxy radical abstracts H10 from H₂O₂: O6• + H10–O9 → O6–H10 + O9•.\
   Products: the polymer α-ether hydroperoxide –CH(OOH)–O– (mol_10) and HO₂• (mol_11). The OOH group is O5–O6–H10 and stays on the polymer.

5. **Radical termination of HO₂•.**\
   A further HO• (O13•) abstracts H12 from HO₂•: O13• + H12–O11 → O13–H12 + O11•, with O9–O11 pairing to O₂.\
   Products: H₂O (mol_14) + O₂ (mol_13). The engine leaves the O₂ electronic term unknown.

**Endpoint match**

The final PEO chain contains the required motif: a backbone carbon C2 bearing one H, an OOH group through O5–O6–H10, an ether O3, and a saturated neighboring carbon C1. The chain-continuity expansions at both open ports were needed only to make the polymer connectivity explicit; the matched endpoint atoms were `[1, 2, 3, 5, 6, 19]`.

**Operation record:** 5 accepted chemical steps, 2 chain expansions, 3 supplemental HO• supplies (allowed by the stated unlimited HO• supply), 0 withdrawals, 0 rejected step checks.

This verifies connectivity, atom/charge/electron bookkeeping, and the declared endpoint. It does not establish a barrier or exclude alternative H-donors; the H₂O₂-assisted H-transfer and HO₂•/HO• termination are proposed as plausible elementary steps in this medium.
