# Case 67

[All questions](../README.md) · [Operation record](record.json)

**reported** · declared target matched · 11 requests

## Original question

Poly(ethylene oxide) (PEO, repeating unit *CCO*) undergoes photo-oxidation under UV light in air. Assume a discrete trace of tert-butyl hydroperoxide (t-BuOOH, CC(C)(C)OO) is already present as a peroxide photoinitiator. Propose a plausible elementary pathway that forms a backbone α-ether hydroperoxide group (–CH(OOH)–O–) on the PEO chain. The hydroperoxide must still be on the polymer at the end.

## Starting pool

Submitted SMILES · `[*:1][CH2:1][CH2:2][O:3][*:2].CC(C)(C)OO.O=O`

Mapped structures in the initial material pool

`*[CH2:1][CH2:2][O:3]*`

`[CH3:4][C:5]([CH3:6])([CH3:7])[O:8][O:9][H:12]`

`[O:10]=[O:11]` · X3Sigma_g-

### Modelling assumptions

Air is represented only by O2; other atmospheric components are omitted.

The PEO chain is represented by one regular CCO repeat with open continuations at both ends.

UV irradiation is recorded as illumination without a specified finite photon dose.

The stated trace of tert-butyl hydroperoxide is included as supplied photoinitiator; no additional initiator is added.

## Retained pathway

![Retained steps](path.svg)

Each row shows the participating species. The engine checked these edits against the material pool. It did not establish kinetics, chemical preference or agreement with the original question.

1. **Homolysis ↔ recombination** · Break O8–O9 · O8 unpaired e⁻ 0→1 · O9 unpaired e⁻ 0→1

2. **Radical 3-centre relay** · Form O9–H13 · C2 implicit H 2→1 · C2 unpaired e⁻ 0→1 · O9 unpaired e⁻ 1→0

3. **Homolysis ↔ recombination** · Form C2–O10 · O10–O11 2→1 · C2 unpaired e⁻ 1→0 · O11 unpaired e⁻ 0→1 · O10–O11 triplet→∅

4. **Radical 3-centre relay** · Form O11–H14 · C1 implicit H 2→1 · C1 unpaired e⁻ 0→1 · O11 unpaired e⁻ 1→0

### Declared endpoint

- chain · `[C&H1](-O)-O-[O&H1]`

## Computation

no new calculation

## First answer

The pathway was built and confirmed structurally by the engine. Four elementary steps were accepted, the chain target matched, and no steps were withdrawn or rejected.

**Confirmed pathway (numbered pool atoms)**

1. **Photoinitiation — O–O homolysis of t‑BuOOH**\
   O8–O9 bond order 1 → 0; O8 and O9 each gain one unpaired electron.\
   Products: t‑BuO• (O8 radical, mol_4) and HO• (O9–H12 radical).

2. **Hydrogen abstraction from the PEO α‑ether carbon**\
   HO• abstracts H13 from C2: C2–H13 breaks, O9–H13 forms. O9 becomes water (mol_7); C2 becomes the α‑ether carbon radical.

3. **O₂ trapping**\
   Triplet O₂ (O10–O11) adds to C2: C2–O10 forms and the unpaired electron is transferred to terminal O11.\
   Product: polymer peroxyl radical –CH(OO•)–O– (C2–O10–O11•).

4. **Hydroperoxide formation by chain transfer**\
   The peroxyl radical O11 abstracts H14 from neighboring backbone C1: C1–H14 breaks, O11–H14 forms.\
   Product: –CH(OOH)–O– on C2, with the new radical on C1.

**Endpoint verification**\
The required chain motif `[C&H1](-O)-O-[O&H1]` matched atoms **[2, 3, 10, 11]**: C2 has one H, is bonded to ether O3 and peroxide O10, and O10 is bonded to terminal O11–H14. The hydroperoxide remains on the PEO chain because C2 is part of the repeat unit (mol_9, open sites s1/s2 retained).

**Operation counts and checks**\
- Steps: 4\
- Expansions: 0\
- Supplies: 0\
- Withdrawals: 0\
- Rejected step checks: 0\
- `confirm_path`: confirmed, endpoint verified, all four steps linked to the product (product_steps [1,2,3,4]).\
- No unlinked cleavages or unlinked photon steps.

**What the engine did not verify**\
- Light accounting: one photon absorption was recorded as a hypothesis for step 1. Absorption and electronic evolution were not verified; the photon cap is null and recorded absorption is 1.\
- Radical-pair spin coupling, surface crossings, and excited-state accessibility were not tested.\
- No barriers, kinetics, or DFT were computed. The medium in this exploration was gas; practical PEO photo-oxidation is often condensed-phase, but the structural electron and atom bookkeeping is the same.\
- The engine checks bonds, electron bookkeeping, and declared targets, but does not exclude untested alternative pathways.\
- A t‑BuO• radical (mol_4) and a backbone C1 radical remain in the final pool; they are not part of the requested hydroperoxide endpoint.
