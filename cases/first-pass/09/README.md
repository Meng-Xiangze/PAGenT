# Case 09

[All questions](../README.md) · [Operation record](record.json)

**reported** · declared target matched · 10 requests

## Original question

Consider poly(tetrafluoroethylene) (PTFE) heated in the dark without oxygen. Propose a plausible sequence of elementary reactions that releases a free tetrafluoroethylene (CF₂=CF₂) molecule.

## Starting pool

Submitted SMILES · `[*:1]C(F)(F)C(F)(F)[*:2]`

Mapped structures in the initial material pool

`*[C:1]([F:2])([F:3])[C:4](*)([F:5])[F:6]`

### Modelling assumptions

PTFE is represented as a regular linear chain of -CF2-CF2- repeat units; unspecified real end groups are not modeled.

The request asks for a plausible elementary sequence, not a unique or kinetically proven pathway.

Heating temperature, time, pressure, and reactor phase are unspecified; only dark and oxygen-free conditions are taken from the question.

## Retained pathway

![Retained steps](path.svg)

Each row shows the participating species. The engine checked these edits against the material pool. It did not establish kinetics, chemical preference or agreement with the original question.

1. **Homolysis ↔ recombination** · Break C8–C10 · C8 unpaired e⁻ 0→1 · C10 unpaired e⁻ 0→1

2. **Radical 3-centre relay** · Break C1–C4 · C1–C8 1→2 · C4 unpaired e⁻ 0→1 · C8 unpaired e⁻ 1→0

### Declared endpoint

- free · `FC(F)=C(F)F`
- cleaved · `[C:1](F)(F)-[C:2](F)(F)`

## Computation

no new calculation

## First answer

A plausible oxygen-free, dark thermal route is radical chain scission followed by β-scission (unzipping), giving 2 elementary steps.

**Verified sequence**

1. **C–C homolysis.**\
   The bond between chain carbons **C10–C8** breaks, leaving one unpaired electron on each carbon. This produces two carbon-centred chain radicals. Element counts are unchanged; no photons are used.

2. **Radical β-scission / unzipping.**\
   The radical at **C8** drives a 3-centre rearrangement: **C8–C1** rises from single to double, while **C1–C4** breaks. The radical moves to **C4**. The fragment containing atoms **1, 2, 3, 7, 8, 9** is expelled as neutral **FC(F)=C(F)F**, i.e. free **CF₂=CF₂**.

The released TFE consists of two former chain carbons, each retaining its two fluorines and becoming mutually double-bonded. The remaining material is two radical-bearing chain fragments, one with the radical at C10 and one at C4; the original polymer backbone is therefore cleaved, not retained intact.

**Checks reported by the tool**

- Confirmed path: **3a7a69e6b07e**, endpoint verified.
- Matched requirements: the break of **C1–C4** and net production of one **FC(F)=C(F)F** molecule.
- Operations: **2 accepted elementary steps**, **3 chain expansions**, **0 supplements**, **0 withdrawals**, **0 rejected step checks**.
- Chain expansions only supplied neighbouring repeat units; they were not chemical steps.
- The engine verified bond/electron bookkeeping and the declared structural endpoint. It did **not** establish activation barriers, kinetics, radical-pair spin/cage effects, or rule out alternative initiation or decomposition routes. The exact scission site is illustrative rather than unique, and temperature/pressure are unspecified.
