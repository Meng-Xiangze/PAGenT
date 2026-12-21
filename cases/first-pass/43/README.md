# Case 43

[All questions](../README.md) · [Operation record](record.json)

**reported** · declared target matched · 13 requests

## Original question

1,4-Polybutadiene, repeating unit –CH2–CH=CH–CH2–, is in contact with a trace of acetic acid, in the dark, under anaerobic conditions. Propose a plausible elementary pathway in which acetic acid catalyzes chain scission of the polybutadiene backbone.

## Starting pool

Submitted SMILES · `[*:1]CC=CC[*:2].CC(=O)O`

Mapped structures in the initial material pool

`*[CH2:1][CH:2]=[CH:3][CH2:4]*`

`[CH3:5][C:6](=[O:7])[O:8][H:9]`

### Modelling assumptions

Trace acetic acid is represented by one explicit acetic acid molecule per generic polybutadiene repeat window.

Anaerobic conditions are interpreted as absence of O2 and other external oxidants.

The polybutadiene has unspecified cis/trans stereochemistry because the request does not specify it.

The chain is treated as a regular 1,4-polybutadiene backbone; only one repeat window is written initially.

## Retained pathway

![Retained steps](path.svg)

Each row shows the participating species. The engine checked these edits against the material pool. It did not establish kinetics, chemical preference or agreement with the original question.

1. **Closed-shell 3-centre relay** · C2–C3 2→1 · Form C2–H9 · Break O8–H9 · C3 charge 0→1 · O8 charge 0→-1

2. **Closed-shell 3-centre relay** · C3–C4 1→2 · Break C4–C13 · C10–C11 2→1 · C10–C13 1→2 · C3 charge 1→0 · C11 charge 0→1

3. **Closed-shell 3-centre relay** · Form O8–H14 · C11–C12 1→2 · O8 charge -1→0 · C11 charge 1→0 · C12 implicit H 2→1

### Declared endpoint

- cleaved · `[C&H2:1](-[C&H2:2]-[C&H1:5]=[C&H1:6])-[C&H1:3]=[C&H1:4]`
- present · `CC(=O)O`

## Computation

no new calculation

## First answer

A formal closed-shell, acid-catalyzed ionic pathway can be written; it requires no photons, O₂, or radical intermediates. The engine confirms the structural path and atom bookkeeping, but not its barrier or the stability of the ionic intermediate.

### Accepted pathway

Number the expanded window so that the relevant 1,5-diene segment is

\[
\mathrm{C11=C10-C13-C4-C3=C2}
\]

with the scissile backbone bond being **C13–C4**. Acetic acid is \(\mathrm{CH_3C(=O)O8-H9}\).

1. **Proton transfer from acetic acid to the alkene.**\
   H9 moves from O8 to C2; C2=C3 is reduced to a single bond, and the positive charge is placed on C3:
   \[
   \mathrm{AcOH + >C2=C3< \;\rightarrow\; AcO^- + >C2(H)-C3^+<}
   \]
   This is an intimate carbocation/carboxylate ion pair, not a neutral addition product.

2. **β-Scission of the carbocation and allylic resonance shift.**\
   The C3–C4 σ pair forms C3=C4 while the central backbone bond C4–C13 breaks. The resulting allylic cation at C13 is delocalized: C10=C11 becomes single, C10–C13 becomes double, and the positive charge moves to C11.
   \[
   \mathrm{C3-C4-C13 \;\rightarrow\; C3=C4 + C13=C10-C11^+}
   \]
   This is the actual chain-scission step: **bond 4–13 is absent afterward**.

3. **Proton return and catalyst regeneration.**\
   Acetate O8⁻ abstracts a β-proton from C12; C11–C12 becomes a double bond, neutralizing C11⁺. The proton is now on O8, regenerating acetic acid exactly. The right-hand fragment becomes the conjugated diene
   \[
   \mathrm{C13=C10-C11=C12}.
   \]
   Overall, one hydrogen has effectively moved from C12 to C2 through acetic acid, while the central C–C bond has been cleaved and the acid is regenerated.

### What was verified

- Accepted elementary steps: **3**.
- Chain expansion: **1**; additional supplies: **0**.
- Confirmed cleavage: **C4–C13**.
- Acetic acid present before and after: **1 → 1**.
- All accepted steps are closed-shell with no unpaired electrons; net charge returns to zero.
- Conditions used: dark, no photons, no added O₂.

Bookkeeping: one provisional proton-transfer proposal was **withdrawn** for correction, and one commit attempted before reducing C2=C3 was **rejected** on carbon-valence grounds; neither is part of the accepted pathway.

### Important uncertainty

This is a structurally coherent ionic mechanism, not evidence for a low barrier. Acetic acid is a weak acid, and forming a secondary carbocation/acetate pair in a nonpolar polybutadiene environment is strongly unfavorable unless the contact ion pair is stabilized or the reaction occurs at elevated temperature or with a stronger acid/polar additive. No DFT barrier or ion-pair lifetime was computed here, so the route should be regarded as a formal candidate; the engine did not rule out other ionic or concerted routes.
