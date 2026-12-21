# Case 42

[All questions](../README.md) · [Operation record](record.json)

**reported** · declared target matched · 8 requests

## Original question

1,4-Polybutadiene, repeating unit –CH2–CH=CH–CH2–, is placed in an aqueous alkaline medium. Water and hydroxide are in unlimited supply. The sample is kept in the dark, without oxygen. Propose a plausible elementary pathway for alkaline hydrolytic backbone scission that forms an alcohol chain end on the polybutadiene fragments.

## Starting pool

Submitted SMILES · `[*:1]CC=CC[*:2].O.[OH-]`

Mapped structures in the initial material pool

`*[CH2:1][CH:2]=[CH:3][CH2:4]*`

`[O:5]([H:7])[H:8]`

`[O-:6][H:9]`

### Modelling assumptions

The 1,4-polybutadiene is represented as a regular linear –CH2–CH=CH–CH2– repeat without specifying cis/trans stereochemistry, which the question does not state.

Water and hydroxide are represented as unlimited supply species in the aqueous medium.

The sample is dark and oxygen-free, so no photochemical or O2-dependent step is included.

## Retained pathway

![Retained steps](path.svg)

Each row shows the participating species. The engine checked these edits against the material pool. It did not establish kinetics, chemical preference or agreement with the original question.

1. **Closed-shell 3-centre relay** · Break C4–C13 · Form O6–C13 · C4 charge 0→-1 · O6 charge -1→0

2. **Closed-shell 3-centre relay** · Form C4–H7 · Break O5–H7 · C4 charge -1→0 · O5 charge 0→-1

### Declared endpoint

- cleaved · `[C:1]-[C:2]`
- chain · `[O&H1]-[C&X4]`

## Computation

no new calculation

## First answer

### Proposed pathway

I treated the polymer as a regular 1,4-polybutadiene chain and expanded one inter-unit junction. The reactive bond is the bond between allylic CH₂ carbons of adjacent repeat units, **C4–C13**:

\[
\mathrm{-C1H_2-C2H=C3H-C4H_2-C13H_2-C10H=C11H-C12H_2-}
\]

**Step 1 — hydroxide attack and C–C cleavage.**\
Hydroxide O6 attacks the allylic carbon C13 while the inter-unit C4–C13 bond breaks:

- form **C13–O6**
- break **C4–C13**
- O6 changes from −1 to 0, giving the alcohol oxygen
- C4 becomes a resonance-stabilized **allylic carbanion**

This is an associative three-centre step; the engine records a pentacoordinate C13 at the transition state. That describes a demanding substitution-like geometry, not a calculated low barrier.

**Step 2 — proton transfer from water.**\
The allylic carbanion C4 abstracts a proton (H7) from a water molecule O5–H7:

- form **C4–H7**
- break **O5–H7**
- C4 returns to neutrality
- water becomes hydroxide, so **OH⁻ is regenerated**

### Result and checks

The verified endpoint contains:

- cleavage of the inter-unit **C4–C13** bond;
- an alcohol end **O6–C13**, with C13 being an sp³ carbon bonded to H₂, O6H and C10;
- an alcohol-bearing polybutadiene fragment and a second fragment terminating in saturated C4–H₃;
- no net consumption of hydroxide: water is consumed and OH⁻ regenerated.

The path was confirmed as one linked product pathway: **2 committed steps, 1 chain expansion, 0 additional supplies, 0 withdrawals and 0 rejected step checks**.

This is a closed-shell, dark, oxygen-free mechanism. The engine verified connectivity, electron and charge bookkeeping, and the requested motifs; it did **not** establish a barrier. In particular, formation of an allylic carbanion by heterolytic C–C cleavage is expected to be energetically demanding, so the proposal should be read as a plausible formal elementary route rather than proof of a favorable rate under unspecified ambient conditions.
