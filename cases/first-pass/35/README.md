# Case 35

[All questions](../README.md) · [Operation record](record.json)

**reported** · declared target matched · 8 requests

## Original question

Consider poly(vinyl chloride) (PVC) in contact with moist, alkaline water in the dark, without added oxidants or light. Water and hydroxide are in unlimited supply. Propose a plausible elementary pathway that leaves a C=C bond on the polymer backbone.

## Starting pool

Submitted SMILES · `[*:1][CH2:1][CH:2]([Cl:3])[*:2].O.[OH-]`

Mapped structures in the initial material pool

`*[CH2:1][CH:2](*)[Cl:3]`

`[O:4]([H:6])[H:7]`

`[O-:5][H:8]`

### Modelling assumptions

The PVC segment is an intact, regularly repeating -CH2-CH(Cl)- chain; one period is written with continuation sites at both ends.

Water and hydroxide are present in unlimited supply; no oxygen or other oxidant is present.

Dark and alkaline conditions mean no photochemical excitation and no added light; the reaction is purely thermal in aqueous medium.

The requested C=C bond is assumed to arise by dehydrochlorination of adjacent PVC repeat units, with Cl- and water-derived proton transfer, without requiring a named product.

## Retained pathway

![Retained steps](path.svg)

Each row shows the participating species. The engine checked these edits against the material pool. It did not establish kinetics, chemical preference or agreement with the original question.

1. **Closed-shell 3-centre relay** · Form O5–H12 · O5 charge -1→0 · C11 implicit H 2→1 · C11 charge 0→-1

2. **Closed-shell 3-centre relay** · Break C2–Cl3 · C2–C11 1→2 · Cl3 charge 0→-1 · C11 charge -1→0

### Declared endpoint

- chain · `[C&H1]=[C&H1]`

## Computation

no new calculation

## First answer

## Proposed pathway

This is a two-step, closed-shell, base-promoted dehydrochlorination of adjacent PVC units. It requires no O₂, oxidant, or photon.

1. **β-Deprotonation by hydroxide**\
   Hydroxide O(5) abstracts a hydrogen from the β-carbon C(11) of the carbon adjacent to the C–Cl unit.\
   - O(5)–H forms; C(11)–H breaks.\
   - Charge moves from O(5) to C(11): OH⁻ becomes H₂O and C(11) becomes a transient carbanion.\
   - No radicals are formed.

2. **Chloride elimination to form the backbone alkene**\
   The carbanion at C(11) expels Cl(3) from C(2) while the C(2)–C(11) bond is raised from single to double.\
   - C(2)–Cl breaks; C(2)=C(11) forms.\
   - Charge moves from C(11) to Cl, giving chloride ion.\
   - The resulting backbone unit contains the verified motif `[C&H1]=[C&H1]`.

Overall, one OH⁻ converts the saturated C–Cl site into a backbone C=C and water, releasing Cl⁻.

## Engine verification

- **Confirmed path:** `543dbdd241d8`
- **Operations:** 2 accepted steps, 1 chain expansion, 0 supplements, 0 withdrawals, 0 rejected checks.
- **Endpoint match:** the backbone C=C check matched atoms **2 and 11**.
- **Atom changes:** step 1 formed O(5)–H(12) and removed H(12) from C(11); step 2 formed C(2)=C(11) and removed C(2)–Cl(3).
- **Charge bookkeeping:** O(5) −1→0 and C(11) 0→−1 in step 1; C(11) −1→0 and Cl(3) 0→−1 in step 2. Unpaired electrons remained zero throughout.

## Qualifications

This is a **stepwise, E1cb-like representation**. The intermediate β-chloro carbanion is expected to be short-lived in water, and no barrier was calculated here. A concerted E2 pathway with hydroxide is also chemically plausible and would avoid that discrete carbanion; the engine did not test or exclude it. The verification establishes the atom and bond bookkeeping and the C=C endpoint, not the kinetic preference or absolute barrier.
