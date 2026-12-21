# Case 15

[All questions](../README.md) · [Operation record](record.json)

**reported** · declared target matched · 9 requests

## Original question

A cellulose chain composed of β-1,4-linked glucopyranosyl units, each bearing hydroxyl groups at C2, C3 and C6, undergoes inert thermal pyrolysis under nitrogen, with no O2 and no irradiation. Propose a plausible elementary pathway that thermally eliminates water from a glucose unit, losing the C6 hydroxyl and forming a carbon–carbon double bond between C5 and C6. Water must be released as a product, and the double bond must remain on the polymer.

## Starting pool

Submitted SMILES · `OC[C@H]1O[C@@H](O*)[C@H](O)[C@@H](O)[C@@H]1*`

Mapped structures in the initial material pool

`*[O:6][C@@H:5]1[O:4][C@H:3]([CH2:2][O:1][H:12])[C@@H:11](*)[C@H:9]([O:10][H:14])[C@H:7]1[O:8][H:13]`

### Modelling assumptions

The polymer is represented by one complete β-1,4-D-glucopyranosyl repeat with open continuation ports at the glycosidic oxygen and C4.

The thermal step is treated as an elementary, non-oxidative dehydration of one anhydroglucose unit under inert nitrogen.

Water is formed from the C6 hydroxyl oxygen and its hydrogen together with the hydrogen on C5; the organic polymer loses no carbon atoms.

No stereochemical inversion at C2, C3, or C4 is implied; only the C5=C6 alkene forms on the polymer.

## Retained pathway

![Retained steps](path.svg)

Each row shows the participating species. The engine checked these edits against the material pool. It did not establish kinetics, chemical preference or agreement with the original question.

1. **Homolysis ↔ recombination** · Break O1–C2 · O1 unpaired e⁻ 0→1 · C2 unpaired e⁻ 0→1

2. **Radical 3-centre relay** · Form O1–H15 · O1 unpaired e⁻ 1→0 · C3 implicit H 1→0 · C3 unpaired e⁻ 0→1

3. **Homolysis ↔ recombination** · C2–C3 1→2 · C2 unpaired e⁻ 1→0 · C3 unpaired e⁻ 1→0

### Declared endpoint

- cleaved · `[CH2:1][OH:2]`
- chain · `[C&H0](=[C&H2])-O`
- free · `[OH2]`

## Computation

no new calculation

## First answer

A plausible three-step radical dehydration pathway was verified in the material pool. It uses only the C6 hydroxyl and the C5 hydrogen of one glucopyranosyl unit; no external reagent, O₂, or photon is involved.

## Verified elementary steps

1. **C6–O homolysis** — `primitive.homolysis_recombination`, forward\
   - Atom numbers: C6 = atom 2, hydroxyl oxygen = atom 1.\
   - The C6–O1 single bond is broken: order 1 → 0.\
   - O1 and C2 each acquire one unpaired electron.\
   - Products: a polymer-bound C6 radical at atom 2 and a hydroxyl radical O1–H12.

2. **C5–H abstraction by the hydroxyl radical** — `primitive.radical_3center_relay`, forward\
   - Roles: O1 radical (a), C5 hydrogen H15 (b = H@3), C5 atom 3 (c).\
   - O1–H15 is formed; C3–H15 is broken.\
   - The unpaired electron moves from O1 to C3.\
   - O1 now has H12 and H15, giving a separate neutral water molecule; the polymer bears a C5 radical at atom 3.

3. **C5/C6 radical recombination to the alkene** — `primitive.homolysis_recombination`, reverse\
   - Roles: C5 = atom 3, C6 = atom 2.\
   - The existing C2–C3 single bond is raised from order 1 to order 2, forming the C5=C6 π bond.\
   - Both radical counts return to zero.

## Net result

- The C6 hydroxyl is lost: the O1–C2 bond is absent.
- Water is released as a separate molecule: O1 with H12 and the transferred C5 hydrogen H15.
- The polymer retains a C5=C6 double bond: atom 2 is CH₂ and atom 3 is the H-free C5 carbon bonded to ring oxygen O4. The confirm check matched the chain unit C6=C5–O4 through atoms 2, 3, and 4.
- The glycosidic open sites s1 (O6) and s2 (C11) and the six-membered glucopyranosyl ring remain intact.

`confirm_path` succeeded with `endpoint_verified: true`, all three endpoint checks matched, and no unlinked cleavage was reported. Operations: 3 accepted elementary steps, 0 expansions, 0 supplements, 0 withdrawals, 0 rejected step checks. No step was withdrawn or rejected.

## Limits of what was verified

The engine checked connectivity, bond-order changes, electron bookkeeping, and the declared endpoints; it did not calculate a barrier or establish kinetics. In particular:

- The initial C6–O homolysis is a high-energy thermal radical initiation; its actual barrier was not computed.
- The hydroxyl-radical abstraction assumes the radical pair remains caged sufficiently to attack the same C5 position in the melt/solid, which is plausible but unproven.
- Radical-pair spin coupling was recorded as unassigned.
- A concerted or ionic alternative was not tested and is not excluded by the engine.
