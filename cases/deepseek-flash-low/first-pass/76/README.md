# 76 · Hydroxyl radical attack on PMMA

[All cases](../README.md)  ·  [Operation record](record.json)  ·  [← 75](../75/README.md)  ·  [77 →](../77/README.md)

**Answered** · declared target matched · 10 requests

## Original question

Poly(methyl methacrylate) (PMMA), repeating unit –CH2–C(CH3)(COOCH3)–, is exposed to hydroxyl radicals (HO•) in air. The hydroxyl radicals are in unlimited supply. Propose a plausible elementary pathway, initiated by HO•, that forms a hydroperoxide group (C–OOH) on the PMMA chain. The hydroperoxide must still be on the chain at the end.

## Retained pathway

![Retained events in sequence](path.svg)

Brackets with ‡ show proposed bond changes. Electronic labels describe the proposed states.

## First answer

Confirmed pathway: **3 accepted elementary steps, 1 chain expansion, 0 supplement additions, 0 withdrawals, and 0 rejected step checks**. `confirm_path` verified the chain-bound hydroperoxide motif `[C&H1]-O-O-[#1]` through atoms **1–8–9**, leaving the hydroperoxide attached to the PMMA backbone.

### Verified atom-level mechanism

1. **HO• abstraction from the PMMA backbone**
   - HO• (O10) abstracts one hydrogen from the backbone CH₂ carbon **C1**.
   - O10–H forms; C1–H breaks.
   - Products: water (O10 with two H atoms, 11 and 12) and a chain-centered radical at **C1**.

2. **O₂ capture by the polymer radical**
   - Triplet O₂ adds at radical **C1**.
   - The C1–O8 bond forms and the O8=O9 double bond becomes O8–O9 single.
   - Product: a chain-bound peroxyl radical, **C1–O8–O9•**.

3. **H transfer to make the chain hydroperoxide**
   - O9• abstracts a hydrogen from the neighboring PMMA backbone CH₂ carbon **C19**, exposed by expanding the chain.
   - O9–H20 forms and C19–H breaks.
   - Product: **C1–O8–O9–H20**, i.e. a secondary backbone hydroperoxide, while a radical remains at the neighboring carbon C19.

Overall, HO• initiates by H abstraction; O₂ converts the resulting polymer radical into a peroxyl radical; peroxyl H abstraction then produces the chain-retained hydroperoxide. The confirmed endpoint is satisfied, and PMMA chain connectivity is retained.

### Unchecked or unresolved points

- The engine verified bond changes, electron bookkeeping, connectivity, and the declared endpoint; it did **not** establish activation barriers or kinetics.
- The H-donor in step 3 is the adjacent repeat unit on the expanded chain. In bulk PMMA, intermolecular H donation from another chain segment is also plausible but was not separately tested here.
- The remaining C19 polymer radical is a normal radical-chain continuation site; its later reaction with O₂ or termination is outside the confirmed endpoint.
- Radical-pair spin effects, cage escape, and possible alternative termination routes were not assessed. No alternative pathway was excluded by the engine.

<details>
<summary>Starting pool, declared endpoint and event ledger</summary>

### Starting pool

Submitted SMILES · `[*:1]CC(C)(C(=O)OC)[*:2].O=O.[OH]`

Mapped structures in the initial material pool

`*[CH2:1][C:2](*)([CH3:3])[C:4](=[O:5])[O:6][CH3:7]`

`[O:8]=[O:9]` · X3Sigma_g-

`[O:10][H:11]`

### Modelling assumptions

The hydroxyl radical is written as neutral doublet [OH] and is supplied in unlimited amount.

Air supplies triplet dioxygen O=O; no water is supplied unless needed as an inferred medium component.

The target hydroperoxide is placed on a backbone CH2-derived carbon, i.e. a secondary backbone carbon after hydrogen abstraction, because the quaternary PMMA repeat carbon has no H.

Hydroperoxide formation proceeds by O2 addition to a polymer carbon radical followed by H transfer/termination involving the available HO•/H-donor pool; competing side reactions are omitted.

### Declared endpoint

- chain · `[C&H1]-O-O-[#1]`

### Event ledger

1. **Radical 3-centre relay** · Form O10–H12 · C1 implicit H 2→1 · C1 unpaired e⁻ 0→1 · O10 unpaired e⁻ 1→0
2. **Homolysis ↔ recombination** · Form C1–O8 · O8–O9 2→1 · C1 unpaired e⁻ 1→0 · O9 unpaired e⁻ 0→1 · O8–O9 triplet→∅
3. **Radical 3-centre relay** · Form O9–H20 · O9 unpaired e⁻ 1→0 · C19 implicit H 2→1 · C19 unpaired e⁻ 0→1

</details>
