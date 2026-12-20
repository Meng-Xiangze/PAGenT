# Case 42

[All questions](../README.md) · [Operation record](record.json)

**reported** · declared target matched · 8 requests

## Original question

1,4-Polybutadiene, repeating unit –CH2–CH=CH–CH2–, is placed in an aqueous alkaline medium. Water and hydroxide are in unlimited supply. The sample is kept in the dark, without oxygen. Propose a plausible elementary pathway for alkaline hydrolytic backbone scission that forms an alcohol chain end on the polybutadiene fragments.

## Starting pool

Submitted SMILES · `[*:1][CH2:1][CH:2]=[CH:3][CH2:4][*:2].O.[OH-]`

Mapped structures in the initial material pool

`*[CH2:1][CH:2]=[CH:3][CH2:4]*`

`[O:5]([H:7])[H:8]`

`[O-:6][H:9]`

### Modelling assumptions

One shortest repeat unit –CH2–CH=CH–CH2– is written for the regular linear 1,4-polybutadiene chain; adjacent repeat units are joined by a CH2–CH2 bond.

Water and hydroxide are included as separate unlimited supply species in the aqueous alkaline medium; no oxygen is supplied and light is excluded.

The request does not specify which backbone bond cleaves, so a representative backbone C–C single bond is recorded for the required scission.

The requested alcohol chain end is represented as a primary –CH2OH terminus on a polybutadiene fragment.

## Retained pathway

![Retained steps](path.svg)

Each row shows the participating species. The engine checked these edits against the material pool. It did not establish kinetics, chemical preference or agreement with the original question.

1. **6-centre cyclic concerted** · Break C1–C2 · Form C1–O5 · Form C2–H9 · Break O5–H7 · Form O6–H7 · Break O6–H9

### Declared endpoint

- cleaved · `[C&H2:1]-[C&H1:2]`
- chain · `[C&H2]-[O&H1]`

## Computation

no new calculation

## First answer

The proposed alkaline hydrolytic backbone scission is a single concerted six-centre relay.

### Verified atom-level change

A water molecule (**O5**, H7, H8) and hydroxide (**O6**, H9, charge −1) act together with the allylic backbone bond **C1–C2**:

- **C1–C2 breaks**.
- **C1–O5 forms**; O5 retains H8, giving a **–CH₂–OH** alcohol chain end at C1.
- **C2–H9 forms**; H9 is the hydrogen originally on hydroxide.
- **O5–H7 breaks**, and **H7 bonds to O6**.
- **O6–H9 breaks**, so hydroxide is regenerated as **O6–H7⁻**.

Thus the net change is

\[
\ce{C1-C2 + H2O -> C1-OH + C2-H}
\]

with hydroxide acting as a proton relay rather than being consumed. The other fragment remains vinyl-terminated at C2–C3. Both relay hydrogens were tracked explicitly.

### What the engine confirmed

- Cleaved target: the **C1–C2** bond is present initially and absent finally.
- Alcohol-end target: **C1–O5** is formed and O5 carries one hydrogen, giving a primary alcohol end.
- Charge is conserved: the final hydroxide O6–H7 retains the single negative charge.
- No radicals are formed; no photon step is involved; the recorded conditions remain dark aqueous alkaline medium with no oxygen.
- Endpoint check is linked to the committed step; there are no unlinked cleavages.

### Operations and caveats

Operations: **1 expansion**, **1 accepted step**, **0 new supplies**, **1 withdrawal**, **0 rejected step checks**. The earlier two-step polar proposal was withdrawn before commitment; withdrawal is not a rejection. The expansion was needed to give C1 a real preceding polymer atom, confirming that C1–OH is a chain end rather than an isolated carbon.

The engine verifies connectivity, electron bookkeeping, charge and the declared endpoints. It does **not** establish the barrier or prove that this concerted cleavage of an unactivated C–C bond is kinetically facile. No local DFT calculation was run, so the barrier remains uncertain. Nevertheless, within the stated dark, oxygen-free aqueous alkaline medium, the six-centre relay is a structurally consistent elementary proposal that avoids a discrete vinyl carbanion and regenerates hydroxide.
