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

Air is represented by separate O2 molecules, written O=O and therefore treated as triplet dioxygen; no water or solvent is assumed.

Hydroxyl radicals are represented as neutral [OH] radicals and are available in excess.

The initial H abstraction is taken at the PMMA backbone CH2 position, placing the oxygen functionality directly on the chain; no tacticity or chain-end structure is specified.

## Retained pathway

![Retained steps](path.svg)

Each row shows the participating species. The engine checked these edits against the material pool. It did not establish kinetics, chemical preference or agreement with the original question.

1. **Radical 3-centre relay** · Form O10–H19 · C1 implicit H 2→1 · C1 unpaired e⁻ 0→1 · O10 unpaired e⁻ 1→0

2. **Homolysis ↔ recombination** · Form C1–O8 · O8–O9 2→1 · C1 unpaired e⁻ 1→0 · O9 unpaired e⁻ 0→1 · O8–O9 triplet→∅

3. **Radical 3-centre relay** · Form O9–H20 · O9 unpaired e⁻ 1→0 · C18 implicit H 2→1 · C18 unpaired e⁻ 0→1

### Declared endpoint

- chain · `C-[O&H0]-[O&H1]`

## Computation

no new calculation

## First answer

A verified three-step radical-chain pathway is:

1. **Initiation by H abstraction**
   \[
   \ce{HO^. + ~CH2-C(CH3)(CO2CH3)~ -> H2O + ~CH^. -C(CH3)(CO2CH3)~}
   \]
   The hydroxyl radical removes a backbone hydrogen from the PMMA \(\ce{CH2}\) carbon. The newly formed water contains the original hydroxyl oxygen and both hydrogens.

2. **Oxygen addition**
   \[
   \ce{~CH^. - + O2 -> ~CH(OO^.)-~}
   \]
   The carbon-centred PMMA radical combines with one oxygen of triplet dioxygen. This forms the \(\ce{C-O}\) bond and leaves the terminal oxygen as a peroxyl radical, \(\ce{C-O-O^.}\).

3. **Hydroperoxide formation by H transfer**
   The terminal peroxyl oxygen abstracts a backbone hydrogen from the adjacent PMMA repeat unit on the same chain:
   \[
   \ce{C-O-O^. + ~CH2~ -> C-O-OH + ~CH^.~}
   \]
   This gives the required chain-bound hydroperoxide \(\ce{C-OOH}\) and transfers the radical to the neighbouring backbone carbon, which can continue the oxidative chain process.

The engine confirmed the endpoint motif **\(\ce{C-[O&H0]-[O&H1]}\)**, i.e. \(\ce{C-O-O-H}\), through the linked steps 1–3. The hydroperoxide is attached at a backbone carbon of the same PMMA chain. One chain expansion was used to expose the neighbouring repeat unit, and the final product still contains a carbon-centred radical on that neighbouring unit.

No rejected checks or withdrawals occurred. These are verified elementary bond/electron changes, not a calculated barrier; the relative feasibility of alternative H donors or O₂-addition routes was not established by DFT here.
