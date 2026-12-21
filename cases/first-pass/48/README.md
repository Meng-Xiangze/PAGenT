# Case 48

[All questions](../README.md) · [Operation record](record.json)

**reported** · declared target matched · 11 requests

## Original question

Poly(ethylene oxide), with the repeating unit –CH2CH2–O–, undergoes thermo-oxidative aging in air, in the dark. Propose a plausible elementary pathway that forms a hydroperoxide group (C–OOH) on a CH2 carbon next to an ether oxygen. The hydroperoxide must still be on the poly(ethylene oxide) chain at the end.

## Starting pool

Submitted SMILES · `[*:1]CCO[*:2].O=O`

Mapped structures in the initial material pool

`*[CH2:1][CH2:2][O:3]*`

`[O:4]=[O:5]` · X3Sigma_g-

### Modelling assumptions

Air is represented by molecular oxygen as the oxidant, with no other air components included.

The polymer is treated as a regular linear poly(ethylene oxide) chain; the written period is one –CH2CH2–O– unit.

The reaction proceeds thermally in the dark without illumination.

## Retained pathway

![Retained steps](path.svg)

Each row shows the participating species. The engine checked these edits against the material pool. It did not establish kinetics, chemical preference or agreement with the original question.

1. **Radical 3-centre relay** · O4–O5 2→1 · Form O4–H11 · C2 implicit H 2→1 · C2 unpaired e⁻ 0→1 · O5 unpaired e⁻ 0→1 · O4–O5 triplet→∅

2. **Homolysis ↔ recombination** · Form C2–O9 · O9–O10 2→1 · C2 unpaired e⁻ 1→0 · O10 unpaired e⁻ 0→1 · O9–O10 triplet→∅

3. **Radical 3-centre relay** · O4–O5 1→2 · Break O4–H11 · Form O10–H11 · O5 unpaired e⁻ 1→0 · O10 unpaired e⁻ 1→0 · O4–O5 ∅→unknown

### Declared endpoint

- chain · `[C&H1](-[O&H0]-C)(-C)-[O&H0]-[O&H1]`

## Computation

no new calculation

## First answer

A plausible dark thermo-oxidative radical-chain pathway is:

1. **Initiation by H abstraction at the α-ether CH₂**\
   Triplet O₂ (atoms 4–5) abstracts H11 from C2, the CH₂ carbon bonded to ether oxygen O3.\
   - C2–H11 breaks; O4–H11 forms.\
   - C2 becomes a chain carbon radical; the remaining O₂ fragment is HO₂• with the radical on O5.\
   This is spin-allowed on a triplet surface, although direct thermal abstraction by O₂ is expected to be slow.

2. **O₂ capture by the chain carbon radical**\
   A second O₂ molecule (atoms 9–10) adds to C2.\
   - C2–O9 forms.\
   - O9–O10 is reduced to a single bond and the radical resides on terminal O10.\
   The result is a poly(ethylene oxide) chain peroxyl radical, PEO–C(H)(O–O•).

3. **Hydroperoxide formation by H transfer**\
   The chain peroxyl radical O10 abstracts H11 from the HO₂• formed in step 1.\
   - O10–H11 forms and O4–H11 breaks.\
   - O4–O5 is restored to a double bond, regenerating O₂.\
   The final chain carries C2–O9–O10–H11, i.e. a C–OOH group on the carbon adjacent to ether oxygen O3.

Net result: one O₂ is incorporated as the hydroperoxide, while the initiating O₂ fragment is regenerated. The hydroperoxide remains covalently attached to the PEO chain; C2 retains its bonds to C1 and ether O3 and has one remaining hydrogen.

**Verification status**
- Confirmed path: `cf2055d667be`.
- Three accepted elementary steps, one chain expansion, one additional O₂ supply, zero withdrawals and zero rejected steps.
- Endpoint check matched the required chain motif through atoms 1, 2, 3, 7, 9 and 10.
- No transcription refinement was required.

**Unchecked points**
The engine verifies atom connectivity and electron bookkeeping, not activation barriers, diffusion, cage escape, or kinetics. The initial spin coupling after step 1 and the electronic term of regenerated O₂ after step 3 are not assigned. The direct O₂-initiated abstraction may therefore be slow under genuinely dark thermal conditions, and the relative importance of this route versus trace-radical initiation remains unestablished.
