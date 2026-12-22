# 81 · Hydroxyl radical scission of PET in air

[All cases](../README.md)  ·  [Operation record](record.json)  ·  [← 80](../80/README.md)  ·  [82 →](../82/README.md)

**Answered** · declared target matched · 36 requests

## Original question

Poly(ethylene terephthalate) (PET), repeating unit –O–CH2CH2–O–C(=O)–C6H4–C(=O)–, is exposed to hydroxyl radicals (HO•) in air. The hydroxyl radicals are in unlimited supply. Propose a plausible elementary pathway, initiated by HO•, that leads to oxidative chain scission and forms a carboxylic acid chain end on the PET fragments.

## Retained pathway

![Retained events in sequence](path.svg)

Brackets with ‡ show proposed bond changes. Electronic labels describe the proposed states.

## First answer

## Proposed pathway (confirmed in the engine)

The engine confirms the recorded 10-step pathway (`path_id` `40132fd0ce87`) reaches both required features: cleavage of the PET ethylene `C2–C3` bond and a carboxylic acid end `C7–C5(=O6)–O4H` on the terephthalate fragment.

### Elementary sequence

Using the numbered pool: `C2–C3` is the ethylene unit; `O4` is the ester bridging oxygen; `C5=O6` is the terephthalate carbonyl.

1. **Initiation by HO•.** Radical O15 abstracts a methylene H from C2, giving water and a C2 carbon radical.
2. **O₂ trapping.** Triplet O₂ (O16–O17) adds at C2, forming `C2–O16–O17•`, a chain-bound peroxyl radical.
3. **Peroxyl → hydroperoxide.** O17 abstracts H from the water formed in step 1, giving `C2–O16–O17–H` and regenerating an OH radical. This H transfer is uphill in bond strength but keeps the ester linkage intact for the later acid-forming step.
4. **O–O homolysis.** The peroxide `O16–O17` bond breaks, giving the C2 alkoxy radical `C2–O16•` plus `HO•`.
5. **Required C–C scission.** β-Scission of the C2 alkoxy radical breaks `C2–C3`, forms `C2=O16`, and leaves the radical on C3 still attached to `O4–C5( aryl )`. This is the accepted cleavage step; the engine records broken bond `[2,3]`.
6. **Second O₂ trapping.** The C3 radical adds a second triplet O₂ (`O20–O21`), giving `C3–O20–O21•`.
7. **Hydroperoxide formation at C3.** O21 abstracts a C3 hydrogen, giving `C3–O20–O21–H` and a C3 radical.
8. **O–O homolysis.** Cleavage of `O20–O21` gives the C3 alkoxy radical `C3–O20•` plus `HO•`.
9. **C3–O4 β-scission.** Breaking `C3–O4` with formation of `C3=O20` releases the O4 radical still attached to the terephthalate carbonyl C5.
10. **Protonation to acid.** O4 abstracts a formyl-type hydrogen from the C2 formate fragment, forming the required `C7–C5(=O6)–O4H` carboxylic acid end. This step links O4 back to the C2/C3 scission sequence.

The acid end is therefore on the retained aromatic/terephthalate fragment, while the old `C2–C3` glycol bond is broken and small oxygenated C2/C3 fragments remain.

### Engine accounting

- **10 accepted elementary steps**
- **1 O₂ supply addition**
- **1 pool withdrawal** — steps 3–7 of an earlier hydrolysis-first attempt were withdrawn after `confirm_path` returned `unlinked_process`; that was a linkage failure, not a chemical rejection. The pathway was rebuilt from step 2.
- **0 rejected step checks**
- `confirm_path` ultimately confirmed both endpoints, with `cleaved [2,3]` matched at step 5 and the acid motif matched on atoms `[4,5,6,7]`; all 10 steps appear in `product_steps`.

### Limitations and unchecked issues

The engine verifies atom connectivity, electron bookkeeping, declared targets and linkage. It does **not** establish barriers, kinetics, radical-pair spin coupling, or excited-state accessibility. No local DFT was run. The model medium is gas, not bulk water, so the tight 3-center H relays and the uphill water-to-peroxyl H transfer should be regarded as mechanistic bookkeeping rather than quantitatively favored steps. The pathway is one plausible neutral-radical route; the engine does not exclude untested alternatives.

<details>
<summary>Starting pool, declared endpoint and event ledger</summary>

### Starting pool

Submitted SMILES · `[*:1]OCCOC(=O)c1ccc(cc1)C(=O)[*:2].[OH].O=O`

Mapped structures in the initial material pool

`*[O:1][CH2:2][CH2:3][O:4][C:5](=[O:6])[c:7]1[cH:8][cH:9][c:10]([C:13](*)=[O:14])[cH:11][cH:12]1`

`[O:15][H:18]`

`[O:16]=[O:17]` · X3Sigma_g-

### Modelling assumptions

PET is represented as a regular linear chain with one ethylene terephthalate repeat and open continuation ports.

Hydroxyl radicals are supplied as neutral HO radicals.

Air is represented by triplet O2 (O=O); other air components are omitted.

The mechanism is illustrative and not intended as a unique elementary sequence.

### Declared endpoint

- cleaved · `[CH2:1][CH2:2]`
- chain · `c-C(=O)-[O&H1]`

### Event ledger

1. **Radical 3-centre relay** · Form O15–H19 · C2 implicit H 2→1 · C2 unpaired e⁻ 0→1 · O15 unpaired e⁻ 1→0
2. **Homolysis ↔ recombination** · Form C2–O16 · O16–O17 2→1 · C2 unpaired e⁻ 1→0 · O17 unpaired e⁻ 0→1 · O16–O17 triplet→∅
3. **Radical 3-centre relay** · Break O15–H18 · Form O17–H18 · O15 unpaired e⁻ 0→1 · O17 unpaired e⁻ 1→0
4. **Homolysis ↔ recombination** · Break O16–O17 · O16 unpaired e⁻ 0→1 · O17 unpaired e⁻ 0→1
5. **Homolysis ↔ recombination** · Break C2–C3 · C2–O16 1→2 · C3 unpaired e⁻ 0→1 · O16 unpaired e⁻ 1→0
6. **Homolysis ↔ recombination** · Form C3–O20 · O20–O21 2→1 · C3 unpaired e⁻ 1→0 · O21 unpaired e⁻ 0→1 · O20–O21 triplet→∅
7. **Radical 3-centre relay** · Form O21–H22 · C3 implicit H 2→1 · C3 unpaired e⁻ 0→1 · O21 unpaired e⁻ 1→0
8. **Homolysis ↔ recombination** · Break O20–O21 · O20 unpaired e⁻ 0→1 · O21 unpaired e⁻ 0→1
9. **Homolysis ↔ recombination** · Break C3–O4 · C3–O20 1→2 · O4 unpaired e⁻ 0→1 · O20 unpaired e⁻ 1→0
10. **Radical 3-centre relay** · Form O4–H23 · C2 implicit H 1→0 · C2 unpaired e⁻ 0→1 · O4 unpaired e⁻ 1→0

</details>
