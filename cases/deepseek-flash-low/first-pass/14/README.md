# 14 · PVA dehydration

[All cases](../README.md)  ·  [Operation record](record.json)  ·  [← 13](../13/README.md)  ·  [15 →](../15/README.md)

**Answered** · declared target matched · 7 requests

## Original question

Poly(vinyl alcohol) is heated in the dark without oxygen. Propose a plausible elementary pathway that eliminates a water molecule from the backbone and leaves a carbon–carbon double bond in the main chain. Free water must be present at the end.

## Retained pathway

![Retained events in sequence](path.svg)

Brackets with ‡ show proposed bond changes. Electronic labels describe the proposed states.

## First answer

**Pathway confirmed** (`path_id: ecbdd5fe7a5f`, 1 elementary step, 0 expansions, 0 supplies, 0 withdrawals, no rejected checks).

**Starting pool (PVA repeat window):** `[*:1]CC(O)[*:2]` → C1 (CH₂, open site s1) – C2 (CH, bears O3–H4, open site s2). Only one repeat unit was needed because the elimination is intra-unit; no inter-unit bond and no chain expansion were required.

**The elementary step — concerted four-centre (E2-like) elimination**, verified by `check_steps`/`commit_step` as `primitive.cyclic_4center`, roles v1 = H@1, v2 = O3, v3 = C2, v4 = C1:

- O3···H(on C1) bond **formed** (order 0 → 1), so the hydroxyl oxygen becomes H₂O.
- C2–O3 bond **broken** (1 → 0): the water leaves the backbone.
- C1–C2 bond **order raised** 1 → 2: a main-chain C=C is created.
- C1–H **broken**: C1 goes from CH₂ to CH.

Order of events in the ring: form O3–H, break O–C2, raise C1–C2 to a double bond, break C1–H — two σ broken, one σ plus one π formed. Net bookkeeping: no radicals, no formal charge, no photon (max_photons = 0 respected), element counts preserved (C₂H₄O before and after), one molecule became two.

**Products in the pool:** mol_2 = `[*:1]C=C[*:2]` (atoms 1,2 both CH, one double bond, chain retained through s1 and s2), and mol_3 = free water O3(H4)(H5), where H5 is the hydrogen transferred from C1.

**Endpoint checks (all matched):**
- *cleaved* "[C;H1:1]-[OH:2]" — the C2–O3 bond is gone (atoms 2,3).
- *chain* "[C&H1]=[C&H1]" — double bond between atoms 1 and 2 in the backbone.
- *free* "O" — water produced net (0 → 1 molecule, atom 3).

**Why this choice under the stated conditions:** the medium is not specified, so the neutral concerted route is preferred over anything needing separated ions; the alternative of a base-assisted stepwise elimination (carbanion/oxonium) would require charge separation with no stated stabilisation, and the medium cues suggest a six-centre relay only when a regenerating donor/acceptor like water or acid is explicitly present. Being thermal and oxygen-free, no radical chain (ROO• chemistry, O₂ capture) or photoexcitation is invoked.

**What the engine did not check:** the barriers and feasibility of this four-centre transition state were not calculated (no local DFT run here); the engine verified connectivity, electron bookkeeping, and the declared targets only. A 4-centre "tight" proton transfer is usually kinetically costly; in a real polymer, neighbouring hydroxyls or trace acid/base could open a lower-barrier relay, and that alternative was not tested or excluded. Whether the C=C is cis/trans, and whether further polyene formation follows, is not addressed.

<details>
<summary>Starting pool, declared endpoint and event ledger</summary>

### Starting pool

Submitted SMILES · `[*:1]CC(O)[*:2]`

Mapped structures in the initial material pool

`*[CH2:1][CH:2](*)[O:3][H:4]`

### Modelling assumptions

The polymer is represented by the regular head-to-tail poly(vinyl alcohol) repeat unit; end groups and tacticity are unspecified and not needed for a local backbone elimination.

Dark, oxygen-free heating is treated as thermal dehydration without photoexcitation or O2 participation.

The elimination site is unrestricted along the backbone, and the released water is free water.

### Declared endpoint

- cleaved · `[C;H1:1]-[OH:2]`
- chain · `[C&H1]=[C&H1]`
- free · `O`

### Event ledger

1. **4-centre cyclic concerted** · C1–C2 1→2 · Break C2–O3 · Form O3–H5 · C1 implicit H 2→1

</details>
