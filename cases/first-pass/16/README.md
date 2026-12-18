# Case 16

[All questions](../README.md) · [Operation record](record.json)

**reported** · declared target matched · 10 requests

## Original question

Poly(ethylene oxide) (PEO), repeating unit –CH2CH2–O–, undergoes inert thermal pyrolysis under nitrogen, with no O2 and no irradiation. Propose a plausible elementary pathway that leads to chain scission and forms an aldehyde chain end on the PEO fragments.

## Starting pool

Submitted SMILES · `[*:1]CCO[*:2]`

Mapped structures in the initial material pool

`*[CH2:1][CH2:2][O:3]*`

### Modelling assumptions

The PEO chain is treated as a regular linear homopolymer of –CH2CH2O– units; nitrogen is an inert atmosphere and is not included as a reactant.

The proposed elementary pathway is a radical pathway involving homolytic backbone C–O cleavage followed by dehydrogenation of an alkoxy radical to an aldehyde end and hydrogen transfer to the carbon radical.

No oxygen, ozone, water, or photons participate in the elementary chemistry.

## Retained pathway

![Retained steps](path.svg)

Each row shows the participating species. The engine checked these edits against the material pool. It did not establish kinetics, chemical preference or agreement with the original question.

1. **Homolysis ↔ recombination** · Break O3–C11 · O3 unpaired e⁻ 0→1 · C11 unpaired e⁻ 0→1

2. **Radical 3-centre relay** · C2–O3 1→2 · C2 implicit H 2→1 · O3 unpaired e⁻ 1→0 · C11 implicit H 2→3 · C11 unpaired e⁻ 1→0

### Declared endpoint

- cleaved · `[CH2:1][O:2]`
- chain · `[OX2][CH2][CH1](=[OX1])`

## Computation

no new calculation

## First answer

The path was confirmed. The modeled route uses only thermal, dark chemistry—no O₂, O₃, water, or photons.

**Proposed elementary sequence** (atom numbers are from the recorded pool):

1. **Backbone C–O homolysis.**\
   A backbone ether bond, C11–O3, breaks homolytically. This gives the radical pair
   - an alkoxy radical on the O-containing fragment: C2–O3•,
   - a carbon-centred radical on the other fragment: •C11H₂.\
   Verified change: C11–O3 bond order 1→0; one unpaired electron on C11 and one on O3.

2. **Radical H relay, then π-bond formation within the same accepted step.**\
   The carbon radical C11• abstracts a hydrogen from the adjacent CH₂ carbon C2. The radical relay forms C11–H and leaves C2• next to O3•. Electron rearrangement then pairs the two adjacent unpaired electrons to make the C2=O3 double bond.\
   Verified changes: C2–O3 bond order 1→2; C2 loses one H; C11 gains that H; both radicals are quenched. This produces the aldehyde end
   \[
   \mathrm{-O6-CH_2(1)-CH(2){=}O3}
   \]
   i.e. an –O–CH₂–CHO chain end.

**Endpoint verification:** the engine matched the requested cleavage `[CH2:1][O:2]` to broken bond C11–O3, and matched the aldehyde chain motif `[OX2][CH2][CH1](=[OX1])` to O6–C1–C2(=O3). Both requirements passed together.

**Operation counts:** accepted steps = 2; chain expansions = 3; added supplies = 0; withdrawals = 0; rejected step checks = 0. Thus this is an accepted two-step mechanism, not a withdrawn or rejected proposal.

**Scope and unresolved points:** the carbonyl oxygen is an original PEO backbone ether oxygen; no external oxygen is required. The engine verified connectivity, bond-order changes, radical/charge bookkeeping, and the declared endpoint only. It did not establish a thermal barrier, a required pyrolysis temperature, radical-cage/spin behavior, or that other pathways are excluded. In particular, C–O homolysis is proposed as a high-temperature initiation step, not proved kinetically here. The modeled fragment on the other side of the break becomes a saturated carbon end; the calculation only confirmed the required aldehyde end, not every possible end group of a real PEO sample.
