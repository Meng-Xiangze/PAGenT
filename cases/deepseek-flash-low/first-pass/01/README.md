# 01 · PE pyrolysis to a backbone alkene

[All cases](../README.md)  ·  [Operation record](record.json)  ·  [02 →](../02/README.md)

**Answered** · declared target matched · 11 requests

## Original question

Consider polyethylene (PE) undergoing thermal degradation in the dark without oxygen. Propose a plausible sequence of elementary reactions that forms a carbon–carbon double bond on the polymer backbone.

## Retained pathway

![Retained events in sequence](path.svg)

Brackets with ‡ show proposed bond changes. Electronic labels describe the proposed states.

## First answer

A plausible dark, oxygen-free thermal sequence is a radical dehydrogenation of two adjacent backbone carbons, giving an internal `–CH=CH–` unit and H₂.

**Verified sequence** (path `f29c9b593143`, confirmed):

1. **Thermal C–H homolysis.**\
   A backbone C–H bond on atom C1 cleaves, yielding a carbon radical at C1 and a hydrogen radical H7. This is a high-temperature initiation step; no photon is involved.

2. **Hydrogen-radical relay.**\
   H7 abstracts a hydrogen from adjacent backbone carbon C2. This breaks the C2–H bond, forms H7–H8, and leaves the second radical at C2. Thus two adjacent backbone radicals exist, and H₂ is released.

3. **Radical recombination to a π bond.**\
   The unpaired electrons on C1 and C2 pair while the existing C1–C2 σ bond remains. The C1–C2 bond order increases from 1 to 2, giving `C1(H)=C2(H)` on the backbone and closing the radical sequence.

**Checks:** `confirm_path` succeeded and matched `[C&H1]=[C&H1]` at atoms 1 and 2. Operations: 3 accepted steps, 2 chain expansions, 0 supplies, 0 withdrawals, and 0 rejected step checks. The polymer chain is retained; the only net released product is H₂. The pool records `max_photons = 0`.

**Limits:** This verifies connectivity, atom balance, and electron bookkeeping, not a calculated barrier or kinetics. The initial C–H homolysis is energetically demanding, and radical-pair spin/cage behavior was not evaluated. No conclusion is drawn about other possible routes such as C–C scission followed by β-scission or intermolecular disproportionation.

<details>
<summary>Starting pool, declared endpoint and event ledger</summary>

### Starting pool

Submitted SMILES · `[*:1]CC[*:2]`

Mapped structures in the initial material pool

`*[CH2:1][CH2:2]*`

### Modelling assumptions

Polyethylene is modeled as a regular linear saturated chain with repeat unit -CH2-CH2-.

No oxygen is present, and dark conditions exclude photoexcitation; thermal initiation and propagation are considered.

### Declared endpoint

- chain · `[C&H1]=[C&H1]`

### Event ledger

1. **Homolysis ↔ recombination** · C1 implicit H 2→1 · C1 unpaired e⁻ 0→1 · H7 unpaired e⁻ 0→1
2. **Radical 3-centre relay** · Form H7–H8 · C2 implicit H 2→1 · C2 unpaired e⁻ 0→1 · H7 unpaired e⁻ 1→0
3. **Homolysis ↔ recombination** · C1–C2 1→2 · C1 unpaired e⁻ 1→0 · C2 unpaired e⁻ 1→0

</details>
