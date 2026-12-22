# 75 · Hydroxyl radical attack on PVC

[All cases](../README.md)  ·  [Operation record](record.json)  ·  [← 74](../74/README.md)  ·  [76 →](../76/README.md)

**Answered** · declared target matched · 10 requests

## Original question

Poly(vinyl chloride) (PVC), repeating unit –CH2–CHCl–, is exposed to hydroxyl radicals (HO•) in air. The hydroxyl radicals are in unlimited supply. Propose a plausible elementary pathway, initiated by HO•, that forms a hydroperoxide group (C–OOH) on the PVC backbone. The hydroperoxide must still be on the polymer chain at the end.

## Retained pathway

![Retained events in sequence](path.svg)

Brackets with ‡ show proposed bond changes. Electronic labels describe the proposed states.

## First answer

The mechanism is confirmed (path e18be7e04df7: 3 committed elementary steps, 1 chain expansion, 0 withdrawals, 0 rejected step checks; endpoint_verified = true, chain motif matched on atoms 1, 2, 5, 6, 9).

## Supported pathway (gas phase, triplet O₂)

**Step 1 — Initiation: HO• abstracts a backbone hydrogen**
- HO• (O4, with its own H7) removes a hydrogen (H11) from the CH₂ carbon C1 of a PVC repeat unit.
- Edits: C1–H11 breaks (1→0); O4–H11 forms (0→1); the O4 unpaired electron is quenched and C1 becomes a radical.
- Products: water (O4H7H11, mol_5) + a secondary backbone macroradical at C1. Net release: water; the chain stays intact.

**Step 2 — O₂ capture: formation of the chain-bound peroxyl radical**
- Triplet O₂ (O5–O6) adds to the backbone radical C1.
- Edits: C1–O5 forms (0→1); the O2 π bond is reduced (2→1); the C1 radical is paired, leaving one unpaired electron on the terminal O6.
- Product: a single molecule carrying –CH(OO•)– on the backbone, i.e. the polymer peroxyl radical. This matches the precedent that alkyl radical + O₂ association is barrierless (A4).

**Step 3 — Propagation: intramolecular H abstraction giving the hydroperoxide**
- The peroxyl O6• abstracts a hydrogen (H12) from the γ-CH₂ carbon C10 (two C–C bonds from C1 along the chain, via C9), through a six-membered arrangement O5–O6···H–C10–C9–C1. Sampled heavy-atom O6···C10 distances of 3.1–4.2 Å (min/median) show conformers can bring the donor and acceptor together; this is a geometric check only, not a barrier.
- Edits: C10–H12 breaks (1→0); O6–H12 forms (0→1); O6 radical quenched, C10 becomes a radical.
- Product: the backbone now bears a genuine hydroperoxide, C1–O5–O6–H12, and the transferred radical sits on the same chain at C10. Net: the OOH group is on the polymer, none of the chain bonds were cleaved.

## What the verified edits show
- The hydroperoxide C–O bond is the C1–O5 bond created in step 2; the O–O bond is the original O2 bond (order 1 in the pool view, from triplet O₂); the O–H bond is O6–H12 from step 3.
- Charge stayed 0 throughout; radical count went 1 (HO•) → 1 (chain radical + water) → 1 (peroxyl) → 1 (chain radical + ROOH). No ions or proton relays were needed in this gas-phase route.
- The endpoint "C(-C)(-C)-O-O-H" was matched on the expanded chain after expand_chain at site s1 supplied the second backbone carbon neighbour (C9) of C1.

## Limitations / what the engine did not verify
- The engine checked bonds, atom/charge balance, spin bookkeeping and the declared endpoint; it did **not** compute barriers. Step 3's intramolecular six-membered H transfer is proposed on standard peroxyl-propagation analogy, and no barrier or rate was calculated here.
- The abstraction site (CH₂ rather than CHCl) was a choice; the α-chloro methine C–H would be an alternative initiation site not examined in this path.
- The site C10 radical left at the end is a real product of this step (as in autoxidation propagation); it could be quenched or propagate with the unlimited HO•/O₂ supply, but that was not part of the specified endpoint.
- Chain ends are represented by open continuation sites, and only one neighbouring repeat unit was materialised; results refer to these declared structures only.

<details>
<summary>Starting pool, declared endpoint and event ledger</summary>

### Starting pool

Submitted SMILES · `[*:1]CC(Cl)[*:2].[OH].O=O`

Mapped structures in the initial material pool

`*[CH2:1][CH:2](*)[Cl:3]`

`[O:4][H:7]`

`[O:5]=[O:6]` · X3Sigma_g-

### Modelling assumptions

PVC is modeled as a regular linear chain of -CH2-CHCl- repeats with unspecified continuation at both ends.

Air is modeled as triplet dioxygen O=O.

Hydroxyl radicals are represented as neutral HO radicals [OH] and are available in unlimited supply.

The hydroperoxide may be installed at any reactive backbone C-H site on PVC; the location is not specified.

### Declared endpoint

- chain · `C(-C)(-C)-[O&X2]-[O&X2&H1]`

### Event ledger

1. **Radical 3-centre relay** · Form O4–H11 · C1 implicit H 2→1 · C1 unpaired e⁻ 0→1 · O4 unpaired e⁻ 1→0
2. **Homolysis ↔ recombination** · Form C1–O5 · O5–O6 2→1 · C1 unpaired e⁻ 1→0 · O6 unpaired e⁻ 0→1 · O5–O6 triplet→∅
3. **Radical 3-centre relay** · Form O6–H12 · O6 unpaired e⁻ 1→0 · C10 implicit H 2→1 · C10 unpaired e⁻ 0→1

</details>
