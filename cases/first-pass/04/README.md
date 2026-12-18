# Case 04

[All questions](../README.md) · [Operation record](record.json)

**reported** · declared target matched · 11 requests

## Original question

Consider a PVC chain whose backbone contains the segment –CH=CH–CH=CH–CHCl–CH2–CHCl–, with hydrogen chloride present, kept in the dark without oxygen. Propose a plausible elementary pathway by which that hydrogen chloride leads to the release of another hydrogen chloride molecule and extends the diene to a triene.

## Starting pool

Submitted SMILES · `[*:1][CH:1]=[CH:2]-[CH:3]=[CH:4]-[CH:5]([Cl:8])-[CH2:6]-[CH:7]([Cl:9])[*:2].[H:10][Cl:11]`

Mapped structures in the initial material pool

`*[CH:1]=[CH:2][CH:3]=[CH:4][CH:5]([CH2:6][CH:7](*)[Cl:9])[Cl:8]`

`[H:10][Cl:11]`

### Modelling assumptions

The shown segment is embedded in a longer ordinary PVC backbone; the two * marks are unspecified chain continuation.

Because the window is locally modified by the diene, its continuations are treated as open PVC chain ports rather than a pristine periodic cell.

Polymer stereochemistry is unspecified and not constrained.

Hydrogen chloride is supplied as one HCl molecule; no oxygen, radical initiator, or other reagent is present.

The conditions are dark and oxygen-free, so the proposed pathway is an ionic HCl-catalysed elimination rather than a radical process.

The requested triene is the conjugated extension formed locally at the CHCl/CH2 site adjacent to the existing diene.

## Retained pathway

![Retained steps](path.svg)

Each row shows the participating species. The engine checked these edits against the material pool. It did not establish kinetics, chemical preference or agreement with the original question.

1. **6-centre cyclic concerted** · C5–C6 1→2 · Break C5–Cl8 · Form Cl8–H10 · Break H10–Cl11 · Form Cl11–H12 · C6 implicit H 2→1

### Declared endpoint

- cleaved · `[CH]=[CH]-[CH:1]([Cl:2])-[CH2]`
- chain · `[CH]=[CH]-[CH]=[CH]-[CH]=[CH]`
- free · `[H]Cl`

## Computation

no new calculation

## First answer

## Outcome

The declared endpoint was verified after one accepted elementary step (path `fb53b89c1fcd`, confirmed).

**Net change observed by the engine (step 1):**

| Event | Atoms | Bond |
|---|---|---|
| Ring closes | C5–C6 | order 1 → 2 (new π bond, diene → triene) |
| Ring opens | C5–Cl8 | 1 → 0 (allylic chlorine leaves) |
| New σ bond | Cl8–H10 | 0 → 1 (HCl formed from the departing Cl + incoming H) |
| Ring opens | Cl11–H10 | 1 → 0 (incoming HCl is deprotonated) |
| New σ bond | Cl11–H12 (H on C6) | 0 → 1 (second HCl regenerated) |
| Ring opens | C6–H | 1 → 0 (β‑hydrogen removed from CH₂) |

Element counts conserved (C₇Cl₃H₉); unpaired electrons 0 → 0; formal charges 0 → 0; molecules 2 → 3. Confirmed checks: broken bond [5,8]; triene chain path C1=C2–C3=C4–C5=C6; chlorine-containing species count 1 → 2 (one HCl molecule is present as net product).

## Mechanistic description

The species that is the whole starting point is the allylic chloride –CH=CH–CH=CH–**CHCl–CH₂**– plus one HCl molecule in the dark, without O₂. The pathway accepted is a single concerted six-centre relay (v1 = C6, v2 = C5, v3 = Cl8, v4 = H10, v5 = Cl11, v6 = H on C6):

1. The hydrogen H10 of the incoming HCl is delivered to the leaving chlorine Cl8 on the allylic carbon C5, while the C5–Cl8 bond breaks.
2. Simultaneously, the β‑hydrogen on C6 is removed.
3. The electron pair left behind at C6 and the breaking C5–Cl8 electron pair form the C5=C6 π bond, extending the conjugated diene to the triene –CH=CH–CH=CH–CH=CH–.
4. The liberated H on C6 becomes bonded to Cl11, which lost its hydrogen in step 1.

So the incoming HCl is consumed and a **new** HCl molecule (Cl8–H10) is released: atom identities are exchanged, the HCl is a catalyst, and the overall stoichiometry is simply loss of HCl from the chain (one HCl in, one HCl out). Because the relay is concerted through a cyclic six-membered TS as drawn by the engine, no free carbocation, chloride ion, or ion pair is required, and no charges or radicals appear at any point in the recorded route. Being in the dark and oxygen-free is consistent with this thermal, ionic-type elimination: no photon is absorbed and no O₂/radical/peroxyl chemistry is involved.

## Unchecked / uncertain items

- **Barriers were not computed.** The engine verified connectivity, atom balance, Lewis bookkeeping, and the declared targets only. The relative accessibility versus alternative routes — e.g. stepwise protonation to a chain carbocation + Cl⁻ ion pair followed by deprotonation, or a plain four-centre elimination of the chain's own HCl — is untested here, and separated-ion pathways would additionally depend on ion-pair stabilisation in the polymer matrix that has not been assessed.
- Analogy/cards in the library (e.g. HCl-catalysed PVC dehydrochlorination as a documented use of the 6-centre rule) motivate the choice but establish no barrier.
- Stereochemistry and the longer-chain continuations (kept as open sites s1, s2) were not part of the endpoint and remain unconstrained.
- No calculation of excited states, spin or surface crossings was performed (none are relevant to this closed-shell step).
