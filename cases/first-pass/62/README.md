# Case 62

[All questions](../README.md) · [Operation record](record.json)

**reported** · declared target matched · 15 requests

## Original question

Poly(vinyl chloride) (PVC), repeating unit –CH2–CHCl–, is irradiated with UV light under nitrogen, with no O2. Propose a plausible elementary pathway that releases hydrogen chloride (HCl) and leaves a C=C bond on the PVC backbone.

## Starting pool

Submitted SMILES · `[*:1][CH2:4][CH:5]([Cl:6])[*:2]`

Mapped structures in the initial material pool

`*[CH2:4][CH:5](*)[Cl:6]`

### Modelling assumptions

The PVC is treated as an ideal unbranched linear chain represented by its –CH2–CHCl– repeat period.

The UV dose, irradiation wavelength, temperature and pressure are unspecified; irradiation is represented as UV light without a finite photon count.

Nitrogen is treated as an inert oxygen-free atmosphere, and no O2-containing supply is added.

Only net dehydrochlorination to a backbone alkene is required; radical initiation and other possible degradation products are left to the mechanism explanation rather than locked as endpoints.

## Retained pathway

![Retained steps](path.svg)

Each row shows the participating species. The engine checked these edits against the material pool. It did not establish kinetics, chemical preference or agreement with the original question.

1. **4-centre cyclic concerted** · C4–C5 1→2 · Break C5–Cl6 · Form Cl6–H7 · C4 implicit H 2→1

### Declared endpoint

- cleaved · `[CH:1][Cl:2]`
- chain · `[C&H1]=[C&H1]`
- free · `[H]Cl`

## Computation

no new calculation

## First answer

The verified pathway is a **single concerted four-centre dehydrochlorination** within one PVC repeat unit.

Using the numbered atoms:

- C4 = the –CH₂– carbon
- C5 = the –CHCl– carbon
- Cl6 = chlorine bound to C5
- H7 = one hydrogen on C4

The accepted elementary step is:

\[
\mathrm{C4{-}C5:\ 1\to2}
\]
\[
\mathrm{C4{-}H7:\ 1\to0}
\]
\[
\mathrm{C5{-}Cl6:\ 1\to0}
\]
\[
\mathrm{Cl6{-}H7:\ 0\to1}
\]

So the concerted change is:

\[
\ce{-CH2-CHCl- -> -CH=CH- + HCl}
\]

The backbone carbons C4 and C5 become a C=C bond; each retains one hydrogen and both chain-continuation sites, so the chain is retained. HCl is released as a separate molecule. The step has no net change in charge or unpaired electrons.

`confirm_path` matched:

- the broken C5–Cl6 bond,
- the required backbone motif `[C&H1]=[C&H1]` on atoms 4–5,
- free HCl from atoms 6–7.

Operation counts: **1 accepted step, 0 expansions, 0 supplies, 3 withdrawals, 0 rejected step checks.** I also explored a radical sequence—C–Cl homolysis, Cl• β-H abstraction, then radical pairing—but the later radical-pairing proposal returned by `check_steps` was the forward bond-cleavage direction rather than the desired C=C formation, so I withdrew that sequence. Withdrawal is not rejection; the radical route was not established as impossible.

Unresolved: the engine verified connectivity and electron bookkeeping, not a barrier or excited-state pathway. The geometry preview gave a sampled C4···Cl6 distance of about 2.71 Å, but that is only a geometric clue. No local DFT barrier was calculated, and UV absorption/excited-state evolution remains unverified (`absorption_verified: false`, `electronic_evolution_verified: false`, recorded photons: 0). The step is therefore structurally verified as a plausible concerted elimination, with UV acting as the supplied activation condition rather than a separately verified photon-absorption event.
