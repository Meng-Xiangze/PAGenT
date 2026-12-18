# Case 81

[All questions](../README.md) · [Operation record](record.json)

**reported** · declared target matched · 16 requests

## Original question

Poly(ethylene terephthalate) (PET), repeating unit –O–CH2CH2–O–C(=O)–C6H4–C(=O)–, is exposed to hydroxyl radicals (HO•) in air. The hydroxyl radicals are in unlimited supply. Propose a plausible elementary pathway, initiated by HO•, that leads to oxidative chain scission and forms a carboxylic acid chain end on the PET fragments.

## Starting pool

Submitted SMILES · `[*:1]OCCOC(=O)c1ccc(C(=O)[*:2])cc1.[OH].O=O`

Mapped structures in the initial material pool

`*[O:1][CH2:2][CH2:3][O:4][C:5](=[O:6])[c:7]1[cH:8][cH:9][c:10]([C:11](*)=[O:12])[cH:13][cH:14]1`

`[O:15][H:18]`

`[O:16]=[O:17]` · X3Sigma_g-

### Modelling assumptions

PET is represented by one regular –O–CH2CH2–O–C(=O)–C6H4–C(=O)– period with open ports retained at the ester-like O and carbonyl C.

Hydroxyl radical is neutral HO• and is available in excess; air is represented as neutral triplet O2.

No bulk water phase, photosensitization or metal catalyst is assumed unless generated in the radical pathway.

Hydrogen transfers required after radical formation can come from another PET methylene site or from the radical pool; unspecified small byproducts and termination products are unrestricted.

## Retained pathway

![Retained steps](path.svg)

Each row shows the participating species. The engine checked these edits against the material pool. It did not establish kinetics, chemical preference or agreement with the original question.

1. **Radical 3-centre relay** · Form O15–H33 · C3 implicit H 2→1 · C3 unpaired e⁻ 0→1 · O15 unpaired e⁻ 1→0

2. **Homolysis ↔ recombination** · Form C3–O16 · O16–O17 2→1 · C3 unpaired e⁻ 1→0 · O17 unpaired e⁻ 0→1 · O16–O17 triplet→∅

3. **Radical 3-centre relay** · Form O17–H34 · C2 implicit H 2→1 · C2 unpaired e⁻ 0→1 · O17 unpaired e⁻ 1→0

4. **Homolysis ↔ recombination** · Break O16–O17 · O16 unpaired e⁻ 0→1 · O17 unpaired e⁻ 0→1

5. **Radical 3-centre relay** · Break C3–O4 · C3–O16 1→2 · O4 unpaired e⁻ 0→1 · O16 unpaired e⁻ 1→0

6. **Radical 3-centre relay** · Form O4–H35 · C3 implicit H 1→0 · C3 unpaired e⁻ 0→1 · O4 unpaired e⁻ 1→0

### Declared endpoint

- cleaved · `[c:1][CX3:2](=[OX1])[OX2:3][CX4:4]`
- chain · `[OX2H1][CX3](=[OX1])c1ccc([CX3](=[OX1])[OX2H0])cc1`

## Computation

no new calculation

## First answer

## Verified pathway (6 elementary steps, 1 chain expansion, 0 supplies, 0 withdrawals, 0 rejected checks)

The engine confirmed the stored path `4054b79a3476`: the ester C–O bond between atoms 3 and 4 is gone (`cleaved`, broken bond [3,4]), and the aryl fragment carries the acid motif (`chain`, matched atoms 4, 5, 6, 7–14, 24).

**Step 1 — H abstraction by HO•.** HO• (O15) takes a methylene hydrogen H33 from the –O–CH₂– carbon C3: O15–H33 formed, C3–H33 broken, unpaired electron moved to C3. Products: water (mol_5) + an α-oxy carbon radical on the PET chain.

**Step 2 — O₂ capture.** C3• recombines with triplet O₂ (O16–O17) at O16: C3–O16 formed, O₂ π bond reduced 2→1, unpaired electron ends on the terminal O17 (peroxyl radical, –CH(OO•)–).

**Step 3 — hydroperoxide.** The peroxyl O17• abstracts a hydrogen H34 from the adjacent methylene C2: O17–H34 formed, C2–H34 broken, radical left on C2. This gives the hydroperoxide –CH(OOH)–.

**Step 4 — O–O homolysis.** The weak peroxide bond O16–O17 breaks, one unpaired electron on each oxygen: the C3-centred alkoxy radical (C3–O16•) plus HO• (O17–H34). This returns a hydroxyl radical to the pool, consistent with the unlimited HO• supply.

**Step 5 — β-scission (the chain scission).** The alkoxy radical expels the ester oxygen: C3–O16 goes 1→2 (C3=O16, aldehyde terminus on the glycol fragment) and the C3–O4 bond breaks 1→0, leaving the unpaired electron on O4. This is the step that severs the PET backbone: one fragment is O1–CH₂(C2)–CH(=O16) (mol_12), the other is the acyl fragment •O4–C5(=O6)–C₆H₄–C11(=O12)–O24–… (mol_13).

**Step 6 — acid formation.** The acyloxy-type radical O4• abstracts the aldehydic hydrogen H35 from C3: O4–H35 formed, C3–H35 broken, radical moved to C3 (acyl radical •C3(=O16)–). O4 now bears H, i.e. the terephthalate fragment ends in –C(=O)–OH.

Net result (atoms only, as checked by the engine): a carboxylic-acid-ended terephthalate fragment HO–C(=O)–C₆H₄–C(=O)–O–(chain) (mol_13) and a glycol-derived fragment O(chain)–CH₂–CH•–C(=O)?? no — O(chain)–CH₂(C2, radical)–C3(=O16) acyl radical (mol_12), plus water and HO•.

## What the engine did and did not establish

- Checked step by step: atom roles, connectivity, charge and unpaired-electron bookkeeping, net charge 0 throughout, conserved element counts, and the two declared endpoint patterns. Every check passed on the first proposal; nothing was rejected and nothing was withdrawn.
- One non-chemical expansion at the open port was made first, to expose the neighbouring ester oxygen O24 so the declared carboxyl/ester end motif could be matched.
- Not verified: any barrier, rate or product ratio; radical-pair spin coupling (the receipts explicitly show spin coupling left "unassigned"); O₂ triplet/singlet handling beyond the recorded triplet entry; and no alternative route was excluded.

## Points where chemistry, not the bookkeeping, is the real judgement

- Step 3 is topologically a 3-centre H relay between atoms 1,5 of the same unit, i.e. formally an intramolecular 1,4-H transfer through a five-membered arrangement. That is the weakest link in the sequence: in bulk PET the usual propagation is intermolecular abstraction from a neighbouring chain's methylene (hence an added expansion/supply would be the more realistic variant). The engine checks connectivity, not this geometry.
- Step 5 delivers the acyloxy radical ArC(=O)O•; such radicals also decarboxylate (Ar• + CO₂), which would destroy the terephthalate unit instead of giving the acid. The branch chosen here is H abstraction by ArC(=O)O• from the aldehydic C–H of the co-fragment (step 6), which is the route that produces the requested –COOH end.
- The residual acyl radical •C(=O)– on mol_12 was left in place; its subsequent decarbonylation or O₂ addition was not explored because it is not needed for the declared endpoint. Step 4 is drawn as thermal peroxide homolysis (a spin-pairing issue the engine does not judge); no light was assumed.
- The mechanism description is a bond/electron-accounting plausibility argument, not evidence of energetic accessibility; the textbook Bolland–Gee sequence (abstraction → peroxyl → hydroperoxide → alkoxy → β-scission) is used as the template.
