# Case 07

[All questions](../README.md) · [Operation record](record.json)

**reported** · declared target matched · 10 requests

## Original question

Polystyrene is heated in the dark without oxygen. Propose a plausible reaction pathway that releases styrene.

## Starting pool

Submitted SMILES · `[*:1]CC(c1ccccc1)[*:2]`

Mapped structures in the initial material pool

`*[CH2:1][CH:2](*)[c:3]1[cH:4][cH:5][cH:6][cH:7][cH:8]1`

### Modelling assumptions

The polymer is represented by its regular linear -CH2-CH(Ph)- repeat; end groups and stereochemistry are unspecified.

Heating is thermal and the system is dark and oxygen-free; no solvent or added radical initiator is stated.

The requested net monomer release is styrene from the polystyrene backbone.

## Retained pathway

![Retained steps](path.svg)

Each row shows the participating species. The engine checked these edits against the material pool. It did not establish kinetics, chemical preference or agreement with the original question.

1. **Homolysis ↔ recombination** · Break C13–C22 · C13 unpaired e⁻ 0→1 · C22 unpaired e⁻ 0→1

2. **Radical 3-centre relay** · Break C2–C14 · C13–C14 1→2 · C2 unpaired e⁻ 0→1 · C13 unpaired e⁻ 1→0

### Declared endpoint

- free · `C=Cc1ccccc1`
- cleaved · `[CH:1](c1ccccc1)-[CH2:2]`

## Computation

no new calculation

## First answer

A plausible dark, oxygen-free thermal depolymerization route is radical unzipping, and the engine has confirmed the following two elementary steps for the declared polystyrene model.

1. **Backbone homolysis.**\
   The inter-unit backbone bond **C13–C22** breaks homolytically, giving one unpaired electron on each carbon: a benzylic radical at **C13** and a carbon radical at **C22** on the other chain fragment. This is the initiation/chain-scission event; no photon or O₂ is involved.

2. **β-Scission releasing styrene.**\
   The benzylic radical at **C13** undergoes a three-centre radical β-scission:
   - **C13–C14** changes from a single bond to a double bond;
   - **C14–C2** is broken;
   - the unpaired electron moves from **C13** to **C2**.\
   This detaches the monomer unit containing C13 and C14 as free **styrene**, C₆H₅–CH=CH₂. The newly formed radical at the benzylic carbon **C2** remains on the polymer fragment and can repeat the same β-scission/unzipping sequence with the next unit, releasing further styrene. Radical recombination or disproportionation would terminate the chains.

The confirmed endpoint shows the bond **C2–C14** as cleaved and exactly one free styrene molecule present. The path used two committed elementary steps and two chain expansions, with no added supplies, no withdrawals and no rejected step checks; the endpoint and product linkage were confirmed. The engine verifies connectivity, bond changes, charge and electron bookkeeping, but it does not establish a barrier or kinetics, and it does not assign spin coupling for the radical pair. No DFT calculation was run, so the proposal is a mechanistically checked pathway rather than a quantitative kinetic prediction.
