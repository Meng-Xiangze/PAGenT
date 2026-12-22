# 35 · PVC elimination in aqueous base

[All cases](../README.md)  ·  [Operation record](record.json)  ·  [← 34](../34/README.md)  ·  [36 →](../36/README.md)

**Answered** · declared target matched · 10 requests

## Original question

Consider poly(vinyl chloride) (PVC) in contact with moist, alkaline water in the dark, without added oxidants or light. Water and hydroxide are in unlimited supply. Propose a plausible elementary pathway that leaves a C=C bond on the polymer backbone.

## Retained pathway

![Retained events in sequence](path.svg)

Brackets with ‡ show proposed bond changes. Electronic labels describe the proposed states.

## First answer

The endpoint is confirmed (path `2b2c7e4db519`, endpoint_verified = true). The engine traced a two-step, closed-shell, base-promoted elimination (an E1cb-like route) on numbered atoms.

**What was actually changed**

- **Step 1 — deprotonation (polar 3-centre relay).** Hydroxide O4 (atom 4, charge −1) abstracts one β-hydrogen from backbone carbon C1. The transferred hydrogen is tracked as atom 9. Bond changes: C1–H(9) 1→0, O4–H(9) 0→1. Charge changes: O4 −1→0 (becomes water, together with its original H6), C1 0→−1 (a backbone carbanion). This is the accepted step 1, and the resulting carbanion has one remaining hydrogen on C1.
- **Step 2 — chloride elimination (polar 3-centre relay).** The C1 lone pair supplies the π bond: C1–C2 1→2, while C2–Cl3 1→0. Charge changes: C1 −1→0, Cl3 0→−1 (chloride ion). This is the accepted step 2; the cleavage is intramolecular (one molecule → two), and the remaining backbone fragment carries open sites s1 on C1 and s2 on C2.

**How this satisfies the request**

- The required bond loss is matched: the C2–Cl3 bond is broken (cleaved pattern index 1, step 2).
- The required backbone unsaturation is matched: the C1=C2 double bond with one hydrogen on each carbon (chain pattern index 1, step 2).
- Both required motifs are linked to product steps 1 and 2 through the shared edited atoms, and both steps are non-photochemical with max_photons = 0 and no O₂ or radical involvement — consistent with dark, oxidant-free, moist alkaline conditions.

**Operation counts and recorded events**

- Accepted steps: 2. Chain expansions: 0. Pool supplementations: 0.
- One withdrawal: an initial proposal that would have moved hydroxide's own hydrogen onto C1 was withdrawn before commit and is not part of the pathway.
- One rejected check: a direction-ambiguous repeat of step 2 was rejected as ambiguous; it was resolved by specifying direction = forward. Rejection and withdrawal are tool-level events, not chemical steps.
- No unlinked cleavages or unlinked photon steps.

**What the engine did not establish**

- No barrier or rate was computed; the engine verifies bonds, electron and charge bookkeeping, and declared targets only. The carbanion intermediate's lifetime/stabilization in water and the relative preference versus a concerted E2 pathway remain unverified.
- The endpoint check covers the declared structures only. Water/hydroxide were treated as unlimited supplies; chloride is left as the counter-ion, with no named co-product besides the polymer-bound C=C.
- I did not claim any untested alternative was excluded.

<details>
<summary>Starting pool, declared endpoint and event ledger</summary>

### Starting pool

Submitted SMILES · `[*:1][CH2:1][CH:2]([Cl:3])[*:2].[OH-:4].[OH2:5]`

Mapped structures in the initial material pool

`*[CH2:1][CH:2](*)[Cl:3]`

`[O-:4][H:6]`

`[O:5]([H:7])[H:8]`

### Modelling assumptions

PVC is represented as a regular linear head-to-tail chain with the repeat unit -CH2-CH(Cl)-.

The medium is explicitly aqueous and alkaline; water and hydroxide are treated as unlimited unreacted supplies.

The dark and oxidant-free conditions mean the requested unsaturation is formed by a non-photochemical, non-oxidative base-promoted elimination rather than radical or oxygen chemistry.

Hydroxide is the base that removes a beta proton and chloride leaves as a byproduct; no additional named product is required except the polymer-bound C=C.

### Declared endpoint

- cleaved · `[C&H2:1]-[C&H1:2]-[Cl:3]`
- chain · `[C&H1:1]=[C&H1:2]`

### Event ledger

1. **Closed-shell 3-centre relay** · Form O4–H9 · C1 implicit H 2→1 · C1 charge 0→-1 · O4 charge -1→0
2. **Closed-shell 3-centre relay** · C1–C2 1→2 · Break C2–Cl3 · C1 charge -1→0 · Cl3 charge 0→-1

</details>
