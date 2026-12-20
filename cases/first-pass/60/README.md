# Case 60

[All questions](../README.md) · [Operation record](record.json)

**reported** · declared target matched · 6 requests

## Original question

Consider a polyethylene chain containing one ketone group, –CH2–C(=O)–CH2–, in its backbone, exposed to sunlight. Propose a plausible elementary pathway that cleaves the chain at that ketone, leaving a chain-end acyl radical on one fragment and an alkyl radical end on the other.

## Starting pool

Submitted SMILES · `[*:1]CC(=O)C[*:2]`

Mapped structures in the initial material pool

`*[CH2:1][C:2](=[O:3])[CH2:4]*`

### Modelling assumptions

The polyethylene chain is represented by the smallest local window containing the backbone motif –CH2–C(=O)–CH2–, with open continuation sites at both ends.

Either of the two equivalent alpha C–C bonds of the backbone ketone may be chosen for photochemical cleavage.

Sunlight is treated as generic photochemical excitation without a specified photon dose.

No oxygen, solvent, or other medium is included because the question states none.

## Retained pathway

![Retained steps](path.svg)

Each row shows the participating species. The engine checked these edits against the material pool. It did not establish kinetics, chemical preference or agreement with the original question.

1. **Homolysis ↔ recombination** · Break C2–C4 · C2 unpaired e⁻ 0→1 · C4 unpaired e⁻ 0→1

### Declared endpoint

- cleaved · `[C:1](=[O])-[CH2:3]`
- chain · `[C&H0&D2](=[O&H0])-[C&H2]`
- chain · `[C&H2&D1]-C`

## Computation

no new calculation

## First answer

A plausible elementary route is photochemical Norrish type I α-cleavage at the backbone ketone.

**Verified pool change**

The local ketone window was written as\
`[*:1]–CH2(1)–C(2)(=O3)–CH2(4)–[*:2]`.

One photoinitiated elementary step was executed:

- `C2–C4` bond order: **1 → 0**
- `C2` unpaired electrons: **0 → 1**
- `C4` unpaired electrons: **0 → 1**
- Formal charges remain 0; atom and hydrogen counts are unchanged.
- One chain molecule becomes two fragments.

This gives:

1. **Acyl-radical chain end:** `–CH2(1)–C(2)(=O3)•`\
   The carbonyl carbon C2 is the radical centre, so the radical is on an acyl carbon of one chain fragment.
2. **Alkyl-radical chain end:** `•C(4)H2–C(5)H2–…`\
   C4 is a carbon-centred alkyl radical at the end of the other fragment.

`confirm_path` matched the required cleavage of the ketone-adjacent C(=O)–CH2 bond and both resulting chain-end motifs. The recorded operation count is one committed elementary step, one chain expansion, no supplies and no withdrawals.

**Mechanistic interpretation**

Sunlight can excite the ketone to a state with weakened adjacent C–C bonding (often described as an n→π* state). Homolytic α-C–C cleavage then produces the acyl/alkyl radical pair. Which of the two equivalent α-bonds of a symmetric local motif cleaves is not distinguished by the question; here C2–C4 was chosen.

The engine recorded one photon for the step, but explicitly reports that absorption and excited-state evolution were **not independently verified**. Radical-pair spin/cage recombination and the actual barrier or quantum yield in solid polyethylene also remain unresolved; this is a structurally verified, plausible elementary mechanism, not kinetic proof.
