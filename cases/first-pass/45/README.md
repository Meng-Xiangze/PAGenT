# Case 45

[All questions](../README.md) · [Operation record](record.json)

**reported** · declared target matched · 12 requests

## Original question

An unoxidized polyethylene article is kept in heated air next to an unlimited supply of tert-butyl hydroperoxide. Propose a plausible elementary pathway by which tert-butyl hydroperoxide leads to a hydroperoxide group on the polyethylene chain.

## Starting pool

Submitted SMILES · `*CCC*.CC(C)(C)OO.O=O`

Mapped structures in the initial material pool

`*[CH2:1][CH2:2][CH2:3]*`

`[CH3:4][C:5]([CH3:6])([CH3:7])[O:8][O:9][H:12]`

`[O:10]=[O:11]` · X3Sigma_g-

### Modelling assumptions

The polyethylene is represented by a three-methylene open window; the unreacted repeating period is one methylene unit with two continuation sites.

Heated air supplies O2 as triplet oxygen; no water or photochemical condition was stated.

Tert-butyl hydroperoxide is present as an unlimited co-reactant, represented here by one molecule; additional molecules may be supplied as needed.

The target is taken to be the common secondary hydroperoxide on an internal polyethylene backbone carbon.

## Retained pathway

![Retained steps](path.svg)

Each row shows the participating species. The engine checked these edits against the material pool. It did not establish kinetics, chemical preference or agreement with the original question.

1. **Homolysis ↔ recombination** · Break O8–O9 · O8 unpaired e⁻ 0→1 · O9 unpaired e⁻ 0→1

2. **Radical 3-centre relay** · Form O8–H13 · C2 implicit H 2→1 · C2 unpaired e⁻ 0→1 · O8 unpaired e⁻ 1→0

3. **Homolysis ↔ recombination** · Form C2–O10 · O10–O11 2→1 · C2 unpaired e⁻ 1→0 · O11 unpaired e⁻ 0→1 · O10–O11 triplet→∅

4. **Radical 3-centre relay** · Form O11–H20 · Break O19–H20 · O11 unpaired e⁻ 1→0 · O19 unpaired e⁻ 0→1

### Declared endpoint

- chain · `[C;X4;H1](-[C])(-[C])-[O;H0]-[O;H1]`

## Computation

no new calculation

## First answer

The path was confirmed: **4 accepted steps, 0 expansions, 1 supplied molecule, 0 withdrawals, 0 rejected checks**, and the endpoint test matched at atoms 1‑2‑3‑10‑11 (`[C;X4;H1](-[C])(-[C])-[O;H0]-[O;H1]`) — an internal CH carbon of the original chain now carrying –O–O–H, with both original open sites s1/s2 untouched, i.e. the chain is not cut and no side group was added.

## The four verified elementary steps

**1 — Thermal initiation: O–O homolysis of *tert*-butyl hydroperoxide.**
O8–O9 lost one bond order (1→0) and each oxygen gained one unpaired electron: *t*BuO• (O8) + H–O• (O9–H12). Nothing was added to make this happen — it is the weak O–O bond of the hydroperoxide itself acting as the thermally labile site under the heated condition. (Compare the R1 precedent for thermal ROOH homolysis; that card is for an isolated ROOH, and a crystal environment would be a different starting system.)

**2 — Hydrogen abstraction from the chain.**
The *tert*-butoxyl radical took the backbone H (H13) from CH₂ carbon C2 via a 3-centre relay: O8–H13 formed, C2–H broke (C2 implicit H 2→1), and the unpaired electron moved from O8 to C2. Formally this yields *t*BuOH (mol_7) plus a secondary backbone radical. A2 supports the *direction* of this trend (abstraction from secondary C–H is calculated to be easier than from primary), which is why an internal methylene was chosen as the site — that choice of position was my judgment, not something the engine checked.

**3 — O₂ capture by the backbone radical.**
Triplet O₂ (drawn as •O10–O11•) recombined with C2: C2–O10 formed, O10–O11 went to a single bond, and one unpaired electron remained on the terminal O11. Product: R–O10–O11•, a secondary alkylperoxyl on the chain. This is the same kind of step as the A4/A6 precedents (R• + O₂ → ROO•, no entrance barrier on the reported profiles); it is *not* free superoxide formation.

**4 — Chain transfer from a second hydroperoxide.**
The peroxyl O11 abstracted the hydroperoxidic hydrogen H20 from a freshly supplied *t*BuOOH molecule: O11–H20 formed, O19–H20 broke, unpaired electron left on O19. Pool after: chain hydroperoxide (mol_10, C2(H1)–O10–O11–H20) and *t*BuOO• (mol_11).

So the answer to the question is the sequence **ROOH → RO• (+ HO•) → backbone radical → peroxyl → backbone ROOH**, with the hydroperoxide hydrogen supplied by the excess *tert*-butyl hydroperoxide rather than by O₂.

## What remains unchecked

- **Leaving radicals.** The •OH from step 1 (mol_5) and the *t*BuOO• from step 4 (mol_11) are still in the pool. In a real system both would abstract H (or recombine), so step 4 would close a propagation cycle rather than terminate it. I stopped once the requested endpoint was met; I did not explore whether *t*BuOO• attacking the chain is competitive.
- **Spin.** Merging a doublet carbon radical with triplet O₂ to give a doublet peroxyl formally changes the overall spin multiplicity. The engine records the O₂ term and the product's unpaired electrons but does not test spin conservation or intersystem-crossing probability (the A5 card likewise leaves spin conversion probability and cage branching undetermined). Treat this step as a chemically plausible drawing, not a computed surface.
- **No barriers were calculated here.** I used no calculation for this pathway; the precedents quoted are analogies and differ in system (gas-phase small radicals, isolated ROOH, crystalline peroxyls). In particular, no absorption was invoked — the O–O homolysis is a thermal, dark step; saturated C–H and C–C bonds were not assumed to photolyse.
- **Hydroxyl fate and regioselectivity** (secondary vs. terminal CH₃, and whether •OH rather than *t*BuO• does the first abstraction) are unverified choices; the endpoint pattern only requires *a* CH hydroperoxide site on the chain, which is satisfied.
