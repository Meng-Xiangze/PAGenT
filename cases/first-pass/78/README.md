# Case 78

[All questions](../README.md) · [Operation record](record.json)

**reported** · declared target matched · 11 requests

## Original question

Poly(ethylene oxide) (PEO), repeating unit –CH2CH2–O–, is exposed to hydroxyl radicals (HO•) in air. The hydroxyl radicals are in unlimited supply. Propose a plausible elementary pathway, initiated by HO•, that forms a backbone α-ether hydroperoxide (–CH(OOH)–O–) on the PEO chain. The hydroperoxide must still be on the polymer at the end.

## Starting pool

Submitted SMILES · `[*]CCO[*].[OH].O=O`

Mapped structures in the initial material pool

`*[CH2:1][CH2:2][O:3]*`

`[O:4][H:7]`

`[O:5]=[O:6]` · X3Sigma_g-

### Modelling assumptions

One linear PEO repeat unit is represented as [*]CCO[*], repeated through C–O junctions; chain length and chain ends are unspecified and irrelevant to the local mechanism.

Air supplies triplet dioxygen, written as O=O; no photon dose, solvent, or thermochemical condition was specified.

Hydroxyl radicals are represented as neutral [OH] and are treated as an unlimited supply, as stated.

The required hydroperoxide is on the polymer; the specific backbone carbon, stereochemistry, and whether other incidental oxidation products form are not specified and are left open.

## Retained pathway

![Retained steps](path.svg)

Each row shows the participating species. The engine checked these edits against the material pool. It did not establish kinetics, chemical preference or agreement with the original question.

1. **Radical 3-centre relay** · Form O4–H8 · C2 implicit H 2→1 · C2 unpaired e⁻ 0→1 · O4 unpaired e⁻ 1→0

2. **Homolysis ↔ recombination** · Form C2–O5 · O5–O6 2→1 · C2 unpaired e⁻ 1→0 · O6 unpaired e⁻ 0→1 · O5–O6 triplet→∅

3. **Radical 3-centre relay** · Form O6–H12 · O6 unpaired e⁻ 1→0 · C10 implicit H 2→1 · C10 unpaired e⁻ 0→1

### Declared endpoint

- chain · `[C&H1](-[O&H0])-[O&H0]-[O&H1]`

## Computation

no new calculation

## First answer

A verified three-step radical pathway accounts for formation of a polymer-bound backbone α-ether hydroperoxide.

### Mechanistic pathway

1. **Initiation by HO• — α-ether H abstraction**
   A hydroxyl radical O4 abstracts the hydrogen H8 from C2, the backbone carbon adjacent to ether oxygen O3.\
   - C2–H8 bond order: 1 → 0\
   - O4–H8 bond order: 0 → 1\
   - Unpaired electron moves from O4 to C2\
   This gives water and a polymer-bound α-ether carbon radical at C2.

2. **O₂ capture — peroxyl radical formation**
   The C2 radical adds triplet dioxygen across O5=O6.\
   - Forms C2–O5\
   - Reduces O5–O6 bond order from 2 to 1\
   - Leaves the terminal O6 as the radical\
   This gives a polymer-bound α-ether peroxyl radical, –C(H)(OO•)–O–.

3. **H-atom transfer — hydroperoxide formation**
   The terminal O6• abstracts H12 from an α-ether C–H on a second PEO chain, added as a donor chain.\
   - C10–H12: 1 → 0\
   - O6–H12: 0 → 1\
   - Radical moves from O6 to C10\
   The first chain now contains –C2(H)(O5–O6–H12)–O3–. The hydroperoxide remains covalently attached to the polymer backbone; the second chain is left as a carbon radical and may continue radical propagation.

### Verification

The endpoint chain requirement `[C&H1](-[O&H0])-[O&H0]-[O&H1]` was matched at atoms **2, 3, 5, and 6**, confirming a backbone α-ether hydroperoxide. The path was confirmed with:

- **3 accepted elementary steps**
- **1 supplementary chain addition**
- **0 chain expansions** — no inter-unit bond was changed
- **0 withdrawals** and **0 rejected step checks**

### Remaining uncertainties

This is a structurally and electron-bookkeeping-verified elementary pathway, not a kinetic calculation. No DFT barriers or transition-state energies were calculated, so relative rates and competing pathways were not ranked. The chain length, stereochemistry, and fate of the radical on the second chain were not specified; termination or further oxidative propagation remains unresolved.
