# Case 76

[All questions](../README.md) · [Operation record](record.json)

**reported** · declared target matched · 9 requests

## Original question

Poly(methyl methacrylate) (PMMA), repeating unit –CH2–C(CH3)(COOCH3)–, is exposed to hydroxyl radicals (HO•) in air. The hydroxyl radicals are in unlimited supply. Propose a plausible elementary pathway, initiated by HO•, that forms a hydroperoxide group (C–OOH) on the PMMA chain. The hydroperoxide must still be on the chain at the end.

## Starting pool

Submitted SMILES · `*CC(C)(C(=O)OC)*.[OH].O=O`

Mapped structures in the initial material pool

`*[CH2:1][C:2](*)([CH3:3])[C:4](=[O:5])[O:6][CH3:7]`

`[O:8][H:11]`

`[O:9]=[O:10]` · X3Sigma_g-

### Modelling assumptions

The written period *CC(C)(C(=O)OC)* represents the regular PMMA repeat –CH2–C(CH3)(COOCH3)– with carbon–carbon junction bonds between repeats.

Hydroxyl radical ([OH]) is present in excess, and atmospheric oxygen is represented as ground-state O=O.

The hydroperoxide site on the PMMA chain is not specified, so the product may form at any accessible chain position; no temperature, solvent, or illumination conditions were stated.

## Retained pathway

![Retained steps](path.svg)

Each row shows the participating species. The engine checked these edits against the material pool. It did not establish kinetics, chemical preference or agreement with the original question.

1. **Radical 3-centre relay** · Form O8–H12 · C1 implicit H 2→1 · C1 unpaired e⁻ 0→1 · O8 unpaired e⁻ 1→0

2. **Homolysis ↔ recombination** · Form C1–O9 · O9–O10 2→1 · C1 unpaired e⁻ 1→0 · O10 unpaired e⁻ 0→1 · O9–O10 triplet→∅

3. **Radical 3-centre relay** · Form O10–H13 · C3 implicit H 3→2 · C3 unpaired e⁻ 0→1 · O10 unpaired e⁻ 1→0

### Declared endpoint

- chain · `[CX4]-[OX2]-[OX2;H1]`

## Computation

no new calculation

## First answer

The pathway is complete and the engine confirmed the endpoint: the chain now carries a hydroperoxide group, verified on atoms C1–O9–O10(H13) by the SMARTS `[CX4]-[OX2]-[OX2;H1]`. Operations recorded: 3 accepted elementary steps, 0 supply additions, 0 chain expansions, 0 withdrawals, 0 rejected step checks.

**Accepted elementary steps**

1. **H abstraction by HO• (radical 3‑centre relay).** The hydroxyl radical (O8) abstracts one hydrogen from the backbone methylene C1: O8–H forms, C1–H breaks. Products: a water molecule (O8 with two hydrogens) and a chain‑centred radical at C1 (unpaired electron moves from O8 to C1; all counts and charge conserved).

2. **O₂ capture (homolysis ↔ recombination run in reverse).** The C1 radical combines with one oxygen of triplet O₂ (O9–O10); a C1–O9 σ bond forms and the O9–O10 bond drops from its diradical/double description to a single bond, pairing one unpaired electron and leaving the other on O10. Result: a chain‑bound peroxyl radical, C1–O9–O10•.

3. **Hydrogen transfer to the peroxyl radical (radical 3‑centre relay).** The terminal peroxyl oxygen O10 abstracts a hydrogen (H13) from the methyl carbon C3 of the same repeat unit: O10–H forms and the C3–H bond breaks, moving the unpaired electron to C3. Result: a closed‑shell hydroperoxide –C1–O9–O10–H retained on the PMMA chain, plus a chain carbon radical at the former methyl carbon.

**Net result:** PMMA–H + HO• + O₂ → PMMA(–OOH) + H₂O, with a carbon radical left on the chain. That radical is exactly the species that would re‑enter the usual autoxidation propagation (R• + O₂ → ROO•), so the sequence is self‑consistent with HO•‑initiated oxidation in air; an additional HO• could also abstract the hydroperoxide hydrogen or propagate further.

**Caveats.** The engine verified connectivity, atom/charge balance, electron bookkeeping and the endpoint motif only — no barriers, rate constants, or product distribution were computed, and untested alternatives are not excluded by this run. In step 3 the hydrogen donor was the neighbouring methyl within the single repeat window; in real PMMA any accessible chain C–H could serve, making that step effectively intra‑ or intermolecular chain H‑abstraction. No temperature, solvent, or light conditions were stated, so the pathway is a plausible elementary sequence rather than a kinetically established one.
