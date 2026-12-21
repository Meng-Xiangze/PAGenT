# Case 62

[All questions](../README.md) · [Operation record](record.json)

**reported** · declared target matched · 10 requests

## Original question

Poly(vinyl chloride) (PVC), repeating unit –CH2–CHCl–, is irradiated with UV light under nitrogen, with no O2. Propose a plausible elementary pathway that releases hydrogen chloride (HCl) and leaves a C=C bond on the PVC backbone.

## Starting pool

Submitted SMILES · `[*:1]CC(Cl)[*:2]`

Mapped structures in the initial material pool

`*[CH2:1][CH:2](*)[Cl:3]`

### Modelling assumptions

The polymer is treated as an ideal regular linear chain of -CH2-CHCl- units with unspecified chain ends.

UV irradiation is illumination without a stated photon dose.

Nitrogen is inert and no O2 is present; oxygenated pathways are excluded.

HCl release and C=C formation are assumed to occur at an unspecified backbone site through radical intermediates.

## Retained pathway

![Retained steps](path.svg)

Each row shows the participating species. The engine checked these edits against the material pool. It did not establish kinetics, chemical preference or agreement with the original question.

1. **Homolysis ↔ recombination** · Break C2–Cl3 · C2 unpaired e⁻ 0→1 · Cl3 unpaired e⁻ 0→1

2. **Radical 3-centre relay** · Form Cl3–H7 · Cl3 unpaired e⁻ 1→0 · C6 implicit H 2→1 · C6 unpaired e⁻ 0→1

3. **Homolysis ↔ recombination** · C2–C6 1→2 · C2 unpaired e⁻ 1→0 · C6 unpaired e⁻ 1→0

### Declared endpoint

- free · `[H]Cl`
- cleaved · `[C&H1:1]-[Cl:2]`
- chain · `[C&H1]=[C&H1]`

## Computation

no new calculation

## First answer

A plausible three-step radical pathway, verified in the model pool, is:

1. **UV-induced C–Cl homolysis**\
   The C–Cl bond at the chlorinated backbone carbon (C2–Cl3) breaks homolytically:
   \[
   \ce{-CH2-CHCl- -> -CH2-CH^. - + Cl^.}
   \]
   Engine record: C2–Cl3 bond order 1→0; C2 and Cl3 each gain one unpaired electron.

2. **β-H abstraction by the chlorine radical**\
   Cl3• abstracts a hydrogen from the adjacent CH₂ carbon, C6. The newly formed H atom is numbered 7:
   \[
   \ce{Cl^. + -CH2- -> HCl + -CH^. -}
   \]
   Engine record: Cl3–H7 bond forms; the C6–H7 bond is lost; Cl3 loses its radical, and C6 gains one. This is a radical three-centre relay, giving HCl and a second backbone radical adjacent to C2•.

3. **Radical recombination to form the backbone C=C bond**\
   The adjacent backbone radicals at C2 and C6 recombine:
   \[
   \ce{-CH^. -CH^. - -> -CH=CH-}
   \]
   Engine record: C2–C6 bond order 1→2; one unpaired electron disappears on each carbon. The result is a –CH=CH– segment in the PVC backbone while the chain connectivity is retained.

**Net outcome:** one HCl molecule is released and one backbone C=C bond is formed, with no O₂ involved.

**Verification and qualifications:** The path was confirmed with three accepted steps, one chain expansion, no added supplies, no withdrawals and no rejected step checks. The endpoint cleavage at C2–Cl3, formation of HCl from Cl3 and the transferred H, and the backbone C=C bond were all traced through shared product-forming steps. The engine verified connectivity, bond changes and electron bookkeeping; it did not verify UV absorption/electronic excitation, detailed barriers or radical-pair spin dynamics. The recombination step therefore assumes singlet spin coupling of the adjacent radical pair, as expected for a geminate radical pair, but this is not established by the check. Other possible PVC photolysis routes were not tested or excluded.
