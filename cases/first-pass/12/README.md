# Case 12

[All questions](../README.md) · [Operation record](record.json)

**reported** · declared target matched · 5 requests

## Original question

A linear polyurethane made from hexamethylene diisocyanate and 1,4-butanediol is heated in the dark without oxygen. Propose a plausible elementary pathway by which a urethane linkage dissociates into an isocyanate chain end (–N=C=O) and a hydroxyl chain end.

## Starting pool

Submitted SMILES · `*[C:1](=[O:2])[NH:3][CH2:4][CH2:5][CH2:6][CH2:7][CH2:8][CH2:9][NH:10][C:11](=[O:12])[O:13][CH2:14][CH2:15][CH2:16][CH2:17][O:18]*`

Mapped structures in the initial material pool

`*[C:1](=[O:2])[N:3]([CH2:4][CH2:5][CH2:6][CH2:7][CH2:8][CH2:9][N:10]([C:11](=[O:12])[O:13][CH2:14][CH2:15][CH2:16][CH2:17][O:18]*)[H:20])[H:19]`

### Modelling assumptions

The polyurethane is the regular alternating linear adduct of hexamethylene diisocyanate and 1,4-butanediol.

The stated dark and oxygen-free conditions exclude photochemical initiation and aerobic oxidation.

The question asks only for a plausible elementary thermal pathway, not for a specified net yield or named small-molecule product.

## Retained pathway

![Retained steps](path.svg)

Each row shows the participating species. The engine checked these edits against the material pool. It did not establish kinetics, chemical preference or agreement with the original question.

1. **4-centre cyclic concerted** · N10–C11 1→2 · Break N10–H20 · Break C11–O13 · Form O13–H20

### Declared endpoint

- cleaved · `[NH:1][C:2](=[O])[O:4]`
- chain · `[C&X4]-[N&X2]=[C&X2]=[O&X1]`
- chain · `[O&X2&H1]-[C&X4]`

## Computation

no new calculation

## First answer

A plausible one-step thermal route is the microscopic reverse of alcohol–isocyanate addition: a concerted four-center retro-addition.

**Verified atom changes**

For the urethane linkage\
\[
\mathrm{R{-}N10(H20){-}C11(=O12){-}O13{-}R'}
\]
the accepted elementary step was:

- break \( \mathrm{N10{-}H20} \)
- break \( \mathrm{C11{-}O13} \)
- change \( \mathrm{N10{-}C11} \) from single to double
- form \( \mathrm{O13{-}H20} \)

Thus the products are:

- an isocyanate-terminated chain containing \( \mathrm{R{-}N10{=}C11{=}O12} \) and
- a hydroxyl-terminated chain containing \( \mathrm{H20{-}O13{-}R'} \).

The engine treated this as one monocyclic four-center transition state, \([\mathrm{N10{-}H20{-}O13{-}C11}]\), with no ring formation or opening, no radicals, and no formal charges. The sampled \( \mathrm{N10\cdots O13} \) separation was 2.21 Å. Only the single cleavage \( \mathrm{C11{-}O13} \) was required, and the isocyanate and hydroxyl chain-end motifs were both matched and traced to step 1.

This is chemically plausible because urethane formation from an alcohol and an isocyanate is reversible; heating in the dark and absence of oxygen avoid photochemical and oxidative alternatives. The calculation count was one accepted step, with no chain expansions, extra supplies, withdrawals, or rejected checks.

What remains unverified is the actual free-energy barrier: the engine checks bonding and bookkeeping, not a computed barrier or kinetics. In a bulk polymer, cage recombination, catalyst residues, or a higher-barrier stepwise route could affect the observed extent of dissociation.
