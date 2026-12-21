# Case 76

[All questions](../README.md) · [Operation record](record.json)

**reported** · declared target matched · 9 requests

## Original question

Poly(methyl methacrylate) (PMMA), repeating unit –CH2–C(CH3)(COOCH3)–, is exposed to hydroxyl radicals (HO•) in air. The hydroxyl radicals are in unlimited supply. Propose a plausible elementary pathway, initiated by HO•, that forms a hydroperoxide group (C–OOH) on the PMMA chain. The hydroperoxide must still be on the chain at the end.

## Starting pool

Submitted SMILES · `[*:1]CC(C)(C(=O)OC)[*:2].O=O.[OH]`

Mapped structures in the initial material pool

`*[CH2:1][C:2](*)([CH3:3])[C:4](=[O:5])[O:6][CH3:7]`

`[O:8]=[O:9]` · X3Sigma_g-

`[O:10][H:11]`

### Modelling assumptions

PMMA is treated as a regular linear saturated polymer with repeat unit -CH2-C(CH3)(COOCH3)-.

Air supplies triplet dioxygen, represented as O=O; hydroxyl radicals are represented as [OH] and are available in unlimited supply.

The exact polymer site of hydroperoxide formation is not specified; a plausible site is a backbone CH2 or side-chain CH3, and the required endpoint is a polymer-bound C-OOH group.

The pathway is a radical chain; inferred byproducts such as water and radicals on other PMMA segments are not separately required.

No chain scission or crosslinking is required by the request.

## Retained pathway

![Retained steps](path.svg)

Each row shows the participating species. The engine checked these edits against the material pool. It did not establish kinetics, chemical preference or agreement with the original question.

1. **Radical 3-centre relay** · Form O10–H12 · C1 implicit H 2→1 · C1 unpaired e⁻ 0→1 · O10 unpaired e⁻ 1→0

2. **Homolysis ↔ recombination** · Form C1–O8 · O8–O9 2→1 · C1 unpaired e⁻ 1→0 · O9 unpaired e⁻ 0→1 · O8–O9 triplet→∅

3. **Radical 3-centre relay** · Form O9–H13 · C3 implicit H 3→2 · C3 unpaired e⁻ 0→1 · O9 unpaired e⁻ 1→0

### Declared endpoint

- chain · `[C&X4]-[O&X2]-[O&X2&H1]`

## Computation

no new calculation

## First answer

A plausible radical-chain pathway was constructed and verified in the PMMA material pool.

### Elementary steps

1. **Hydroxyl-radical initiation — backbone C–H abstraction**
   - HO• (O10) abstracts one backbone hydrogen (H12) from the PMMA –CH2– carbon C1.
   - Products: water, O10–H11/H12, and a PMMA backbone carbon radical at C1.
   - The hydroperoxide precursor therefore starts at a backbone –CH•– site.

2. **Oxygen capture — formation of a chain-bound peroxyl radical**
   - The C1 radical combines with triplet O2 at O8, forming the C1–O8 bond while retaining the O8–O9 bond.
   - One unpaired electron remains on O9, giving the polymer-bound peroxyl radical
     –C1(O8–O9•)–.
   - No free superoxide is proposed; the dioxygen is captured directly by the carbon radical.

3. **Hydrogen transfer — formation of the hydroperoxide**
   - The terminal peroxyl oxygen O9 abstracts a hydrogen (H13) from the side-chain methyl group C3 of the same PMMA repeat unit.
   - This forms O9–H13 and leaves a radical at C3.
   - The final chain-bound group is **–C1–O8–O9–H13**, i.e. a PMMA-bound C–OOH hydroperoxide. The second radical is a side-chain –CH2• on the same repeat unit, so the process is a radical chain-transfer step rather than chain scission.

### Checks and accounting

- `confirm_path` succeeded for path `db6dca3c04ff`.
- The required polymer-chain motif `[C&X4]-[O&X2]-[O&X2&H1]` was matched at atoms **1–8–9**, confirming that the hydroperoxide remains covalently attached to the PMMA chain.
- Operations recorded: **3 accepted elementary steps, 0 expansions, 0 supplements, 0 withdrawals, 0 rejected step checks**.
- No transcription refinement was needed.
- The disconnected water byproduct is retained in the pool; the carbon radical produced at C3 is also retained, consistent with a continuing radical chain.

The engine confirms connectivity, electron bookkeeping and the requested endpoint. It does not establish the actual barrier or kinetics; in particular, conformational access to the methyl C–H by the tethered peroxyl radical is geometrically plausible but remains a kinetic assumption rather than a computed result.
