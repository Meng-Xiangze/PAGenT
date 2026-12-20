# Case 17

[All questions](../README.md) · [Operation record](record.json)

**not_achievable** · unconfirmed · 26 requests

## Original question

An aliphatic polydisulfide with the backbone repeat –CH2CH2–S–S– is heated in the dark without oxygen. Propose a plausible elementary pathway in which a backbone S–S bond is cleaved to give sulfur-centered radicals.

## Starting pool

Submitted SMILES · `[*:1]CCSS[*:2]`

Mapped structures in the initial material pool

`*[CH2:1][CH2:2][S:3][S:4]*`

### Modelling assumptions

The material is a regular linear homopolymer, so one full repeat is sufficient and the written segment is representative.

No oxygen, radical initiator, or other reagent is present; the only stated condition is heating in the dark.

The requested elementary event is homolytic cleavage of a backbone disulfide bond, producing two polymer-bound sulfur-centered radicals.

## Retained pathway

![Retained steps](path.svg)

Each row shows the participating species. The engine checked these edits against the material pool. It did not establish kinetics, chemical preference or agreement with the original question.

1. **Homolysis ↔ recombination** · Break S3–S4 · S3 unpaired e⁻ 0→1 · S4 unpaired e⁻ 0→1

### Declared endpoint

- cleaved · `[S:1][S:2]`
- chain · `[#16]`

## Computation

no new calculation

## First answer

The plausible elementary step itself was accepted: thermal homolysis of the backbone disulfide bond S3–S4 removes that bond and produces two neutral sulfur-centered radicals, one on S3 in the –CH2CH2S• fragment and one on S4. The engine's cleavage check matches the required S–S cleavage. Confirmation is blocked only by the separately locked endpoint requirement chain "[#16]": it remains unmatched even though the final pool contains two sulfur atoms carrying one unpaired electron each. Refining the same pattern with H0 or charge 0 did not help, and the permitted quoted_chain refinement cannot apply because the stored quote contains no dashed neutral chain fragment. Tests that made one sulfur closed-shell, joined/open-ended the chains, or revealed neighboring repeat units also left chain [#16] unmatched, while the cleavage check continued to pass. I therefore cannot confirm this path through the endpoint checker without changing the locked endpoint, which the tool refuses. The chemical pathway is a two-center S–S homolysis; its barrier was not computed, and the engine leaves the relative spin coupling unassigned.
