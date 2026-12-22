# 78 · Hydroxyl radical attack on PEO

[All cases](../README.md)  ·  [Operation record](record.json)  ·  [← 77](../77/README.md)  ·  [79 →](../79/README.md)

**Answered** · declared target matched · 10 requests

## Original question

Poly(ethylene oxide) (PEO), repeating unit –CH2CH2–O–, is exposed to hydroxyl radicals (HO•) in air. The hydroxyl radicals are in unlimited supply. Propose a plausible elementary pathway, initiated by HO•, that forms a backbone α-ether hydroperoxide (–CH(OOH)–O–) on the PEO chain. The hydroperoxide must still be on the polymer at the end.

## Retained pathway

![Retained events in sequence](path.svg)

Brackets with ‡ show proposed bond changes. Electronic labels describe the proposed states.

## First answer

## Result: pathway confirmed

The engine traced the requested motif back through all three elementary steps (`endpoint_verified: true`, chain check matched atoms **2, 3, 5, 6**; `product_steps = [1, 2, 3]`, no unlinked cleavages, no photon steps).

### Pool as used
- PEO window: –C9–C8–**O10–C1–C2–O3**–, with open sites at O3 (s1) and C9 (s2). One `expand_chain` at s1 was needed to give the α-ether carbon a real chain neighbour on both sides (atoms 8, 9, 10 added); the pool's C–O junction was preserved.
- HO• = O4–H7 (radical on O4); air O2 = O5–O6 in the declared triplet (³Σg⁻) state.
- Supplements: 0. Withdrawals: 0. Rejected step checks: 0.

### The three verified elementary steps

**1. Initiation — H-atom abstraction at the α-ether carbon** (`radical_3center_relay`, 3-centre TS O4, C2, H11)
HO• takes one hydrogen from **C2** (the carbon bonded to ether O3): C2–H 1→0, O4–H11 0→1, unpaired electron moves O4→C2.
→ H₂O (O4 with H7 and H11; the hydroxyl radical is consumed as water) + an **α-ether backbone radical at C2**, stabilised by the adjacent ether oxygen.

**2. O₂ capture — peroxyl radical on the backbone** (`homolysis_recombination`, reverse direction, 3-centre TS C2, O5, O6)
C2–O5 0→1, O5–O6 2→1 (one π component of the triplet taken up as the new σ bond), unpaired electron ends on the terminal oxygen O6.
→ **PEO–CH(O)–CH(OO•)–O–**, i.e. the peroxyl at C2 with the O–O single bond intact and still on the chain. This is the barrierless autoxidation capture of ³O₂ by a carbon radical; note it does *not* imply free superoxide, and the spin bookkeeping here is the engine's diradical accounting, not a verified spin-crossing argument.

**3. Propagation — H-atom transfer from the chain gives the hydroperoxide** (`radical_3center_relay`, 3-centre TS O6, C8, H12)
O6···H12 formed, C8–H12 1→0, unpaired electron O6→C8.
→ **–CH(OOH)–O–**: C2 now bears one H, ether O3, and O5–O6–H12. Both peroxide oxygens remain on the polymer, so the hydroperoxide is retained on the chain as required. The donor carbon C8 is α to ether O10, so the resulting radical is likewise heteroatom-stabilised.

### What the engine verified vs. what remains open
- **Verified:** bond orders, unpaired-electron and charge bookkeeping, atom/electron balance at each step, the α-ether hydroperoxide motif on the polymer, and structural linkage of all three steps to that product. Total operation count: 3 accepted steps, 1 expansion, 0 supplies, 0 withdrawals.
- **Choice of step 3, and its basis:** the intramolecular γ-C–H donation is supported by the trend that a γ-H shift had the lowest computed electronic barrier among intrachain shifts of a secondary linear alkylperoxyl (β and α higher); that system was a crystalline peroxyl, so it is an analogy, not a measurement on this molecule. An intermolecular H abstraction from a second PEO chain (O₂-rich, room temperature) is the mechanistically equivalent alternative and would give the same hydroperoxide; the engine did not and cannot exclude it.
- **Unchecked:** the conformer sample for the folded geometry gave O6···C8 = 4.1 Å minimum (median 5.1 Å) for the extended window, so the reactive folded conformation is assumed, not confirmed; no barrier was calculated for steps 1 or 3, and the hydroxyl-radical abstraction barrier, solvent caging or chain mobility in the amorphous phase were not assessed. The C8 radical left at the end is a genuine chain radical that would go on to add O₂ (further oxidation), not a defect of the path.
- No transcription refinement or `report_infeasible` was needed; nothing was withdrawn.

<details>
<summary>Starting pool, declared endpoint and event ledger</summary>

### Starting pool

Submitted SMILES · `[*:1]CCO[*:2].[OH].O=O`

Mapped structures in the initial material pool

`*[CH2:1][CH2:2][O:3]*`

`[O:4][H:7]`

`[O:5]=[O:6]` · X3Sigma_g-

### Modelling assumptions

PEO is treated as a regular linear chain of –CH2CH2–O– repeats.

Air supplies molecular oxygen, modeled as triplet O=O; no water is supplied as a starting material.

The stated unlimited hydroxyl-radical supply allows additional molecules of [OH] to be introduced during the mechanism.

Ambient temperature and pressure are assumed for the proposed elementary steps.

### Declared endpoint

- chain · `[C&H1](-O)-O-[O&H1]`

### Event ledger

1. **Radical 3-centre relay** · Form O4–H11 · C2 implicit H 2→1 · C2 unpaired e⁻ 0→1 · O4 unpaired e⁻ 1→0
2. **Homolysis ↔ recombination** · Form C2–O5 · O5–O6 2→1 · C2 unpaired e⁻ 1→0 · O6 unpaired e⁻ 0→1 · O5–O6 triplet→∅
3. **Radical 3-centre relay** · Form O6–H12 · O6 unpaired e⁻ 1→0 · C8 implicit H 2→1 · C8 unpaired e⁻ 0→1

</details>
