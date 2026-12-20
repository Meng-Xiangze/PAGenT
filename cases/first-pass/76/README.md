# Case 76

[All questions](../README.md) · [Operation record](record.json)

**reported** · declared target matched · 10 requests

## Original question

Poly(methyl methacrylate) (PMMA), repeating unit –CH2–C(CH3)(COOCH3)–, is exposed to hydroxyl radicals (HO•) in air. The hydroxyl radicals are in unlimited supply. Propose a plausible elementary pathway, initiated by HO•, that forms a hydroperoxide group (C–OOH) on the PMMA chain. The hydroperoxide must still be on the chain at the end.

## Starting pool

Submitted SMILES · `[*:1]CC(C)(C(=O)OC)[*:2].O=O.[OH]`

Mapped structures in the initial material pool

`*[CH2:1][C:2](*)([CH3:3])[C:4](=[O:5])[O:6][CH3:7]`

`[O:8]=[O:9]` · X3Sigma_g-

`[O:10][H:11]`

### Modelling assumptions

Air supplies molecular oxygen, represented as triplet O2; the hydroxyl radical is written as a neutral •OH radical.

The one-period PMMA window is representative of the stated repeating unit –CH2–C(CH3)(COOCH3)– and its continuations are left open.

The hydroperoxide site on the PMMA chain is unspecified by the question.

## Retained pathway

![Retained steps](path.svg)

Each row shows the participating species. The engine checked these edits against the material pool. It did not establish kinetics, chemical preference or agreement with the original question.

1. **Radical 3-centre relay** · Form O10–H19 · C1 implicit H 2→1 · C1 unpaired e⁻ 0→1 · O10 unpaired e⁻ 1→0

2. **Homolysis ↔ recombination** · Form C1–O8 · O8–O9 2→1 · C1 unpaired e⁻ 1→0 · O9 unpaired e⁻ 0→1 · O8–O9 triplet→∅

3. **Radical 3-centre relay** · Form O9–H20 · O9 unpaired e⁻ 1→0 · C18 implicit H 2→1 · C18 unpaired e⁻ 0→1

### Declared endpoint

- chain · `C-O-[O&H1]`

## Computation

no new calculation

## First answer

## Proposed pathway (verified in the pool)

The confirmed path uses three elementary steps and one chain expansion, with the hydroperoxide carbon remaining on the PMMA backbone.

1. **Initiation by HO•: H abstraction from PMMA**
   - The hydroxyl radical O10 abstracts a hydrogen from backbone CH₂ carbon C1.
   - O10–H forms, making water; C1 becomes a chain-bound carbon radical.
   - This is recorded as a radical 3-centre relay: C1–H breaks, O10–H forms.

2. **O₂ addition to the chain radical**
   - Triplet O₂ adds at C1.
   - C1–O8 forms, and the O8–O9 bond is reduced from double to single; the terminal O9 is left as the peroxyl radical.
   - This gives the chain-bound peroxyl radical C1–O8–O9•.

3. **Hydrogen transfer to the peroxyl radical**
   - O9• abstracts H20 from a neighboring backbone CH₂ carbon C18 through an intramolecular 3-centre relay.
   - O9–H20 forms and C18 becomes a carbon radical.
   - The product contains the chain-bound hydroperoxide **C1–O8–O9–H20**.

## Endpoint and accounting

- **Endpoint verified:** the hydroperoxide motif `C-O-[O&H1]` matched chain atoms **C1–O8–O9**, so the hydroperoxide remains attached to the PMMA chain.
- **Chain retention:** the same connected PMMA chain remains; its open continuation sites remain present.
- **Byproduct:** water formed from the initiating HO• plus the abstracted hydrogen.
- **Residual radical:** C18 remains a carbon radical on the chain; this is consistent with an initiation/propagation sequence in air and could undergo further O₂ addition.
- **Operations:** 3 accepted steps, 1 chain expansion, 0 withdrawals, 0 rejected checks, 0 additional supplies.

No DFT barrier was computed. The C18 H-abstraction used an intramolecular relay with a sampled O9···C18 distance of about 4.09–4.51 Å; that geometry is a plausibility check only, not a barrier. An intermolecular abstraction from another PMMA chain is also chemically reasonable and was not excluded by the engine. Spin and surface-crossing details were not independently verified.
