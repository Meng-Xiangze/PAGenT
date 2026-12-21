# Case 46

[All questions](../README.md) · [Operation record](record.json)

**reported** · declared target matched · 15 requests

## Original question

Isotactic polypropylene undergoes thermo-oxidative aging in air, in the dark. Propose a plausible elementary pathway that forms a tertiary hydroperoxide group (C–OOH) on a backbone carbon that bears a methyl group. The hydroperoxide must still be on the polypropylene chain at the end.

## Starting pool

Submitted SMILES · `[*:1][CH2:1][C@H:2]([CH3:3])[*:2].O=O`

Mapped structures in the initial material pool

`*[CH2:1][C@@H:2](*)[CH3:3]`

`[O:4]=[O:5]` · X3Sigma_g-

### Modelling assumptions

Isotactic polypropylene is represented by one regular stereochemically defined propylene repeat with open continuation sites and unspecified chain length.

Air supplies molecular oxygen, written as triplet O=O; no water is supplied unless separately stated.

The polymer is exposed to air in the dark, so photons are set to zero.

The site of oxidation is unspecified along the polymer, but the required hydroperoxide is a chain-bound tertiary C-OOH on a backbone carbon bearing a methyl group.

## Retained pathway

![Retained steps](path.svg)

Each row shows the participating species. The engine checked these edits against the material pool. It did not establish kinetics, chemical preference or agreement with the original question.

1. **Radical 3-centre relay** · O4–O5 2→1 · Form O4–H6 · C2 implicit H 1→0 · C2 unpaired e⁻ 0→1 · O5 unpaired e⁻ 0→1 · O4–O5 triplet→∅

2. **Homolysis ↔ recombination** · Form C2–O7 · O7–O8 2→1 · C2 unpaired e⁻ 1→0 · O8 unpaired e⁻ 0→1 · O7–O8 triplet→∅

3. **Radical 3-centre relay** · Form O8–H12 · O8 unpaired e⁻ 1→0 · C10 implicit H 1→0 · C10 unpaired e⁻ 0→1

### Declared endpoint

- chain · `[C&H0&X4](-[C&H3])(-[C&H2])(-[C&H2])-[O&H0&X2]-[O&H1&X2]`

## Computation

no new calculation

## First answer

The proposed route was built and accepted on the numbered pool; `confirm_path` succeeded for path `6864fc983f56` with endpoint verified. Three elementary steps were committed, plus one chain expansion and one additional O₂ supply.

## Accepted pathway

**Step 1 — initiation by O₂ H-abstraction from the tertiary backbone C–H**

Triplet O₂ (O4–O5) abstracts the tertiary backbone hydrogen H6 from C2, which bears the methyl group C3:

- C2–H6 breaks; O4–H6 forms.
- O4–O5 falls from a double bond to a single bond, leaving one unpaired electron on O5.
- Products: a chain-bound tertiary alkyl radical at C2 and HOO• (mol_4), which remains in the pool.

This is a plausible slow thermal initiation route in air. Its barrier is not calculated here and is expected to be high; in real aging, pre-existing hydroperoxide impurities or other radical sources can dominate initiation.

**Step 2 — O₂ capture by the tertiary chain radical**

A second triplet O₂ (O7–O8) recombines with the C2 radical:

- C2–O7 forms.
- O7–O8 becomes a single bond, with the remaining unpaired electron on O8.
- Product: the chain-bound tertiary peroxyl radical, PP–C2(Me)–OO•.

Alkyl radical capture of O₂ is generally fast and essentially barrierless.

**Step 3 — intramolecular 1,6-H transfer from the next propylene repeat**

The chain was expanded at continuation site s2 to expose the neighboring repeat. The peroxyl radical O8 abstracts the tertiary hydrogen H12 from C10 of that adjacent repeat:

- C10–H12 breaks; O8–H12 forms.
- O8 is quenched and C10 becomes a tertiary chain radical.
- Product: the required tertiary hydroperoxide on the original backbone carbon, C2–OOH, while the hydroperoxide remains covalently attached to the polypropylene chain.

The verified endpoint atoms are C1, C2, C3, O7, O8 and C11: C2 is four-coordinate with no H, bonded to methyl C3, backbone CH₂ groups C1 and C11, and –O7–O8H. The C10 radical is on the neighboring repeat and can continue the autoxidation chain.

## Bookkeeping and qualifications

- Operations: 3 committed steps, 1 expansion, 1 added O₂ supply, 1 withdrawal, 0 rejected elementary-step checks. The first attempted step 3 was deliberately **withdrawn** before replacement: it abstracted H from adjacent C1 and therefore did not match the recorded endpoint; that was a withdrawal, not an engine rejection of the chemistry. The earlier `confirm_path` attempt was rejected with `endpoint_not_met` on that withdrawn route, then the path was corrected and confirmed.
- The leftover HOO• from initiation and the C10 chain radical remain in the final pool as radical species.
- Unresolved or unverified points: no DFT barriers or transition-state calculations were run; the direct O₂ initiation barrier is uncertain; radical-pair spin coupling after HOO• formation is not assigned by the engine; the step-3 geometric sample was unavailable because stereochemical capping removed a declared relation; and crystalline-chain packing/conformational access was not modeled.
