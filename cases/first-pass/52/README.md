# Case 52

[All questions](../README.md) · [Operation record](record.json)

**reported** · declared target matched · 11 requests

## Original question

Poly(methyl methacrylate) (PMMA), repeating unit –CH2–C(CH3)(COOCH3)–, undergoes thermo-oxidative aging in air in the dark, with no irradiation. Propose a plausible elementary pathway that forms a hydroperoxide group (C–OOH) on the PMMA backbone. The hydroperoxide must still be on the polymer at the end.

## Starting pool

Submitted SMILES · `[*]CC(C)(C(=O)OC)[*].O=O`

Mapped structures in the initial material pool

`*[CH2:1][C:2](*)([CH3:3])[C:4](=[O:5])[O:6][CH3:7]`

`[O:8]=[O:9]` · X3Sigma_g-

### Modelling assumptions

PMMA is represented by the shortest complete repeat period with two open backbone continuations.

Oxygen from air is represented as triplet O2 (O=O).

Dark thermal aging excludes photochemical excitation; the exact temperature is unspecified.

The requested backbone hydroperoxide is interpreted as arising at a PMMA backbone methylene carbon after hydrogen abstraction and oxygen capture.

## Retained pathway

![Retained steps](path.svg)

Each row shows the participating species. The engine checked these edits against the material pool. It did not establish kinetics, chemical preference or agreement with the original question.

1. **Radical 3-centre relay** · O8–O9 2→1 · Form O8–H12 · C1 implicit H 2→1 · C1 unpaired e⁻ 0→1 · O9 unpaired e⁻ 0→1 · O8–O9 triplet→∅

2. **Homolysis ↔ recombination** · Form C1–O10 · O10–O11 2→1 · C1 unpaired e⁻ 1→0 · O11 unpaired e⁻ 0→1 · O10–O11 triplet→∅

3. **Radical 3-centre relay** · O8–O9 1→2 · Break O8–H12 · Form O11–H12 · O9 unpaired e⁻ 1→0 · O11 unpaired e⁻ 1→0 · O8–O9 ∅→unknown

### Declared endpoint

- chain · `[*][CH]([O][OH])C(C)(C(=O)OC)[*]`

## Computation

no new calculation

## First answer

## Pathway (as accepted by the engine)

**Starting pool:** one PMMA repeat period written with two open backbone sites (`[*]CH2–C(CH3)(C(=O)OCH3)[*]`, atom 1 = backbone CH₂, atom 2 = quaternary C) plus one molecule of air oxygen as triplet O₂ (O8–O9, •O–O•). Conditions recorded: dark (0 photons), no bulk medium stated. n = 1.

**Step 1 (accepted, step 1) — H-atom abstraction from the backbone CH₂.**
`primitive.radical_3center_relay`, roles a = O8, b = H@1 (H12), c = C1. Real edits: C1–H12 1→0, O8–O9 2→1, O8–H12 0→1; radical appears on C1 and O9. Products: polymer backbone radical at C1 + hydroperoxyl radical •OOH. The proton-free radical relay is the open four-centre TS the engine recorded (C1, O8, O9, H12); no electronic rearrangement was applicable because the two unpaired electrons sit on two different molecules.

**Step 2 (accepted, step 2) — O₂ capture by the backbone radical.**
A second O₂ molecule (added once as an air supply, atoms 10/11) recombines with the C1 radical: `primitive.homolysis_recombination`, roles a = C1, b = O10. Real edits: C1–O10 0→1, O10–O11 2→1; C1 radical 1→0, O11 radical 0→1. Product: a polymer-bound **peroxyl radical** –CH(OO•)–. This is the classic barrierless ROO• capture step (card A4/A6 are precedents for alkyl/acetyl radicals adding O₂; here the acceptor is triplet O₂).

**Step 3 (accepted, step 3) — conversion of the peroxyl radical to the hydroperoxide.**
`primitive.radical_3center_relay`, roles a = O11 (peroxyl radical O), b = H@8 (H12), c = O8. Real edits: O11–H12 0→1, O8–H12 1→0, O8–O9 1→2. Product: the hydroperoxide **–CH(O–O–H)–** on the backbone (C1–O10–O11–H12) plus an O₂ molecule. The hydroperoxide stays attached to the chain — it was never cleaved off.

## Endpoint check
`confirm_path` on path `f802109b4f28` returned **confirmed**: the retained chain motif `[*][CH]([O][OH])C(C)(C(=O)OC)[*]` matched (atoms 1,2,3,4,5,6,7,10,11). Operations: 3 accepted steps, 1 supply added, 0 expansions, 0 withdrawals, 0 rejected step checks. No withdrawal of any accepted step was needed; no transcription refinement was required.

## What is and is not established
- The verified atom-level facts are: one backbone C–H bond broken, a C–O bond formed to an O₂-derived oxygen, and an O–H formed on the terminal oxygen — i.e. a genuine C–OOH on the PMMA backbone.
- **Energetics were not computed.** The engine checks bonds, electron bookkeeping and the declared target only. In particular, direct H abstraction by ground-state ³O₂ (step 1) is thermodynamically uphill (C–H BDE ≫ HOO–H BDE); in real thermo-oxidative aging this route is normally preceded by an independent initiation event (trace radical, peroxide homolysis, or oxidation at the quaternary-carbon neighbourhood/ester methyl), and step 1 should be read as the propagation-stage H-abstraction written with O₂ for the oxygen source. Unassigned spin coupling of the radical pairs and the electronic term of the liberated O₂ (recorded as *unknown*; the engine drew O=O) were not resolved, and no barrier or rate was tested for any step.
- Alternatives (e.g. peroxyl from the ester-side methyl, or hydroperoxide generation via a chain-end/tertiary route, or bimolecular Russell-type termination to alcohols/ketones) were **not** excluded by the engine; they were simply not run. The card set gives analogies only (A4, A6 for O₂ capture; R1 warns that ROOH O–O homolysis in an isolated molecule differs from a crystal environment), and analogy alone gives no barrier here.
