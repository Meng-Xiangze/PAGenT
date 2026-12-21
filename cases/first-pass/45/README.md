# Case 45

[All questions](../README.md) · [Operation record](record.json)

**reported** · declared target matched · 14 requests

## Original question

An unoxidized polyethylene article is kept in heated air next to an unlimited supply of tert-butyl hydroperoxide. Propose a plausible elementary pathway by which tert-butyl hydroperoxide leads to a hydroperoxide group on the polyethylene chain.

## Starting pool

Submitted SMILES · `[*:1]CC[*:2].O=O.CC(C)(C)OO`

Mapped structures in the initial material pool

`*[CH2:1][CH2:2]*`

`[O:3]=[O:4]` · X3Sigma_g-

`[CH3:5][C:6]([CH3:7])([CH3:8])[O:9][O:10][H:11]`

### Modelling assumptions

The polyethylene article is represented by a regular linear methylene repeat with unknown continuation at both ends.

Air is represented by molecular O2; nitrogen and other inert components are omitted.

Heated means thermal conditions without stated illumination.

Tert-butyl hydroperoxide is supplied in excess, so one molecule is explicitly entered and further equivalents are permitted.

## Retained pathway

![Retained steps](path.svg)

Each row shows the participating species. The engine checked these edits against the material pool. It did not establish kinetics, chemical preference or agreement with the original question.

1. **Homolysis ↔ recombination** · Break O9–O10 · O9 unpaired e⁻ 0→1 · O10 unpaired e⁻ 0→1

2. **Radical 3-centre relay** · Form O9–H12 · C1 implicit H 2→1 · C1 unpaired e⁻ 0→1 · O9 unpaired e⁻ 1→0

3. **Homolysis ↔ recombination** · Form C1–O3 · O3–O4 2→1 · C1 unpaired e⁻ 1→0 · O4 unpaired e⁻ 0→1 · O3–O4 triplet→∅

4. **Radical 3-centre relay** · Form O4–H19 · Break O18–H19 · O4 unpaired e⁻ 1→0 · O18 unpaired e⁻ 0→1

### Declared endpoint

- chain · `[C&H1]-O-[O&H1]`

## Computation

no new calculation

## First answer

## Proposed pathway (verified in the pool, path confirmed)

**Result:** the polyethylene repeat `[*:1]C–C[*:2]` (atoms 1–2) loses a methylene hydrogen at C1 and gains an–O–O–H group there, ending as the chain hydroperoxide `[C&H1]–O–[O&H1]` (motif C1–O3–O4–H19). Endpoint check matched atoms [1,3,4]; the C1–C2 backbone bond and both open sites s1/s2 are retained, so this is chain hydroperoxide on the polymer, not chain scission.

All steps ran thermally in the dark (0 photons stated).

### Elementary steps

1. **Initiation – O–O homolysis of t‑BuOOH** (atoms 9–10, step 1).
 O9–O10 order 1→0, one unpaired electron on each oxygen: t‑BuO• (O9) + HO• (O10–H11).
 Basis: the O–O bond of a hydroperoxide is the weak bond; precedent R1 is thermal ROOH homolysis in the isolated molecule. Radicals persist; spin coupling is unassigned.

2. **H abstraction from the polymer by t‑BuO•** (step 2).
 O9 takes H12 from C1: C1–H12 1→0, O9–H12 0→1; unpaired electron moves from O9 to C1. Products: t‑BuOH (mol_7) + secondary chain radical at C1. t‑BuO• is a strong alkoxyl abstractor, and the secondary chain C–H is the most favourable site on PE (cf. trend A2: tertiary > secondary > primary).

3. **O₂ capture by the chain radical** (step 3).
 C1–O3 formed (0→1); O3–O4 double bond 2→1; the triplet O₂ pair becomes the C–O σ bond and the remaining unpaired electron sits on terminal O4: secondary alkylperoxyl radical. Precedent A4 (barrierless alkyl + O₂ → ROO•).

4. **Chain transfer from a second t‑BuOOH** (step 4; one further equivalent drawn in, permitted as an unlimited supply; atoms 13–19).
 O4 abstracts H19 from O18 of t‑BuOOH: O18–H19 1→0, O4–H19 0→1, unpaired electron left on O18 in t‑BuOO•. This gives the chain hydroperoxide C1–O3–O4–H19 and regenerates a peroxyl radical that can run the same propagation on another chain (mol_11, radical on O18).

Net: PE–CH₂– + 2 t‑BuOOH + O₂ → PE–CH(OOH)– + t‑BuOH + t‑BuOO• (+ HO• from initiation). Atom counts were conserved at every committed step, and charge stayed 0 throughout.

### What was checked and what was not

- Confirmed: 4 committed elementary steps, 1 pool supplement, 0 expansions, 0 withdrawals, 0 rejected step checks; the endpoint cleavage/chain checks passed and every product step links back through the edited atoms.
- Basis for the *choice* of route: alkoxyl radical H-abstraction is the classic initiation/chain-transfer step for peroxides; the -OOH H is the transferable hydrogen. The engine verified bond orders, electron bookkeeping, radical counts and the target motif – it does not verify barriers.
- Unresolved: the barrier of step 1 in a condensed PE article, cage escape of the geminate t‑BuO•/HO• pair, and whether HO• (still present as mol_5, unreacted in this trace) or O₂ addition/β-scission channels compete. Triplet→singlet spin handling in step 3 is bookkept as a radical-pair combination, not a computed surface crossing. The medium/phase of the real article and any diffusion limits are not modelled. An alternative accepted route through HO• abstraction, or ROOH decomposition at a neighbouring chain, was not tested and is not excluded.
