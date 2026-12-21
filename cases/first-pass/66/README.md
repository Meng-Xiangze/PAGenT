# Case 66

[All questions](../README.md) · [Operation record](record.json)

**reported** · declared target matched · 11 requests

## Original question

Polyisoprene, repeating unit –CH2–C(CH3)=CH–CH2–, undergoes photo-oxidation under UV light in air. A hydroperoxide group is already present on the chain as the starting point for the photochemistry. Propose a plausible elementary pathway that forms an allylic hydroperoxide group (C–OOH) on the polyisoprene chain. The hydroperoxide must still be on the chain at the end.

## Starting pool

Submitted SMILES · `*CC(COO)=CCCC(C)=CC*.O=O`

Mapped structures in the initial material pool

`*[CH2:1][C:2]([CH2:3][O:4][O:5][H:15])=[CH:6][CH2:7][CH2:8][C:9]([CH3:10])=[CH:11][CH2:12]*`

`[O:13]=[O:14]` · X3Sigma_g-

### Modelling assumptions

The piece of polyisoprene is represented as a two-repeat 1,4-polyisoprene window with open continuation marks.

Because no location for the pre-existing hydroperoxide is specified, it is placed illustratively on an allylic methyl branch as a primary hydroperoxide.

Air is modeled only as triplet O2; nitrogen and other air components are omitted.

UV illumination is recorded without a finite photon dose.

## Retained pathway

![Retained steps](path.svg)

Each row shows the participating species. The engine checked these edits against the material pool. It did not establish kinetics, chemical preference or agreement with the original question.

1. **Homolysis ↔ recombination** · Break O4–O5 · O4 unpaired e⁻ 0→1 · O5 unpaired e⁻ 0→1

2. **Radical 3-centre relay** · Form O5–H16 · O5 unpaired e⁻ 1→0 · C7 implicit H 2→1 · C7 unpaired e⁻ 0→1

3. **Homolysis ↔ recombination** · Form C7–O13 · O13–O14 2→1 · C7 unpaired e⁻ 1→0 · O14 unpaired e⁻ 0→1 · O13–O14 triplet→∅

4. **Radical 3-centre relay** · Form O14–H17 · C10 implicit H 3→2 · C10 unpaired e⁻ 0→1 · O14 unpaired e⁻ 1→0

### Declared endpoint

- chain · `[C&H1](-O-[O&X2&H1])(-C=C)-C`

## Computation

no new calculation

## First answer

The pathway was executed in the pool and confirmed. Path `3665742fc72d`, 4 accepted elementary steps, 0 withdrawals, 0 rejected checks, 0 expansions/supplies; `confirm_path` returned `confirmed: true`, matching the declared chain motif `[C&H1](-O-[O&X2&H1])(-C=C)-C` at pool atoms **[2, 6, 7, 8, 13, 14]** (product_steps 1–4, no required cleavages left unlinked).

## Mechanism as actually executed (atom numbers from the pool)

Starting window: `*CC(COO)=CCCC(C)=CC*` (two 1,4 repeats) + triplet O2 (atoms 13,14). The pre-existing hydroperoxide is C3‑O4‑O5‑H15 on the allylic methyl branch (placed there illustratively, since the question gave no position).

1. **O–O homolysis (step 1, `homolysis_recombination`, a=4, b=5).** Under UV the hydroperoxide O4–O5 bond breaks: O4 stays on the chain as an alkoxyl radical (C3–O4•), O5 leaves as HO• carrying H15. *Unpaired 0→1 on each; O4–O5 1→0.*

2. **Allylic H abstraction (step 2, `radical_3center_relay`, a=O5, b=H@7, c=7).** HO• abstracts an allylic hydrogen (H16) from C7, the CH2 next to C2=C6. Product: water (O5, H15, H16 – the only other molecule in the final pool) plus the allylic radical at C7. *O5–H16 0→1, C7–H16 1→0; unpaired O5 1→0, C7 0→1.*

3. **O2 capture (step 3, radical recombination, a=7, b=13).** The allylic radical C7 combines with triplet O2: C7–O13 forms and the terminal O14 keeps the radical → allylic peroxyl radical C7–O13–O14•; the C2=C6 double bond is untouched. *C7–O13 0→1; unpaired C7 1→0, O14 0→1, O13–O14 remains a single bond.*

4. **Chain propagation / H transfer (step 4, `radical_3center_relay`, a=O14, b=H@10, c=10).** The peroxyl abstracts an allylic H (H17) from the methyl C10 (allylic to C9=C11), giving the hydroperoxide O14–H17 at C7 and an allylic radical at C10. *O14–H17 0→1, C10–H17 1→0; unpaired O14 1→0, C10 0→1.*

**Final pool (2 molecules):** water (O5H2, atom 16 came from C7) and the chain (C10H14O3) now bearing a **secondary allylic hydroperoxide C7(H)(O13–O14–H17)** on the chain, with C2=C6 intact and O(4) radical plus C10 allylic radical remaining on the chain. Net: one O2 (13,14) incorporated, the starting O–O cleaved; the new OOH is covalently on the chain. Element balance C10H16O4 before and after (chain C10H14O3 + H2O).

## What the engine verified and what it did not

- Verified: bond/electron bookkeeping of each accepted step, and that the declared allylic-hydroperoxide chain motif is present in the final pool and is traceable through the edits of steps 1–4.
- **Photochemistry not modelled:** `light.cap = null`, **recorded photons = 0**, `absorption_verified = false`, `electronic_evolution_verified = false`. The UV O–O homolysis is stated as the elementary step; excited-state accessibility and the fate of the caged radical pair were not computed.
- **Spin coupling unassigned:** after steps 2–4 the two radicals are on one chain (O4 with C7, then O4 with O14, finally O4 with C10). The receipts explicitly give "spin coupling on 4,10 unassigned"; neither singlet/triplet diradical character nor intersystem crossing was tested.
- **Bookkeeping nuance in step 3:** the step_facts text narrates O13–O14 "2→1" (triplet O2 treated as a π-bonded species), whereas the actual pool keeps O13–O14 as order 1 and places the unpaired electron on O14 — chemically the correct peroxyl. I committed based on the "after" pool, not the narration wording.
- **No barriers calculated.** The approximate thermochemistry (peroxyl O–H ≈ allylic C–H) is qualitative; the only geometric data is a sampled donor–acceptor distance for step 4 (C10···O14 min 3.45 Å, median 4.54 Å; geometry only). No local DFT was run.
- **Untested alternatives** (the engine did not exclude any): the geminate alkoxyl O4• itself abstracting the allylic H (giving C3–OH), β-scission or cage recombination of the alkoxyl, O2 addition at the alternative resonance terminus C2 of the allylic radical, and abstraction from other allylic C–H sites (C1, C8) instead of C10.
- In the real polymer the H-donor for step 4 would normally be an allylic C–H on a neighbouring repeat or chain; in the two-repeat window it is the same molecule, which is why step 4 was flagged intramolecular.
