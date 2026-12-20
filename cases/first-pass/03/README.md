# Case 03

[All questions](../README.md) · [Operation record](record.json)

**reported** · declared target matched · 5 requests

## Original question

Consider poly(vinyl chloride) (PVC) heated in the dark without oxygen. Propose a plausible elementary pathway that releases hydrogen chloride (HCl) and leaves a C=C bond on the polymer backbone.

## Starting pool

Submitted SMILES · `[*:1]CC(Cl)[*:2]`

Mapped structures in the initial material pool

`*[CH2:1][CH:2](*)[Cl:3]`

### Modelling assumptions

The PVC chain is represented by one regular repeat unit, -CH2-CH(Cl)-, with open continuation sites at both chain ends.

The reaction is thermally driven in the dark and in the absence of oxygen or other additives; no temperature or catalyst is specified.

The elimination is assumed to occur within one repeat unit, between its CH2 and CHCl backbone carbons.

## Retained pathway

![Retained steps](path.svg)

Each row shows the participating species. The engine checked these edits against the material pool. It did not establish kinetics, chemical preference or agreement with the original question.

1. **4-centre cyclic concerted** · C1–C2 1→2 · Break C2–Cl3 · Form Cl3–H4 · C1 implicit H 2→1

### Declared endpoint

- cleaved · `[Cl:1]-[C:2]-[C:3]-[#1:4]`
- chain · `C=C`
- free · `[H]Cl`

## Computation

no new calculation

## First answer

The proposed elementary pathway is a concerted four-centre (six-electron) 1,2-elimination of HCl within one PVC repeat unit.

**Verified atom changes**
- The starting repeat unit is –CH₂–CH(Cl)–: atoms C1 (CH₂), C2 (CHCl), Cl3, and a hydrogen H4 on C1.
- In one elementary step:
  - C1–C2 single bond becomes a double bond (1 → 2).
  - C2–Cl3 bond is broken.
  - C1–H4 bond is broken.
  - Cl3–H4 bond is formed.
- The result is a backbone C=C unit, –CH=CH–, plus a separate neutral HCl molecule.

**Bookkeeping checked by the engine**
- Atom counts before and after: C₂ClH₃ → C₂H₂ alkene unit + HCl.
- No radicals are generated or consumed; all species remain neutral closed-shell.
- The cleavage target and final C=C and free HCl requirements were confirmed through the same step.
- Operations: one accepted elementary step, no withdrawals, no rejected checks, no added supplies or chain expansions.

**Interpretation and scope**
This is a plausible molecular elimination topology for thermal dehydrochlorination of PVC in the dark: a six-membered-electron cyclic transition state transfers the β-hydrogen to the α-chlorine while forming the alkene. The engine verified connectivity, atom balance, charge, radicals, and the declared endpoint, but it did not calculate a barrier. It therefore does not establish whether this concerted route is kinetically preferred over defect-initiated radical or ionic pathways under any particular heating condition. No temperature or catalyst was specified, so no rate claim is made.
