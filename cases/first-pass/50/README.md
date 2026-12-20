# Case 50

[All questions](../README.md) · [Operation record](record.json)

**reported** · declared target matched · 11 requests

## Original question

Poly(vinyl chloride), repeating unit –CH2–CHCl–, undergoes thermo-oxidative aging in air in the dark, with no irradiation. Propose a plausible elementary pathway that forms a hydroperoxide group (C–OOH) on the PVC backbone. The hydroperoxide must still be on the polymer chain at the end.

## Starting pool

Submitted SMILES · `[*:1][CH2:2][CH:3]([Cl:4])[*:2].O=O`

Mapped structures in the initial material pool

`*[CH2:1][CH:2](*)[Cl:3]`

`[O:4]=[O:5]` · X3Sigma_g-

### Modelling assumptions

Air is represented by neutral molecular O2; nitrogen and other air constituents are not reactive participants.

The polymer is treated as an otherwise regular PVC chain with unspecified continuation beyond the two * ports.

Hydroperoxide location along the backbone is not specified, so any backbone site is allowed.

No light is supplied; the stated dark condition is taken literally.

## Retained pathway

![Retained steps](path.svg)

Each row shows the participating species. The engine checked these edits against the material pool. It did not establish kinetics, chemical preference or agreement with the original question.

1. **Radical 3-centre relay** · O4–O5 2→1 · Form O4–H11 · C1 implicit H 2→1 · C1 unpaired e⁻ 0→1 · O5 unpaired e⁻ 0→1 · O4–O5 triplet→∅

2. **Homolysis ↔ recombination** · Form C1–O9 · O9–O10 2→1 · C1 unpaired e⁻ 1→0 · O10 unpaired e⁻ 0→1 · O9–O10 triplet→∅

3. **Radical 3-centre relay** · Form O10–H12 · C8 implicit H 2→1 · C8 unpaired e⁻ 0→1 · O10 unpaired e⁻ 1→0

### Declared endpoint

- chain · `[C&H1]-O-[O&H1]`

## Computation

no new calculation

## First answer

**Plausible dark thermo-oxidative route**

A radical-chain oxidation can put a hydroperoxide on the PVC backbone without any illumination. One valid elementary sequence is:

1. **Slow initiation by H-atom transfer to ground-state O₂.**\
   A backbone CH₂ carbon (C1) donates a hydrogen (H11) to one oxygen (O4) of triplet O₂.\
   - Broken: C1–H11\
   - Formed: O4–H11\
   - O4–O5 order decreases from 2 to 1\
   - Products: a PVC backbone radical at C1 and a hydroperoxyl radical HOO• (O4–H11 with the radical on O5).

2. **Radical capture of a second O₂.**\
   The backbone radical C1 combines with one oxygen (O9) of another triplet O₂ molecule.\
   - Formed: C1–O9\
   - O9–O10 order decreases from 2 to 1\
   - Product: a chain-bound peroxyl radical, PVC–C1–O9–O10•.\
   This is the standard propagation step in autoxidation; the present calculation does not establish a barrier.

3. **Intramolecular γ-H transfer to the peroxyl terminus.**\
   The terminal peroxyl oxygen O10 abstracts H12 from the backbone γ-carbon C8, which is three carbon–carbon steps from the substituted carbon along the expanded chain.\
   - Broken: C8–H12\
   - Formed: O10–H12\
   - The unpaired electron moves to C8.\
   - The former C1 site now carries C1(H)–O9–O10–H12, i.e. a backbone C–OOH group. The C1–C2 backbone bond and the polymer continuations remain intact.

**Net structural result**

The verified hydroperoxide is on the polymer chain at C1–O9–O10(H). The endpoint match is the required backbone motif **`[C&H1]–O–[O&H1]`**, matched to atoms **[1, 9, 10]**. A second radical, C8•, remains on the chain, and HOO• remains as a separate propagating radical; the question did not require termination.

**Verification and limitations**

- `confirm_path` returned `confirmed: true`, `endpoint_verified: true`.
- Operations recorded: **3 accepted steps, 1 chain expansion, 1 supplementary O₂, 0 withdrawals, 0 rejected step checks**.
- No photon step was used, consistent with the recorded dark condition.
- The engine verified connectivity, atom/charge bookkeeping, unpaired-electron counts, and the declared endpoint. It did not establish kinetic feasibility.
- The γ-H transfer is preferred qualitatively by the cited alkylperoxyl comparison (γ shift below β and α), but that comparison is for a linear crystalline alkylperoxyl, not chlorinated PVC. Sampled C8···O10 distances of roughly 4.1–4.3 Å are only a conformational check, not a transition-state calculation or barrier. No local DFT calculation was run.
- The initial H abstraction by triplet O₂ is expected to be slow; this is a plausible elementary entry under thermal aging, not proof that it dominates over initiation by adventitious radicals or other defects.
