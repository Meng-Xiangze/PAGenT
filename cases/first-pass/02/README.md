# Case 02

[All questions](../README.md) · [Operation record](record.json)

**reported** · declared target matched · 8 requests

## Original question

Consider polypropylene (PP) undergoing thermal degradation in the dark without oxygen. Propose a plausible sequence of elementary reactions that forms a carbon–carbon double bond on the polymer backbone.

## Starting pool

Submitted SMILES · `[*:1]CC(C)[*:2]`

Mapped structures in the initial material pool

`*[CH2:1][CH:2](*)[CH3:3]`

### Modelling assumptions

Polypropylene is represented by one regular linear repeat unit with unspecified chain ends and tacticity.

No oxygen or water is included because the user specified thermal degradation in the dark without oxygen.

The initial radical is taken to be a backbone tertiary macroradical formed by C-H homolysis, since the user asks for a plausible sequence rather than naming initiation.

## Retained pathway

![Retained steps](path.svg)

Each row shows the participating species. The engine checked these edits against the material pool. It did not establish kinetics, chemical preference or agreement with the original question.

1. **Homolysis ↔ recombination** · C2 implicit H 1→0 · C2 unpaired e⁻ 0→1 · H7 unpaired e⁻ 0→1

2. **Radical 3-centre relay** · C1–C2 1→2 · Break C1–C5 · C2 unpaired e⁻ 1→0 · C5 unpaired e⁻ 0→1

### Declared endpoint

- chain · `[#6]=[#6]`

## Computation

no new calculation

## First answer

A plausible dark, oxygen-free thermal sequence for polypropylene is:

1. **Initiation by backbone C–H homolysis**\
   A tertiary backbone C–H bond is cleaved homolytically. In the numbered pool, C2–H7 breaks, giving a tertiary macroradical at C2 and a hydrogen radical H7.\
   - Bond change: C2–H7 \(1 \to 0\)
   - Unpaired electrons: C2 \(0 \to 1\), H7 \(0 \to 1\)

2. **β-Scission of the tertiary macroradical**\
   The radical at C2 undergoes β-scission through a three-centre radical relay involving C2, C1, and C5:\
   - C1–C2 single bond becomes a C=C double bond.
   - C1–C5 bond breaks.
   - The radical moves from C2 to C5.

   This produces an unsaturated chain end with the backbone double bond C1=C2, a new radical-bearing fragment at C5, and preserves the pendant methyl groups. The product containing atoms 1–3 is the vinylidene-type unsaturated fragment \(\mathrm{CH_2=C(CH_3)-}\) with its chain continuation at C2.

**Verification:**\
The path was confirmed: the chain requirement `[#6]=[#6]` matched atoms 1 and 2, i.e. the carbon–carbon double bond on the polypropylene backbone. The recorded operations were 2 accepted elementary steps, 1 chain expansion, 0 supply additions, 0 withdrawals, and 0 rejected step checks. No photons or oxygen were used, consistent with dark, oxygen-free thermal conditions.

The engine checked connectivity, bond changes, charge, and unpaired-electron bookkeeping; it did not establish a barrier. Thermal C–H homolysis is a high-energy initiation step, and other initiation routes such as C–C scission at weak links are possible in real PP pyrolysis. The radicals formed here could subsequently terminate by hydrogen transfer or disproportionation, but the verified backbone double bond is already formed in the β-scission step.
