# Case 59

[All questions](../README.md) · [Operation record](record.json)

**reported** · declared target matched · 11 requests

## Original question

A polyethylene chain containing one ketone group, –CH2–C(=O)–CH2–, in its backbone is left in sunlight. Propose a plausible elementary pathway by which the chain breaks at that ketone, giving a methyl-ketone chain end on one fragment and a vinyl chain end on the other.

## Starting pool

Submitted SMILES · `[*:1][CH2:2][CH2:3][CH2:4][C:5](=[O:6])[CH2:7][CH2:8][CH2:9][CH2:10][*:11]`

Mapped structures in the initial material pool

`*[CH2:2][CH2:3][CH2:4][C:5](=[O:6])[CH2:7][CH2:8][CH2:9][CH2:10]*`

### Modelling assumptions

The drawn segment is a representative local window; the two * sites stand for continuations of the polyethylene backbone.

Sunlight excites the ketone and drives a Norrish type II pathway; no reaction with atmospheric oxygen is assumed.

## Retained pathway

![Retained steps](path.svg)

Each row shows the participating species. The engine checked these edits against the material pool. It did not establish kinetics, chemical preference or agreement with the original question.

1. **Homolysis ↔ recombination** · C5–O6 2→1 · C5 unpaired e⁻ 0→1 · O6 unpaired e⁻ 0→1

2. **Radical 3-centre relay** · Form O6–H11 · O6 unpaired e⁻ 1→0 · C9 implicit H 2→1 · C9 unpaired e⁻ 0→1

3. **Homolysis ↔ recombination** · C5–C7 1→2 · Break C7–C8 · C8–C9 1→2 · C5 unpaired e⁻ 1→0 · C9 unpaired e⁻ 1→0

4. **4-centre cyclic concerted** · C5–O6 1→2 · C5–C7 2→1 · Break O6–H11 · Form C7–H11

### Declared endpoint

- cleaved · `[CH2:4][C:5](=[O:6])[CH2:7]-[CH2:8]`
- chain · `[CH3][CX3](=[OX1])[CH2]`
- chain · `[CH2]=[CH][CH2]`

## Computation

no new calculation

## First answer

The accepted pathway is a Norrish type II cleavage of the backbone ketone. All four elementary steps were checked and committed, no steps were withdrawn, and no step checks were rejected.

**Verified atom-level sequence**

- **Step 1 — ketone excitation (hypothesized absorption of 1 photon):** the C5=O6 π bond becomes a diradical, C5•–O6•. The engine records the absorption hypothesis, but it does not verify that this wavelength is absorbed or that the electronic evolution actually occurs.
- **Step 2 — intramolecular γ-H abstraction:** the O6 radical abstracts a hydrogen from C9, which is γ to the carbonyl in the drawn segment; the hydrogen is transferred to O6 and the unpaired electron moves to C9. This gives the 1,4-diradical with radicals on C5 and C9.
- **Step 3 — β-scission and radical pairing:** the C7–C8 bond breaks; the C5 and C7 radicals pair into C5=C7, and the C8 and C9 radicals pair into C8=C9. This produces an enol-terminated fragment and the vinyl-terminated fragment C8=C9–C10.
- **Step 4 — enol-to-keto tautomerization:** the O6–H hydrogen moves to C7 while C5–O6 becomes double and C5=C7 becomes single. This converts the enol into the methyl ketone C4–C5(=O6)–C7H3.

**Endpoint matches reported by the engine**

- The required backbone cleavage is the broken C7–C8 bond.
- The methyl-ketone end is matched by atoms C4–C5(=O6)–C7.
- The vinyl end is matched by atoms C8=C9–C10.

The accepted operations were 4 steps, 0 expansions, 0 supplies, 0 withdrawals. The engine verified the declared connectivity and bond changes; it did not establish the triplet spin history, surface-crossing probability, quantum yield, or whether an alternative route contributes.
