# Case 01

[All questions](../README.md) · [Operation record](record.json)

**reported** · declared target matched · 14 requests

## Original question

Consider polyethylene (PE) undergoing thermal degradation in the dark without oxygen. Propose a plausible sequence of elementary reactions that forms a carbon–carbon double bond on the polymer backbone.

## Starting pool

Submitted SMILES · `[*:1]CC[*:2]`

Mapped structures in the initial material pool

`*[CH2:1][CH2:2]*`

### Modelling assumptions

The polymer is represented as a regular linear polyethylene chain with one -CH2-CH2- repeat and open continuations.

No oxygen is present; the stated dark, thermal, oxygen-free conditions are used.

## Retained pathway

![Retained steps](path.svg)

Each row shows the participating species. The engine checked these edits against the material pool. It did not establish kinetics, chemical preference or agreement with the original question.

1. **Homolysis ↔ recombination** · Break C1–C2 · C1 unpaired e⁻ 0→1 · C2 unpaired e⁻ 0→1

2. **Radical 3-centre relay** · Form C2–H11 · C2 unpaired e⁻ 1→0 · C8 implicit H 2→1 · C8 unpaired e⁻ 0→1

3. **Radical 3-centre relay** · C8–C9 1→2 · Break C9–C10 · C8 unpaired e⁻ 1→0 · C10 unpaired e⁻ 0→1

### Declared endpoint

- chain · `C=C`

## Computation

no new calculation

## First answer

A verified oxygen-free, dark thermal PE degradation sequence is:

1. **Initiation — backbone C–C homolysis**\
   A PE backbone bond C1–C2 breaks homolytically, giving two chain-end macroradicals:
   \[
   \ce{PE-C1-C2-PE -> PE-C1^. + ^.C2-PE}
   \]
   Verified change: C1–C2 order \(1\to0\); C1 and C2 each gain one unpaired electron.

2. **Propagation — intermolecular H abstraction**\
   The C2 chain-end radical abstracts a hydrogen (H11) from a neighbouring PE chain at carbon C8:
   \[
   \ce{PE-C2^. + PE-CH2(C8)-PE -> PE-C2-H + PE-CH^.(C8)-PE}
   \]
   Verified changes: C2–H11 forms, C8–H11 breaks; the radical moves from C2 to the secondary backbone carbon C8.

3. **Propagation — β-scission**\
   The secondary macroradical at C8 undergoes β-scission toward C9–C10:
   \[
   \ce{PE-C7-C8^.-C9-C10-PE -> PE-C7-C8=C9 + ^.C10-PE}
   \]
   Verified changes: C8–C9 order \(1\to2\), C9–C10 order \(1\to0\); C8 is paired and C10 becomes the new radical. This gives a vinyl-terminated PE backbone fragment, with the double bond retained on the chain at C7–C8=C9.

The path was confirmed against the requested **C=C on the polymer backbone** motif, matched at atoms **C8=C9**. It used **3 accepted elementary steps, 3 chain expansions, 1 supplementary PE chain, 0 withdrawals, and 0 rejected step checks**, with no photons or oxygen involved.

This is a connectivity and electron-bookkeeping verification, not a kinetic proof: no activation barriers were calculated, and radical-pair spin coupling, cage effects, and competition with recombination or other H-transfer/β-scission pathways remain unchecked. The sequence stops at alkene formation; further radical termination or degradation is not part of the confirmed path.
