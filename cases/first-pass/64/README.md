# Case 64

[All questions](../README.md) · [Operation record](record.json)

**reported** · declared target matched · 16 requests

## Original question

Consider poly(ethylene terephthalate) (PET) exposed to light in air. Propose a plausible sequence of elementary reactions that releases free terephthalic acid. The pathway must include a Norrish type I cleavage.

## Starting pool

Submitted SMILES · `[*:1]OCCOC(=O)c1ccc(cc1)C(=O)[*:2].O=O`

Mapped structures in the initial material pool

`*[O:1][CH2:2][CH2:3][O:4][C:5](=[O:6])[c:7]1[cH:8][cH:9][c:10]([C:13](*)=[O:14])[cH:11][cH:12]1`

`[O:15]=[O:16]` · X3Sigma_g-

### Modelling assumptions

Air is modeled as molecular oxygen only.

The PET chain is represented by its regular ethylene terephthalate repeat with open continuation sites.

Aromatic ester carbonyl photochemistry is modeled as Norrish type I cleavage on the acyl–oxygen bond.

## Retained pathway

![Retained steps](path.svg)

Each row shows the participating species. The engine checked these edits against the material pool. It did not establish kinetics, chemical preference or agreement with the original question.

1. **Homolysis ↔ recombination** · Break C13–O22 · C13 unpaired e⁻ 0→1 · O22 unpaired e⁻ 0→1

2. **Radical 3-centre relay** · C13 implicit H 0→1 · C13 unpaired e⁻ 1→0 · C20 implicit H 2→1 · C20 unpaired e⁻ 0→1

3. **Homolysis ↔ recombination** · Break O4–C5 · O4 unpaired e⁻ 0→1 · C5 unpaired e⁻ 0→1

4. **Homolysis ↔ recombination** · Form C5–O15 · O15–O16 2→1 · C5 unpaired e⁻ 1→0 · O16 unpaired e⁻ 0→1 · O15–O16 triplet→∅

5. **Radical 3-centre relay** · Form O16–H31 · C2 implicit H 2→1 · C2 unpaired e⁻ 0→1 · O16 unpaired e⁻ 1→0

6. **4-centre cyclic concerted** · Form C13–O16 · Break O15–O16 · Form O15–H32 · C13 implicit H 1→0

### Declared endpoint

- free · `O=C(O)c1ccc(C(=O)O)cc1`
- cleaved · `[C:1](=O)(c)[O:2]`

## Computation

no new calculation

## First answer

The engine accepted and confirmed the pathway (`path_id` 71dfd8525ea1): 6 steps, 1 chain expansion, 0 extra supplies, 0 withdrawals, 0 rejected checks. Conditions recorded: gas phase, illumination with no photon cap (2 absorption events recorded, 1 per Norrish I cleavage).

## The verified sequence (atom numbers from the numbered pool)

**Preparation** — the PET repeat unit written initially had only one ester link in full; I expanded at open site s2, which added the next ethylene terephthalate unit (atoms 17–30) so that C13 now carries a real acyl–O bond (C13–O22) instead of a bare continuation mark. No new reagent was added: the O₂ written from "air" (mol_2, triplet) was used in step 4, and the H donors were C–H bonds of neighbouring repeat units already in the pool.

1. **Norrish type I (acyl–O homolysis), 1 photon** — C13–O22 → C13• (acyl radical) + •O22 (alkoxy radical); the chain splits in two. This is a 2-centre open-chain TS.
2. **Radical 3-centre relay** — C13• abstracts a hydrogen from C20 of the next glycol unit: C13–H forms, C20–H breaks, the radical moves to C20. The terephthalate half is now the aryl aldehyde Ar–C13(=O14)H and the neighbouring fragment carries the radical.
3. **Second Norrish type I, 1 photon** — O4–C5 homolysis gives the acyl radical at C5 and an alkoxy radical •O4 on the departing glycol fragment. This is the step that matches the requested cleaved ester bond; after it, the terephthalate unit (C5, O6, ring 7–12, C13, O14) is a free molecule with no open sites.
4. **Acyl radical + ³O₂ → acylperoxyl** (recombination reverse) — C5• + •O15–O16• of triplet O₂ gives C5–O15–O16•; O₂ order 2→1 and only O16 keeps the unpaired electron.
5. **Radical 3-centre relay** — O16• takes a C–H hydrogen from C2 of the ethylene glycol fragment: O16–H31 forms, C2–H breaks. Product: the acyl hydroperoxide (peracid) C5(=O6)–O15–O16–H, radical transferred to C2.
6. **4-centre cyclic concerted step (peracid + aldehyde)** — O16 bonds to the aldehyde carbon C13, the formyl H32 migrates to O15 while O15–O16 breaks. Net: C13–O16 formed, C13–H broken, O15–H formed, O15–O16 broken, no charge or radical change. Result: free terephthalic acid, C5(=O6)(O15–H) and C13(=O14)(O16–H), closed shell (mol_12).

**Endpoint matches reported by confirm_path:** `cleaved` [C:1]\(=O)(c)[O:2] matched with broken bond 4–5; `free` O=C(O)c1ccc(C(=O)O)cc1 absent before and present (1 copy) after.

## What this is and is not

- The electron bookkeeping, bond orders, valences, molecule counts and the two requested endpoint features were checked. Barriers, excited-state accessibility and radical-pair spin were **not** verified; the absorption count of 2 is a hypothesis I recorded once at each Norrish I step, not a verified yield.
- Step 4 uses the precedent that acyl radicals add O₂ with a C–O bond (A6); the ³O₂ → acylperoxyl step is written in the engine representation of triplet O₂ as •O–O•.
- Step 6 is a Baeyer–Villiger-type hydride shift from the aldehyde to the leaving peroxy oxygen. I chose the *intermolecular* H-donors for steps 2 and 5 (C20 and C2 of adjacent repeat units) rather than the terephthalate's own ring C–H bonds, because aromatic C–H abstraction would have left a ring radical in the product. That choice is my chemical judgment; in air, O₂ trapping of the C13 acyl radical is a competing fate (which would give a second peroxyl, not the aldehyde).
- The two residual macroradicals left behind (one at O22 and C20 on the "next unit" fragment, one at O4 and C2 on the glycol fragment) are not quenched in this path; they are the chain-end radicals that would ordinarily continue autoxidation. No alternative route was excluded by the engine — only these six steps were tested.
