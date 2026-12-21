# Case 45

[All questions](../README.md) · [Operation record](record.json)

**reported** · declared target matched · 13 requests

## Original question

An unoxidized polyethylene article is kept in heated air next to an unlimited supply of tert-butyl hydroperoxide. Propose a plausible elementary pathway by which tert-butyl hydroperoxide leads to a hydroperoxide group on the polyethylene chain.

## Starting pool

Submitted SMILES · `[*]CC[*].CC(C)(C)OO.O=O`

Mapped structures in the initial material pool

`*[CH2:1][CH2:2]*`

`[CH3:3][C:4]([CH3:5])([CH3:6])[O:7][O:8][H:11]`

`[O:9]=[O:10]` · X3Sigma_g-

### Modelling assumptions

The polyethylene is a regular linear -CH2CH2- chain with no pre-existing oxidation.

The stated heated air is represented by thermal molecular O2 in the gas phase, with no illumination.

One tert-butyl hydroperoxide molecule is placed in the pool as the first of the stated unlimited supply; additional molecules may be supplied as needed.

The hydroperoxide may occur at any accessible secondary backbone carbon of the polyethylene.

## Retained pathway

![Retained steps](path.svg)

Each row shows the participating species. The engine checked these edits against the material pool. It did not establish kinetics, chemical preference or agreement with the original question.

1. **Homolysis ↔ recombination** · Break O7–O8 · O7 unpaired e⁻ 0→1 · O8 unpaired e⁻ 0→1

2. **Radical 3-centre relay** · Form O8–H14 · C1 implicit H 2→1 · C1 unpaired e⁻ 0→1 · O8 unpaired e⁻ 1→0

3. **Homolysis ↔ recombination** · Form C1–O9 · O9–O10 2→1 · C1 unpaired e⁻ 1→0 · O10 unpaired e⁻ 0→1 · O9–O10 triplet→∅

4. **Radical 3-centre relay** · Form O10–H21 · Break O20–H21 · O10 unpaired e⁻ 1→0 · O20 unpaired e⁻ 0→1

### Declared endpoint

- chain · `[C&X4]-[O&X2&H0]-[O&X2&H1]`

## Computation

no new calculation

## First answer

## Proposed pathway (verified)

The question asks how tert‑butyl hydroperoxide (TBHP), in heated air, can put a hydroperoxide group onto an otherwise unoxidized polyethylene chain. The route below was built and verified atom‑by‑atom in the pool; the endpoint `[C&X4]-[O&X2&H0]-[O&X2&H1]` (a secondary C–OO–H on the backbone) was confirmed, with all four steps feeding the product and no unlinked cleavages.

### Starting situation
- Linear –CH₂CH₂– polyethylene, one chosen secondary carbon **C1** (atom 1) flanked by C2 and C12.
- Triplet O₂ (atoms 9, 10), dark, gas phase (heated air).
- TBHP (atoms 3–7, 8 + O–H 11), with a second TBHP supplied later as the H donor.

### Step 1 — Initiation: O–O homolysis of TBHP
O7–O8 single bond breaks → **tBuO•** (O7) + **HO•** (O8–H11). This is the standard thermal radical source for TBHP in heated gas; the engine leaves the two radical spins unassigned, which is fine for separated gas‑phase radicals.

### Step 2 — H abstraction from the backbone
**HO•** abstracts one secondary hydrogen from C1 (3‑centre relay C1···H14···O8) → **H₂O** (O8 with H11, H14) + a **secondary backbone radical C1•**. The abstracted H came from atom 1 (H14), which is traced in the record.

### Step 3 — O₂ capture (autoxidation)
The secondary radical C1• adds triplet O₂ across C1–O9: C1–O9 forms and the O=O π bond becomes a single O9–O10 bond, leaving the unpaired electron on the terminal oxygen → the chain‑bound **peroxyl radical C1–O9–O10•**. This is the barrierless alkyl + O₂ capture step (precedent A4/A6); note the engine showed this uses the reverse of the homolysis rule, not a free‑superoxide pathway.

### Step 4 — Propagation: H transfer from TBHP
The peroxyl radical O10• abstracts the hydroperoxide hydrogen H21 from a fresh TBHP molecule (3‑centre relay O10···H21···O20): O10–H21 forms and O20–H21 breaks → **PE–C1–O9–O10–H** (the required secondary hydroperoxide, confirmed: atoms 1–9–10 with C1 as `C&X4`, O9 as `O&X2&H0`, O10 as `O&X2&H1`) plus a regenerated **tBuOO•** (O20•). This regenerated peroxyl is the chain‑carrying radical, which is why the reaction can continue.

### Net result in the pool
- **mol_10**: polyethylene chain now bearing –O–O–H at the secondary carbon C1 (verified endpoint).
- **mol_7**: H₂O from the abstracted backbone H.
- **mol_4**: tBuO• (radical from step 1).
- **mol_11**: tBuOO• (radical from step 4).

Operations: 4 accepted steps, 1 chain expansion, 1 supply addition, 0 withdrawals, 0 rejections.

### What the engine did and did not check
- The engine verified connectivity, bond orders, unpaired‑electron bookkeeping and the declared structural target (`endpoint_verified: true`). It does **not** prove kinetics or rule out alternatives.
- The O–O homolysis barrier, the H‑abstraction barrier and the H‑transfer barrier were not computed here; the choice of this route rests on documented radical‑chemistry precedents (A4: barrierless alkyl + O₂; R1: thermal ROOH O–O homolysis; A2 trend: secondary C–H abstraction), not on a calculation in this medium.
- Radical‑pair spin coupling after homolysis and the fate of the residual tBuO•/tBuOO• radicals (termination vs. further propagation) are unverified; they persist as separate radicals in the final pool.
- Other plausible routes (e.g., tBuO• as the abstractor, or a different H‑donor) were not excluded and were not tested.
