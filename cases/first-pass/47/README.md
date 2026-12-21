# Case 47

[All questions](../README.md) · [Operation record](record.json)

**reported** · declared target matched · 11 requests

## Original question

Natural rubber, that is polyisoprene, with the repeating unit –CH2–C(CH3)=CH–CH2–, undergoes thermo-oxidative aging in air, in the dark. Propose a plausible elementary pathway that forms an allylic hydroperoxide group (C–OOH) on an allylic carbon of a backbone methylene. The hydroperoxide must still be on the polyisoprene chain at the end.

## Starting pool

Submitted SMILES · `[*:1][CH2:2]/[C:3]([CH3:6])=[CH:4]\[CH2:5][*:2].[O:7]=[O:8]`

Mapped structures in the initial material pool

`*[CH2:2]/[C:3](=[CH:4]\[CH2:5]*)[CH3:6]`

`[O:7]=[O:8]` · X3Sigma_g-

### Modelling assumptions

Natural rubber is represented as cis-1,4-polyisoprene, with one C5H8 repeat period and open continuation ports at both chain ends.

Air is represented by molecular oxygen; the polymer is treated in bulk, with no separate aqueous or stated gas-phase medium.

The temperature is not specified beyond thermo-oxidative aging, and no exact temperature or oxygen pressure is assigned.

The hydroperoxide may be located at either allylic backbone methylene of the isoprene repeat; the elementary pathway selects one such site.

## Retained pathway

![Retained steps](path.svg)

Each row shows the participating species. The engine checked these edits against the material pool. It did not establish kinetics, chemical preference or agreement with the original question.

1. **Radical 3-centre relay** · O7–O8 2→1 · Form O7–H14 · C2 implicit H 2→1 · C2 unpaired e⁻ 0→1 · O8 unpaired e⁻ 0→1 · O7–O8 triplet→∅

2. **Homolysis ↔ recombination** · Form C2–O15 · O15–O16 2→1 · C2 unpaired e⁻ 1→0 · O16 unpaired e⁻ 0→1 · O15–O16 triplet→∅

3. **Radical 3-centre relay** · Form O16–H17 · C12 implicit H 2→1 · C12 unpaired e⁻ 0→1 · O16 unpaired e⁻ 1→0

### Declared endpoint

- chain · `[C&H1](-[O&X2]-[O&X2&H1])(-C=C)-C`

## Computation

no new calculation

## First answer

A chemically reasonable dark thermo-oxidative route is the standard allylic autoxidation sequence, with the final hydroperoxide retained on the polyisoprene backbone.

### Accepted elementary pathway

1. **Initiation by allylic H abstraction from triplet O₂**\
   The first O₂ molecule abstracts a hydrogen from backbone allylic methylene C2 through a three-centre radical relay:
   \[
   \ce{chain-CH2 + ^3O2 -> chain-CH^. + HOO^.}
   \]
   In the numbered pool this breaks C2–H14 and forms O7–H14, leaving an allylic radical at C2 and an unpaired electron on O8. This is an endothermic/barrier-bearing initiation step, not claimed to be fast in the dark.

2. **O₂ capture by the allylic radical**\
   A second O₂ molecule adds at C2:
   \[
   \ce{chain-CH^. + O2 -> chain-CH(OO)^.}
   \]
   The engine records formation of C2–O15 and leaves the terminal peroxyl radical on O16. This is the usual propagation step; the O₂ approach is open and produces the chain-bound peroxyl radical.

3. **Hydrogen transfer to give the hydroperoxide**\
   The terminal peroxyl oxygen O16 abstracts a hydrogen from C12, the adjacent allylic backbone methylene of the neighbouring repeat:
   \[
   \ce{chain-CH(OO)^. + chain'-CH2 -> chain-CH(OOH) + chain'-CH^.}
   \]
   This forms O16–H17 and leaves an allylic radical at C12. The hydroperoxide is therefore covalently attached to the chain as C2–O15–O16–H17, while the radical is transferred to another chain position so propagation can continue.

### Verification

- **Path result:** confirmed.
- **Elementary steps:** 3 accepted; 0 withdrawals; 0 rejected step checks.
- **End-point match:** atoms C2, C3, C4, C12, O15 and O16 satisfy the required motif `[C&H1](-O-O-H)(-C=C)-C`, i.e. a backbone allylic carbon bearing `–OOH`, still bonded into the polyisoprene chain.
- **Chain continuity:** the hydroperoxide-bearing carbon C2 retains bonds to C3 and C12; the hydroperoxide was not released as a free species.
- **Supplies/expansions:** one neighbouring repeat was expanded and one additional O₂ was supplied.

### Qualifications

- In bulk rubber, an **intermolecular** H transfer from another polyisoprene chain is an equally plausible, perhaps dominant, propagation route; the verified route uses the geometrically convenient 1,5-intramolecular transfer from the adjacent repeat. No barrier comparison was calculated here.
- Radical-pair spin coupling and possible triplet/singlet constraints were **not** established by the engine.
- The workbench records the medium as `gas` because only water or gas are available as medium labels; the real system is a bulk elastomer in air. This affects kinetics, not the verified atom connectivity.
- The route accounts for formation of one chain-bound hydroperoxide plus residual HOO• and a backbone allylic radical; it does not assert a termination or product distribution.
