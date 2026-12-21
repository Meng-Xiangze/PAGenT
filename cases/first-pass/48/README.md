# Case 48

[All questions](../README.md) · [Operation record](record.json)

**reported** · declared target matched · 20 requests

## Original question

Poly(ethylene oxide), with the repeating unit –CH2CH2–O–, undergoes thermo-oxidative aging in air, in the dark. Propose a plausible elementary pathway that forms a hydroperoxide group (C–OOH) on a CH2 carbon next to an ether oxygen. The hydroperoxide must still be on the poly(ethylene oxide) chain at the end.

## Starting pool

Submitted SMILES · `[*:1]OCC[*:2].[O:3]=[O:4]`

Mapped structures in the initial material pool

`*[O:1][CH2:2][CH2:3]*`

`[O:4]=[O:5]` · X3Sigma_g-

### Modelling assumptions

Oxygen from air is modeled as triplet O2 supplied as its own molecule.

The PEO repeat is represented by the minimal periodic O-CH2-CH2 unit with open continuation sites; end groups are unspecified.

The reaction is thermal/dark thermo-oxidative aging; no illumination is supplied.

## Retained pathway

![Retained steps](path.svg)

Each row shows the participating species. The engine checked these edits against the material pool. It did not establish kinetics, chemical preference or agreement with the original question.

1. **Radical 3-centre relay** · O4–O5 2→1 · Form O4–H6 · C2 implicit H 2→1 · C2 unpaired e⁻ 0→1 · O5 unpaired e⁻ 0→1 · O4–O5 triplet→∅

2. **Homolysis ↔ recombination** · Form C2–O7 · O7–O8 2→1 · C2 unpaired e⁻ 1→0 · O8 unpaired e⁻ 0→1 · O7–O8 triplet→∅

3. **Radical 3-centre relay** · O4–O5 1→2 · Break O4–H6 · Form H6–O8 · O5 unpaired e⁻ 1→0 · O8 unpaired e⁻ 1→0 · O4–O5 ∅→unknown

4. **Radical 3-centre relay** · O12–O13 2→1 · Form O12–H14 · C9 implicit H 2→1 · C9 unpaired e⁻ 0→1 · O13 unpaired e⁻ 0→1 · O12–O13 triplet→∅

5. **Homolysis ↔ recombination** · Form C9–O15 · O15–O16 2→1 · C9 unpaired e⁻ 1→0 · O16 unpaired e⁻ 0→1 · O15–O16 triplet→∅

6. **Radical 3-centre relay** · O12–O13 1→2 · Break O12–H14 · Form H14–O16 · O13 unpaired e⁻ 1→0 · O16 unpaired e⁻ 1→0 · O12–O13 ∅→unknown

### Declared endpoint

- chain · `[O&X2]-[C&H1](-[O&H0]-[O&H1])-[C&H2]`
- chain · `[O&X2]-[C&H1](-[O&H0]-[O&H1])-[C&H2]`

## Computation

no new calculation

## First answer

## Plausible pathway, confirmed at the structural/electron-bookkeeping level

This is a radical-chain autoxidation route on the ether α-CH₂ positions of poly(ethylene oxide). It is not a claim about measured barriers or rates.

### Elementary sequence

For one PEO α-CH₂ site, the net sequence is:

1. **Chain radical formation by H abstraction**\
   Triplet O₂ abstracts an α-ether hydrogen from the PEO CH₂:
   \[
   \ce{ROO^\bullet? }\quad\text{more simply:}\quad
   \ce{PEO-CH2-H + ^3O2 -> PEO-CH^\bullet + HO2^\bullet}
   \]
   This is the slow, high-barrier entry step under dark thermal conditions.

2. **O₂ capture by the carbon radical**\
   \[
   \ce{PEO-CH^\bullet + ^3O2 -> PEO-CH-OO^\bullet}
   \]
   The carbon radical pairs with one oxygen of O₂, producing a chain-bound peroxy radical.

3. **Hydroperoxide formation by H transfer from HO₂•**\
   \[
   \ce{PEO-CH-OO^\bullet + HO2^\bullet -> PEO-CH-OOH + O2}
   \]
   The peroxy radical abstracts the hydroperoxyl hydrogen, giving the chain-bound hydroperoxide and returning O₂. The net reaction is therefore
   \[
   \ce{PEO-CH2-H + O2 -> PEO-CH-OOH}.
   \]

### Actual verified atom changes in the pool

The explored chain was expanded once to give the segment

\[
\ce{O1-C2-C3-O11-C9-C10},
\]

with ether oxygens O1 and O11 and CH₂ groups C2, C3, C9 and C10.

- **At C2, next to ether O1 (steps 1–3):**
  - O4–O5 abstracts H6 from C2, forming O4–H6 and a C2 radical.
  - O7–O8 adds to C2, forming C2–O7 and leaving O8 as the peroxy radical.
  - O8 abstracts H6 from O4, forming O8–H6 and releasing O2.

  Final hydroperoxide: **C2–O7–O8–H6**, with C2 still bonded to ether O1 and to C3.

- **At C9, next to ether O11 (steps 4–6):**
  - O12–O13 abstracts H14 from C9, forming O12–H14 and a C9 radical.
  - O15–O16 adds to C9, forming C9–O15 and leaving O16 as the peroxy radical.
  - O16 abstracts H14 from O12, forming O16–H14 and releasing O2.

  Final hydroperoxide: **C9–O15–O16–H14**, with C9 still bonded to ether O11 and to C10.

No backbone C–C or C–O bond was broken, and both chain continuation sites remained open. Thus the hydroperoxide groups remain on the PEO chain.

### Verification and limitations

- `confirm_path` succeeded: both declared chain motifs matched, at atoms **[1,2,3,7,8]** and **[9,10,11,15,16]**, through linked steps **1–6**.
- Operations recorded: **6 elementary steps, 1 chain expansion, 3 supply additions, 0 withdrawals, 0 rejected step checks**.
- The final pool contains **two** chain-bound hydroperoxides because the recorded endpoint repeated the same motif twice; either one already satisfies the requested C–OOH motif on a CH carbon next to an ether oxygen.
- One intermediate endpoint confirmation was rejected before the second C9 hydroperoxide was made; that was an endpoint/transcription mismatch, not a rejected elementary step.
- No photons were used, consistent with dark aging.
- No local DFT or barrier calculation was run. In particular, direct H abstraction from an ether α-CH₂ by triplet O₂ is expected to be slow; real aging may also involve trace initiators or prior hydroperoxide decomposition.
- The engine verified connectivity, atom balance and electron bookkeeping, but **not** radical-pair spin, triplet/singlet O₂ interconversion, or surface-crossing accessibility. Released O₂ is recorded with an unknown electronic term; the closed-shell O=O representation should not be read as proof of singlet O₂.
