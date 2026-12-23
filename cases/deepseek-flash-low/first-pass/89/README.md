# 89 · Photoexcitation and recovery of 2-hydroxybenzophenone

[All cases](../README.md)  ·  [Operation record](record.json)  ·  [← 88](../88/README.md)  ·  [90 →](../90/README.md)

**Answered** · declared target matched · 8 requests

## Original question

Polyethylene is present with 2-hydroxybenzophenone in unlimited supply, under UV light, under nitrogen, without oxygen. Propose a plausible elementary pathway in which 2-hydroxybenzophenone absorbs one photon and returns to the ground state, with no chemical change to the molecule itself and no chemical change to the polyethylene chain.

## Retained pathway

![Retained events in sequence](path.svg)

Brackets with ‡ show proposed bond changes. Electronic labels describe the proposed states.

## First answer

## Proposed pathway — a purely photophysical cycle

The engine confirmed the declared end point (`same: true`): 2‑hydroxybenzophenone absorbs exactly one photon and returns to its ground state, with the polyethylene unchanged.

**Starting pool (ground state).** 2‑Hydroxybenzophenone is present with the carbonyl C8=O9 (bond order 2) and the intramolecularly H‑bonded phenol O1–H18. Polyethylene is present only as an open two‑carbon repeat fragment (C16–C17) with two open sites.

**Step 1 — absorption (photo.absorb, sites 8, 9, n→π*).** One UV photon excites the carbonyl chromophore. The engine's bookkeeping lowers the C8=O9 bond order from 2 to 1 and puts one unpaired electron on C8 and one on O9 — a singlet excited state localized on the diaryl ketone. No σ bond is touched: element counts stay C₁₃H₁₀O₂, and no bond to the polyethylene is created. Photon count recorded = 1, matching the cap of 1.

**Step 2 — relaxation (photo.relax, same ordered pair 8, 9).** Internal conversion returns that excited state to the ground state: the unpaired electrons re-pair, C8=O9 returns to bond order 2, and the excited state is cleared. No new photon is absorbed, and no sigma connectivity, charge, or H count changes.

**Net result.** The only changes in the path are the transient C8=O9 bond order 2 → 1 → 2 and the transient unpaired-electron pair on atoms 8 and 9. Both are undone, so the sensitizer is restored atom-for-atom and the polyethylene chain never appears in any edit. This satisfies "no chemical change to the molecule itself and no chemical change to the polyethylene chain."

**Assumptions and what the engine did not check.**
- The engine verified bond/electron bookkeeping and the declared target only; its receipt flags `absorption_verified: false` and `electronic_evolution_verified: false`. The plausibility of UV absorption rests on the diaryl ketone chromophore of 2‑hydroxybenzophenone, not on a computed spectrum here.
- The chosen excitation is a minimal, localized n→π* on the carbonyl. 2‑Hydroxybenzophenone can also undergo excited-state intramolecular proton transfer; that is a real competing channel and is not excluded by this check, but it would involve a transient tautomer, which the request ("no chemical change") rules out as the pathway to report.
- Under N₂ with no O₂, no triplet-oxygen energy transfer or electron transfer is available, consistent with treating relaxation as simple internal conversion. Triplet pathways, ISC, and barriers were not examined.
- Polyethylene is treated as a saturated, inert –CH₂CH₂– chain; the path count is 2 steps, with no expansions, supplies, withdrawals, or rejected checks.

<details>
<summary>Starting pool, declared endpoint and event ledger</summary>

### Starting pool

Submitted SMILES · `Oc1ccccc1C(=O)c1ccccc1.[*:1]CC[*:2]`

Mapped structures in the initial material pool

`[O:1]([c:2]1[cH:3][cH:4][cH:5][cH:6][c:7]1[C:8](=[O:9])[c:10]1[cH:11][cH:12][cH:13][cH:14][cH:15]1)[H:18]`

`*[CH2:16][CH2:17]*`

### Modelling assumptions

2-Hydroxybenzophenone is supplied initially in its ground-state intramolecularly hydrogen-bonded enol form.

The UV event is absorption of one photon by 2-hydroxybenzophenone; the light is not a stoichiometric reagent.

The polyethylene is treated as a saturated linear -CH2CH2- chain and remains chemically inert throughout.

Nitrogen and the explicit absence of oxygen exclude oxidative or triplet-oxygen quenching pathways.

### Declared endpoint

- same · `True`

### Event ledger

1. **hν · Absorption · n→π*** · ground → S* · 8, 9
2. **Relaxation · n→π*** · S* → ground · 8, 9

</details>
