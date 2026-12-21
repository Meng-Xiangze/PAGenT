# Case 84

[All questions](../README.md) · [Operation record](record.json)

**reported** · declared target matched · 13 requests

## Original question

Poly(ethylene terephthalate) (PET), repeating unit –O–CH2CH2–O–C(=O)–C6H4–C(=O)–, is exposed to superoxide anion (O₂•⁻) in the dark. Superoxide anion is in unlimited supply. Propose a plausible elementary pathway that cleaves a backbone ester linkage and leaves a carboxylate chain end (–C(=O)O⁻). The carboxylate chain end must still be on a PET fragment at the end.

## Starting pool

Submitted SMILES · `[*:1]OCCOC(=O)c1ccc(cc1)C(=O)[*:2].[O-][O]`

Mapped structures in the initial material pool

`*[O:1][CH2:2][CH2:3][O:4][C:5](=[O:6])[c:7]1[cH:8][cH:9][c:10]([C:13](*)=[O:14])[cH:11][cH:12]1`

`[O-:15][O:16]`

### Modelling assumptions

PET is represented by one regular linear period with an O-C(=O) junction between repeats.

Superoxide is a separate O2•− species in unlimited supply; the starting pool contains one molecule and more molecules may be supplied.

No solvent, pH, or other reagent was stated, so the pathway uses only PET, superoxide, and species formed from them.

A PET fragment means a polymeric chain that remains covalently joined to the new aromatic carboxylate end.

## Retained pathway

![Retained steps](path.svg)

Each row shows the participating species. The engine checked these edits against the material pool. It did not establish kinetics, chemical preference or agreement with the original question.

1. **Closed-shell 3-centre relay** · C5–O6 2→1 · Form C5–O15 · O6 charge 0→-1 · O15 charge -1→0

2. **Closed-shell 3-centre relay** · Break O4–C5 · C5–O6 1→2 · O4 charge 0→-1 · O6 charge -1→0

3. **Single-electron transfer** · O31–O32 1→2 · O16 charge 0→-1 · O16 unpaired e⁻ 1→0 · O31 charge -1→0 · O32 unpaired e⁻ 1→0 · O31–O32 ∅→unknown

4. **Heterolysis ↔ coordination** · Break O15–O16 · O15 charge 0→-1 · O16 charge -1→0

### Declared endpoint

- cleaved · `[C:1](=[O])-[O;X2:2]`
- chain · `c-C(=O)-[O&-]`

## Computation

no new calculation

## First answer

The engine confirmed the proposed pathway (`path_id` 4ed99e947e7b, status **confirmed**, `endpoint_verified: true`). The three declared target matches are:

- **Ester cleavage** (`cleaved`): broken bond **[4,5]** in step 2, matching `[C:1](=[O])-[O;X2:2]`.
- **Carboxylate chain end** (`chain`): matched atoms **[5,6,7,15]** in the final PET fragment, matching `c-C(=O)-[O&-]`.
- **Chain retention**: the carboxylate carbon C5 remains attached to aromatic C7 of the terephthalate unit, and that fragment continues through atoms 17–30 to open site atom 27. It is therefore still a PET fragment.

## Verified pathway

Atom numbering from the numbered pool:

- PET ester: **O4–C5(=O6)**, with C5 attached to aromatic C7.
- First superoxide: **O15(−)–O16•**.
- Second superoxide: **O31(−)–O32•**.

1. **Nucleophilic addition of superoxide to the ester carbonyl**\
   `polar_3center_relay`, roles a = O15, b = C5, c = O6.\
   O15–C5 forms; the C5=O6 π bond becomes a single bond; O6 becomes anionic. This gives the tetrahedral alkoxide intermediate.

2. **Collapse of the tetrahedral intermediate / ester C–O cleavage**\
   `polar_3center_relay`, roles a = O6, b = C5, c = O4.\
   O6 re-forms C5=O6 and O4–C5 breaks; O4 becomes the alkoxide end of the ethylene-glycol fragment. The PET aromatic fragment now carries C5(=O6)–O15–O16•, an acylperoxy radical.

3. **One-electron reduction of the acylperoxy radical**\
   `single_electron_transfer`, donor = O31 of a second superoxide, acceptor = O16.\
   O16 becomes O16−, giving the acylperoxy anion C5(=O6)–O15–O16−. The donor O31/O32 unit becomes closed-shell O=O (engine electronic state: unknown, but no photon was used).

4. **O–O heterolysis to the carboxylate**\
   `heterolysis_coordination`, roles a = O16, b = O15.\
   O15–O16 breaks; O15 becomes anionic and remains bonded to C5, giving **C5(=O6)–O15−**, i.e. the PET-bound carboxylate –C(=O)O−. O16 leaves as a neutral oxygen atom.

## Operation counts

From `confirm_path`:

- **4 accepted elementary steps**
- **1 chain expansion** (to display the PET continuation)
- **1 additional superoxide supplied**
- **0 withdrawals**
- **0 rejected step checks**
- No unlinked cleavages

All proposed steps were accepted; none were withdrawn or rejected.

## Unchecked and unresolved points

The engine verified connectivity, bond/charge/unpaired-electron bookkeeping and the declared endpoints. It did **not** establish kinetic feasibility, barriers, spin conservation, or medium stabilization. In particular:

- The terminal **O atom O16** produced in step 4 is a high-energy species; in a condensed PET phase it would likely be quenched by C–H abstraction or reaction with O2. That secondary fate was not modeled and is not part of the verified carboxylate target.
- The O=O electronic state from step 3 is recorded as **unknown**; no spin or intersystem-crossing check was performed.
- No DFT barrier calculation was run, so the ranking of this route against alternatives was not tested.
