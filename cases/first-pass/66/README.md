# Case 66

[All questions](../README.md) · [Operation record](record.json)

**reported** · declared target matched · 11 requests

## Original question

Polyisoprene, repeating unit –CH2–C(CH3)=CH–CH2–, undergoes photo-oxidation under UV light in air. A hydroperoxide group is already present on the chain as the starting point for the photochemistry. Propose a plausible elementary pathway that forms an allylic hydroperoxide group (C–OOH) on the polyisoprene chain. The hydroperoxide must still be on the chain at the end.

## Starting pool

Submitted SMILES · `[*][CH2:1][C:2]([CH3:3])=[CH:4][CH:5]([O:6][OH:7])[CH2:8][C:9]([CH3:10])=[CH:11][CH2:12][*].[O:13]=[O:14]`

Mapped structures in the initial material pool

`*[CH2:1][C:2]([CH3:3])=[CH:4][CH:5]([O:6][O:7][H:15])[CH2:8][C:9]([CH3:10])=[CH:11][CH2:12]*`

`[O:13]=[O:14]` · X3Sigma_g-

### Modelling assumptions

The two CH2 continuations marked * are open polymer continuations, not end groups.

The pre-existing hydroperoxide is placed at a representative allylic backbone CH of the first isoprene unit; its exact placement was not specified.

A two-isoprene-unit window is sufficient to show a neighboring allylic site for hydroperoxide relocation.

Air is represented only by triplet O2; no water or other component is included because none was stated.

UV light is treated as continuous illumination with no stated photon dose.

A radical chain mechanism initiated by O–O photolysis is assumed; no other catalyst is supplied.

## Retained pathway

![Retained steps](path.svg)

Each row shows the participating species. The engine checked these edits against the material pool. It did not establish kinetics, chemical preference or agreement with the original question.

1. **Homolysis ↔ recombination** · Break O6–O7 · O6 unpaired e⁻ 0→1 · O7 unpaired e⁻ 0→1

2. **Radical 3-centre relay** · Form O7–H16 · O7 unpaired e⁻ 1→0 · C8 implicit H 2→1 · C8 unpaired e⁻ 0→1

3. **Homolysis ↔ recombination** · Form C8–O13 · O13–O14 2→1 · C8 unpaired e⁻ 1→0 · O14 unpaired e⁻ 0→1 · O13–O14 triplet→∅

4. **Radical 3-centre relay** · C5–O6 1→2 · Form O14–H17 · C5 implicit H 1→0 · O6 unpaired e⁻ 1→0 · O14 unpaired e⁻ 1→0

### Declared endpoint

- chain · `[C][CH1]([O][OH])[C]([CH3])=[CH][CH2]`

## Computation

no new calculation

## First answer

The engine confirmed a four-step connectivity pathway (path `0b57978dcc23`, `endpoint_verified: true`). It uses the pre-existing hydroperoxide only as the photochemical radical source; the hydroperoxide present at the end is the newly formed allylic C–OOH at C8, still attached to the polymer chain.

**Mechanism as verified**

1. **O–O photolysis.** One photon is recorded for homolysis of O6–O7 of the starting hydroperoxide. The engine returns the alkoxy radical at O6 (an O-centered radical on C5) and the hydroxyl radical •O7H. The photon count is recorded as 1, not verified as an absorption.

2. **Allylic H abstraction by •OH.** O7–H• (O7 with H15) abstracts one allylic H from C8 (H16). The engine forms O7–H16, giving water (mol_6, H2O), and leaves the unpaired electron on C8. The allylic radical is at the CH2 that lies next to the second isoprene double bond.

3. **O2 capture.** C8• adds one oxygen of triplet O2 (O13–O14). The engine forms C8–O13 and leaves the terminal radical on O14, i.e. the chain-bound peroxyl radical C8–O13–O14•.

4. **Hydroperoxide formation plus ketone collapse.** The terminal peroxyl oxygen O14 abstracts H17 from C5, forming O14–H17 and therefore the hydroperoxide C8–O13–O14–H. In the same accepted step, the two adjacent radicals left on C5 and O6 pair: C5–O6 is raised from bond order 1 to 2. That converts the former hydroperoxide-bearing carbon C5 into a backbone ketone carbonyl (C5=O6) and quenches both radicals. The engine describes this step as an open-chain 4-center TS (O14, C5, O6, H17): C5–H breaks, O14–H forms, and C5=O6 forms.

**Final connectivity checked**

The endpoint check matched the chain path with atoms:

`5 – 8 – 9 – 10 – 11 – 12 – 13 – 14`

This is:

- C5 = carbonyl carbon, the preceding `[C]`;
- C8 = CH bearing the hydroperoxide, i.e. `[CH1]([O][OH])`;
- C9 = C(CH3) with methyl C10;
- C11 = CH, double-bonded to C9;
- C12 = CH2;
- O13–O14–H17 = the C8-bound hydroperoxide.

Thus the final chain contains the allylic motif

`–C(=O)–CH(OOH)–C(CH3)=CH–CH2–`

and the new hydroperoxide remains covalently on the chain. The starting hydroperoxide group is consumed in this route and becomes the C5 carbonyl; the hydroperoxide present at the end is the newly formed C8–OOH.

**Operation record**

- Accepted elementary steps: 4
- Chain expansions: 0
- Additional supplies: 0
- Withdrawals: 0
- Rejected step checks: 0
- The one photon absorption is recorded, but `absorption_verified` and `electronic_evolution_verified` are both false in the confirmation record.
- No barrier, excited-state accessibility, radical-pair spin, or surface-crossing calculation was performed. The engine checked bonds, electron bookkeeping, and the declared endpoint; it did not exclude other possible allylic oxidation routes.
