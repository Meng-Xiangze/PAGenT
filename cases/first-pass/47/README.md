# Case 47

[All questions](../README.md) · [Operation record](record.json)

**reported** · declared target matched · 12 requests

## Original question

Natural rubber, that is polyisoprene, with the repeating unit –CH2–C(CH3)=CH–CH2–, undergoes thermo-oxidative aging in air, in the dark. Propose a plausible elementary pathway that forms an allylic hydroperoxide group (C–OOH) on an allylic carbon of a backbone methylene. The hydroperoxide must still be on the polyisoprene chain at the end.

## Starting pool

Submitted SMILES · `[*:1]C/C(C)=C\C[*:2].O=O`

Mapped structures in the initial material pool

`*[CH2:1]/[C:2]([CH3:3])=[CH:4]\[CH2:5]*`

`[O:6]=[O:7]` · X3Sigma_g-

### Modelling assumptions

Natural rubber is represented as cis-1,4-polyisoprene, preserving the cis double bond in the drawn repeat period.

Air supplies molecular oxygen, written as O2; atmospheric O2 is treated as triplet oxygen.

Thermo-oxidative aging supplies heat without illumination; no added initiator is specified.

The hydroperoxide may be located on either allylic backbone methylene; the question does not fix which end of the repeat unit.

## Retained pathway

![Retained steps](path.svg)

Each row shows the participating species. The engine checked these edits against the material pool. It did not establish kinetics, chemical preference or agreement with the original question.

1. **Radical 3-centre relay** · O6–O7 2→1 · Form O6–H8 · C1 implicit H 2→1 · C1 unpaired e⁻ 0→1 · O7 unpaired e⁻ 0→1 · O6–O7 triplet→∅

2. **Homolysis ↔ recombination** · Form C1–O9 · O9–O10 2→1 · C1 unpaired e⁻ 1→0 · O10 unpaired e⁻ 0→1 · O9–O10 triplet→∅

3. **Radical 3-centre relay** · O6–O7 1→2 · Break O6–H8 · Form H8–O10 · O7 unpaired e⁻ 1→0 · O10 unpaired e⁻ 1→0 · O6–O7 ∅→unknown

### Declared endpoint

- chain · `[C&H1](-[O&H0]-[O&H1])-C=C`

## Computation

no new calculation

## First answer

A chain-retaining allylic hydroperoxidation pathway is confirmed for dark thermo-oxidative aging.

### Elementary pathway

The cis-1,4-polyisoprene repeat was represented with allylic backbone methylene C1 adjacent to the retained C2=C4 double bond.

1. **Slow initiation — H transfer from allylic CH₂ to O₂**\
   Triplet O₂ (O6–O7) abstracts H8 from C1.\
   - Broken: C1–H8\
   - Formed: O6–H8\
   - Products: allylic chain radical at C1 and hydroperoxyl radical HOO• (O6–H–O7•).

2. **O₂ trapping of the allylic chain radical**\
   A second O₂ molecule is supplied by air. Its O9 end recombines with C1•.\
   - Formed: C1–O9\
   - Retained: O9–O10 single bond\
   - Product: chain-bound peroxyl radical, chain–C1–O9–O10•.

3. **Radical relay to the chain-bound hydroperoxide**\
   The terminal peroxyl oxygen O10 abstracts H8 from HOO•.\
   - Formed: O10–H8\
   - Broken: O6–H8\
   - O6–O7 increases from single to double, pairing the two radical centres.\
   - Products: chain–C1(H)–O9–O10–H and O₂ (O6=O7).

### Verified outcome

The final chain contains the allylic hydroperoxide motif\
**C1(H)(OOH)–C2=C4**, matched by the confirmation check on atoms **1, 2, 4, 9, and 10**. Both chain continuations at C1 and C5 remain present, so the hydroperoxide is still attached to the polyisoprene backbone. The C2=C4 double bond and cis-repeat carbon skeleton are retained.

### Operation record and limits

- Accepted chemical steps: **3**
- Added air supply: **1 additional O₂**
- Confirm-path match: **true**
- Rejected step checks: **0**
- One uncommitted proposal, direct recombination of C1• with HOO•, was **withdrawn**, not rejected; O₂ trapping was preferred under air because carbon radicals are normally captured rapidly by O₂.

The engine verified connectivity, charge and electron bookkeeping, but not barriers or spin-surface accessibility. The initial triplet-O₂ hydrogen abstraction is slow and energetically demanding, so this is a plausible dark thermal initiation/termination pathway rather than a claim that it is the dominant route. No photon was used. In the last step the engine returned the evolved O₂ with an **unknown electronic term**; its singlet/triplet identity and possible spin coupling remain unresolved.
