# 44 · PE thermal oxidation to a hydroperoxide

[All cases](../README.md)  ·  [Operation record](record.json)  ·  [← 43](../43/README.md)  ·  [45 →](../45/README.md)

**Answered** · declared target matched · 10 requests

## Original question

Consider polyethylene (PE) heated in air without irradiation. Propose a plausible sequence of elementary reactions that forms a hydroperoxide group (–OOH) on the polymer.

## Retained pathway

![Retained events in sequence](path.svg)

Brackets with ‡ show proposed bond changes. Electronic labels describe the proposed states.

## First answer

The route is confirmed: three accepted elementary steps, one additional O₂ supply, endpoint chain matched at atoms 1–6–7.

## What the engine verified (atom-by-atom)

Pool: a –CH₂(1)–CH₂(2)– chain window plus triplet O₂ (O3–O4, •O–O•).

1. **Initiation — H abstraction by O₂** (radical 3‑centre relay, O3 / H5@C1 / C1): C1–H 1→0, O3–H formed, O3–O4 order 2→1, unpaired electron moves to C1. Pool now holds a **polymer alkyl radical C1•** and **HOO•** (radical on O4).
2. **O₂ capture** (homolysis/recombination run in reverse, C1 + O6): C1–O6 bond formed, O6–O7 order 2→1, the surviving unpaired electron sits on O7 → **polymer peroxyl radical –CH(OO•)–** (needed a fresh O₂ molecule from air, added as mol_5, atoms 6,7).
3. **H transfer to the peroxyl** (3‑centre relay, O7 / H8@C2 / C2): O7–H8 formed, C2–H 1→0, unpaired electron moves to C2 → **polymer hydroperoxide** –CH(OOH)– on C1 (atoms 1–6–7 with the O–H on atom 8) **plus a new secondary chain radical at C2**, which re-enters step 2, so this is the self-sustaining propagation loop of autoxidation.

Endpoint `[C&H1]-[O&H0]-[O&H1]` matched on atoms 1, 6, 7; all three steps feed the product; no cleavages or photon steps (consistent with max_photons = 0, i.e. no irradiation).

## What remains uncertain (not checked by the engine)

- **The initiation step is the weak point.** The engine checked stoichiometry, bonds and unpaired-electron bookkeeping, not energetics. Abstracting a secondary C–H by ground-state triplet O₂ is strongly endothermic (HOO–H ≈ 88 vs secondary C–H ≈ 98 kcal/mol) and also raises a triplet/singlet-pair question that the engine left unassigned ("spin coupling unassigned"). In real heated PE the initiating radical comes from defects, impurities or from thermal O–O homolysis of hydroperoxide already formed (precedent R1: ROOH → RO• + HO•), which then branches. I used O₂ as the radical source only because the pool contained no other one.
- **Geometry, not a barrier.** The intramolecular O7···C2 distance was ~3.5 Å in the sampled conformer. A 5-membered arrangement is plausible, but precedent A1 shows intrachain peroxyl H-shifts in crystalline alkylperoxyl can be computed with high barriers; an *intermolecular* abstraction from a neighbouring chain gives the same ROOH + R′• and is the usual solid-state picture. No DFT was run, so neither route's barrier is established.
- The **HOO• byproduct (mol_4)** is left in the pool as a persistent radical; it would itself abstract chain H (giving H₂O₂ and another R•) or recombine. I did not trace its fate, nor termination steps.
- The peroxyl capture step rests on precedent (A4, A6) that R• + O₂ → ROO• is barrierless; that is analogy, not a calculation for this chain.

<details>
<summary>Starting pool, declared endpoint and event ledger</summary>

### Starting pool

Submitted SMILES · `[*:1]CC[*:2].O=O`

Mapped structures in the initial material pool

`*[CH2:1][CH2:2]*`

`[O:3]=[O:4]` · X3Sigma_g-

### Modelling assumptions

Polyethylene is represented as a regular linear -CH2-CH2- chain.

Air is represented by triplet molecular oxygen O=O; illumination and irradiation are absent.

The hydroperoxide is assumed to form at a secondary polymer carbon.

### Declared endpoint

- chain · `[C&H1]-[O&H0]-[O&H1]`

### Event ledger

1. **Radical 3-centre relay** · O3–O4 2→1 · Form O3–H5 · C1 implicit H 2→1 · C1 unpaired e⁻ 0→1 · O4 unpaired e⁻ 0→1 · O3–O4 triplet→∅
2. **Homolysis ↔ recombination** · Form C1–O6 · O6–O7 2→1 · C1 unpaired e⁻ 1→0 · O7 unpaired e⁻ 0→1 · O6–O7 triplet→∅
3. **Radical 3-centre relay** · Form O7–H8 · C2 implicit H 2→1 · C2 unpaired e⁻ 0→1 · O7 unpaired e⁻ 1→0

</details>
