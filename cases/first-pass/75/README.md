# Case 75

[All questions](../README.md) · [Operation record](record.json)

**reported** · declared target matched · 9 requests

## Original question

Poly(vinyl chloride) (PVC), repeating unit –CH2–CHCl–, is exposed to hydroxyl radicals (HO•) in air. The hydroxyl radicals are in unlimited supply. Propose a plausible elementary pathway, initiated by HO•, that forms a hydroperoxide group (C–OOH) on the PVC backbone. The hydroperoxide must still be on the polymer chain at the end.

## Starting pool

Submitted SMILES · `[*:1]CC(Cl)[*:2].O=O.[OH]`

Mapped structures in the initial material pool

`*[CH2:1][CH:2](*)[Cl:3]`

`[O:4]=[O:5]` · X3Sigma_g-

`[O:6][H:7]`

### Modelling assumptions

The PVC is represented by one shortest open repeat, –CH2–CHCl–, with polymer continuation at both marked sites.

Air is represented by triplet dioxygen; no water or other medium is added.

The hydroxyl radical is included as a separate supply and may be supplied repeatedly because the prompt states it is unlimited.

The required hydroperoxide is attached to a carbon of the PVC backbone, and the chloride need not be lost.

## Retained pathway

![Retained steps](path.svg)

Each row shows the participating species. The engine checked these edits against the material pool. It did not establish kinetics, chemical preference or agreement with the original question.

1. **Radical 3-centre relay** · Form O6–H8 · C1 implicit H 2→1 · C1 unpaired e⁻ 0→1 · O6 unpaired e⁻ 1→0

2. **Homolysis ↔ recombination** · Form C1–O4 · O4–O5 2→1 · C1 unpaired e⁻ 1→0 · O5 unpaired e⁻ 0→1 · O4–O5 triplet→∅

3. **Radical 3-centre relay** · Form O5–H9 · C2 implicit H 1→0 · C2 unpaired e⁻ 0→1 · O5 unpaired e⁻ 1→0

### Declared endpoint

- chain · `C-[O&H0]-[O&H1]`

## Computation

no new calculation

## First answer

The confirmed three-step pathway places a hydroperoxide group directly on the PVC backbone while retaining both chain-extension sites.

### Mechanism

Let the repeat unit be numbered C1–C2(Cl), where C1 is the backbone CH₂ and C2 is the CHCl carbon.

1. **Initiation — H abstraction by HO•**\
   Hydroxyl radical O6 abstracts H8 from backbone carbon C1. This forms water (O6–H7/H8) and leaves a carbon-centered radical at C1. The O6–H8 bond is formed and the C1–H8 bond is broken.

2. **O₂ capture — formation of a backbone peroxyl radical**\
   C1 radical combines with one oxygen, O4, of triplet O₂ (O4–O5). A C1–O4 bond is formed, the O4–O5 double-bond component is reduced to an O–O single bond, and the distal oxygen O5 remains a radical:
   \[
   \ce{chain-C1^. + ^3O2 -> chain-C1-O-O^.}
   \]
   The peroxyl group is therefore already attached to the polymer backbone.

3. **Hydroperoxide formation — H transfer from the neighboring backbone carbon**\
   Terminal peroxyl oxygen O5 abstracts H9 from the adjacent backbone carbon C2 (the CHCl carbon). This forms O5–H9 and leaves a radical at C2:
   \[
   \ce{chain-C1-O-O^. + chain-CHCl- -> chain-C1-O-OH + chain-C^.Cl-}
   \]
   The resulting backbone group is C1–O4–O5–H9, i.e. **C–OOH**, with O4 having no hydrogen and O5 carrying one hydrogen.

### Final state and verification

- The hydroperoxide is on the PVC backbone at C1.
- C1 retains one hydrogen and the C–OOH substituent.
- C2 retains its chlorine and bears the resulting backbone radical.
- Both polymer continuation sites, s1 on C1 and s2 on C2, remain present, so the chain is not cleaved.
- One water molecule is produced in the initiation step; one HO• was consumed. No chloride was lost.
- The engine confirmed the endpoint motif **C–[O with 0 H]–[O with 1 H]** at atoms **[1,4,5]**, with all three accepted steps linked to the product.

### Scope and uncertainty

Operations recorded: **3 steps, 0 expansions, 0 supplement additions, 0 withdrawals, 0 rejected step checks**. No step was withdrawn or rejected. The engine verified connectivity, atom/electron bookkeeping and the declared endpoint; it did **not** establish a barrier, kinetics, radical-pair spin dynamics, or surface-crossing probability. No local DFT calculation was run. Step 3's sampled donor–acceptor distance was about 3.5 Å, which is geometrically compatible with an intramolecular relay but does not by itself establish the barrier; intermolecular H transfer from another chain could also compete.
