# Case 48

[All questions](../README.md) · [Operation record](record.json)

**reported** · declared target matched · 9 requests

## Original question

Poly(ethylene oxide), with the repeating unit –CH2CH2–O–, undergoes thermo-oxidative aging in air, in the dark. Propose a plausible elementary pathway that forms a hydroperoxide group (C–OOH) on a CH2 carbon next to an ether oxygen. The hydroperoxide must still be on the poly(ethylene oxide) chain at the end.

## Starting pool

Submitted SMILES · `[*:1][CH2:1][CH2:2][O:3][*:2].O=O`

Mapped structures in the initial material pool

`*[CH2:1][CH2:2][O:3]*`

`[O:4]=[O:5]` · X3Sigma_g-

### Modelling assumptions

Air is represented by O2 as the only oxidative supply.

Dark means no photochemical excitation.

The polymer is a regular linear poly(ethylene oxide) chain with unspecified end groups; the repeat is CH2CH2O.

The hydroperoxide may form at any interior CH2 carbon adjacent to an ether oxygen, with the chain remaining intact.

Thermo-oxidative aging supplies thermal activation but no additional reagents unless introduced from air.

## Retained pathway

![Retained steps](path.svg)

Each row shows the participating species. The engine checked these edits against the material pool. It did not establish kinetics, chemical preference or agreement with the original question.

1. **Radical 3-centre relay** · O4–O5 2→1 · Form O4–H6 · C2 implicit H 2→1 · C2 unpaired e⁻ 0→1 · O5 unpaired e⁻ 0→1 · O4–O5 triplet→∅

2. **Homolysis ↔ recombination** · Form C2–O5 · C2 unpaired e⁻ 1→0 · O5 unpaired e⁻ 1→0

### Declared endpoint

- chain · `[O;X2;H0][C;X4;H1]([O;H0][O;H1])[C;X4;H2]`

## Computation

no new calculation

## First answer

The pathway is confirmed. Two elementary steps, both verified by the engine, give the chain-bound hydroperoxide.

**What was executed**

Pool at start: one PEO window –CH₂(1)–CH₂(2)–O(3)– (open sites s1 on C1, s2 on O3) plus triplet O₂ (O4–O5).

1. **Step 1 – α-C–H abstraction by ³O₂ (radical 3-centre relay).** Roles: a = O4, b = H@2 (H6), c = C2.
 - Bond changes: C2–H6 1→0; O4–H6 0→1; O4–O5 2→1.
 - Result: chain α-oxy radical (C2 now carries 1 H and one unpaired electron) + hydroperoxyl radical H–O4–O5•.
 - No rearrangement was needed: the two unpaired electrons sit on two different molecules, so there is no adjacent spin pair to convert into a π bond.

2. **Step 2 – radical recombination (reverse of homolysis).** Roles: a = C2, b = O5.
 - Bond change: C2–O5 0→1, both unpaired electrons paired.
 - Result: a single closed-shell molecule –CH₂(1)–CH(2)(–O5–O4–H6)–O3–, i.e. C–OOH on the carbon that is bonded to the ether oxygen O3. No rearrangement needed; the rule itself pairs the electrons.

**Endpoint check (path 736e0d8f8507, confirmed):** the chain pattern O–CH(OOH)–CH₂ matched on atoms 1–5; operations: 2 steps, 0 expansions, 0 supplies, 0 withdrawals. Element counts (C 2, H 4, O 3) and charge are unchanged across both steps, and both open sites s1 and s2 survive, so the hydroperoxide is on the intact PEO chain. Conditions were dark / gas; no photon was used.

**What the engine verified vs. what it did not**

- Verified: bond orders and unpaired-electron bookkeeping, atom and charge balance, the triplet term of the starting O₂, connectivity, and the declared endpoint.
- Not verified: energies or barriers. The initiating H-atom transfer from a secondary α-oxy C–H to ³O₂ is spin-allowed on the triplet surface but endothermic (HOO–H is weaker than the C–H), so it is a slow thermal channel; no barrier was calculated here, and the card values for a different system (C₂H₅• + HOO•) were not transferred. The radical–radical combination in step 2 is the standard exothermic pairing, but I did not compute it.
- Radical-pair spin/cage fate is unassigned by the engine; the route assumes the two geminate radicals C2• and HOO• combine rather than the HOO• escaping to abstract another H.
- I did not test the alternative propagation route (R• + O₂ → ROO•, then ROO• + RH → ROOH + R•), which needs a second O₂ and a second chain; its exclusion is not claimed.
