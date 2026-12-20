# Case 52

[All questions](../README.md) · [Operation record](record.json)

**needs_attention** · unconfirmed · 3 requests

## Original question

Poly(methyl methacrylate) (PMMA), repeating unit –CH2–C(CH3)(COOCH3)–, undergoes thermo-oxidative aging in air in the dark, with no irradiation. Propose a plausible elementary pathway that forms a hydroperoxide group (C–OOH) on the PMMA backbone. The hydroperoxide must still be on the polymer at the end.

## Starting pool

Submitted SMILES · `[*:1]CC(C)(C(=O)OC)[*:2].O=O`

Mapped structures in the initial material pool

`*[CH2:1][C:2](*)([CH3:3])[C:4](=[O:5])[O:6][CH3:7]`

`[O:8]=[O:9]` · X3Sigma_g-

### Modelling assumptions

PMMA is represented by one methyl methacrylate repeat bearing open continuation sites at both backbone ends.

Air is treated as an O2 supply written as O=O; no water or other medium is added.

The hydroperoxide position on the polymer backbone is not fixed, so any backbone CH2 site may react.

The dark, no-irradiation condition is represented by a zero photon condition.

No reaction steps retained.

### Declared endpoint

- chain · `[C&H1](-O-O-[#1])-*`

## Computation

no new calculation

**Run ended** · The path is unconfirmed or the declared endpoint is unmet.

## Unconfirmed response

A defensible dark thermo-oxidative route is a radical autoxidation sequence, not a concerted addition of O₂ to a backbone C–H bond.

In the recorded pool, the PMMA repeat has backbone CH₂ atom **1** (two H and an open chain continuation), quaternary backbone carbon atom **2**, and triplet O₂ as atoms **8–9** with one unpaired electron on each oxygen. The dark condition fixes photons at 0.

Plausible elementary sequence:

1. **Slow thermal initiation / backbone H abstraction.**\
   Triplet O₂ approaches backbone CH₂ **C1**. One oxygen abstracts one C1–H hydrogen:
   \[
   \ce{PMMA-CH2- + ^3O2 -> PMMA-CH^. + HOO^.}
   \]
   In the pool picture, O8–H forms, the O8 unpaired electron is paired, and C1 gains one unpaired electron; O9 remains the radical centre of HOO•.\
   This is a slow dark initiation step. The spin/cage fate of the resulting radical pair is not established by the structural bookkeeping, so this is not a claim about barrier or spin-conversion efficiency.

2. **O₂ capture by the polymer backbone radical.**\
   A second O₂ molecule from air adds at C1:
   \[
   \ce{PMMA-CH^. + O2 -> PMMA-CH-OO^.}
   \]
   This forms the C1–O bond; the terminal oxygen bears the radical. This is the usual peroxy macroradical propagation step and is consistent with barrierless alkyl-radical/O₂ capture.

3. **Hydroperoxide-forming H transfer.**\
   The terminal O• of PMMA–CH–OO• abstracts a hydrogen from a neighbouring PMMA backbone CH₂ (another repeat or another polymer chain):
   \[
   \ce{PMMA-CH-OO^. + -CH2- -> PMMA-CH-OOH + -CH^. -}
   \]
   The O–O bond is retained; the terminal oxygen becomes O–H. The hydroperoxide is therefore attached directly to the original backbone carbon C1, which still has one hydrogen and its polymer continuation. The new backbone radical can continue autoxidation.

The resulting hydroperoxide site has the recorded polymer motif\
\[
\ce{[C&H1](-O-O-[#1])-*}
\]
that is, a backbone CH bearing –OOH and still bonded into the polymer. No chain scission and no O–O cleavage is required, so the hydroperoxide remains on the polymer at the end.

A direct in-cage recombination of the initial PMMA backbone radical with HOO• would also give C–OOH in one O₂ molecule, but that branch requires spin/cage assumptions and is less representative of ordinary autoxidation. I have not claimed a computed barrier or verified kinetics; the essential unresolved issue is the efficiency of dark initiation and radical-pair spin/cage evolution.
