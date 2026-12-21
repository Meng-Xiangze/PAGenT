# Case 07

[All questions](../README.md) · [Operation record](record.json)

**reported** · declared target matched · 9 requests

## Original question

Polystyrene is heated in the dark without oxygen. Propose a plausible reaction pathway that releases styrene.

## Starting pool

Submitted SMILES · `[*:1]CC(c1ccccc1)[*:2]`

Mapped structures in the initial material pool

`*[CH2:1][CH:2](*)[c:3]1[cH:4][cH:5][cH:6][cH:7][cH:8]1`

### Modelling assumptions

A single repeat period represents the bulk linear polystyrene chain.

No oxygen, oxidant or additive is supplied; the system is oxygen-free.

The heating temperature is unspecified; the proposal is qualitative thermal depolymerization.

Styrene release is taken to require scission of a backbone C-C bond adjacent to a benzylic repeat carbon.

## Retained pathway

![Retained steps](path.svg)

Each row shows the participating species. The engine checked these edits against the material pool. It did not establish kinetics, chemical preference or agreement with the original question.

1. **Homolysis ↔ recombination** · Break C1–C13 · C1 unpaired e⁻ 0→1 · C13 unpaired e⁻ 0→1

2. **Radical 3-centre relay** · C1–C2 1→2 · Break C2–C22 · C1 unpaired e⁻ 1→0 · C22 unpaired e⁻ 0→1

### Declared endpoint

- free · `C=Cc1ccccc1`
- cleaved · `[CH:1](c1ccccc1)[CH2:2]`

## Computation

no new calculation

## First answer

A plausible dark, oxygen-free thermal route is **radical depolymerization (“unzipping”) of polystyrene**:

1. **Backbone homolysis.** A mid-chain benzylic–methylene bond is broken homolytically: C1–C13 (order 1 → 0). This produces two carbon radicals, one on C13 (benzylic) and one on C1 (methylene).\
2. **β-Scission releasing styrene.** The radical at C1 drives a three-centre β-scission: C1–C2 becomes a double bond (1 → 2) and the adjacent backbone bond C2–C22 breaks (1 → 0). The unpaired electron moves to C22. Atoms C1, C2 and their phenyl ring (atoms 3–8) become free styrene, CH₂=CH–C₆H₅.

The remaining fragments retain their polymer chains as radical-bearing ends. A radical at such an end can repeat the β-scission sequence, so the reaction is a plausible chain unzipping rather than a single concerted loss of styrene.

The verified path used two accepted elementary steps and two chain expansions, with no added supplies or withdrawn steps. `confirm_path` matched both required features: cleavage of the C1–C13 bond and net formation of one free styrene molecule. This establishes structural and electron-bookkeeping consistency only; no barrier was calculated, and radical termination, transfer reactions and the temperature-dependent rate are not resolved here.
