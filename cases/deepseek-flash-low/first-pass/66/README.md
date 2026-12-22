# 66 · Peroxide-initiated photooxidation of polyisoprene

[All cases](../README.md)  ·  [Operation record](record.json)  ·  [← 65](../65/README.md)  ·  [67 →](../67/README.md)

**Answered** · declared target matched · 14 requests

## Original question

Polyisoprene, repeating unit –CH2–C(CH3)=CH–CH2–, undergoes photo-oxidation under UV light in air. A hydroperoxide group is already present on the chain as the starting point for the photochemistry. Propose a plausible elementary pathway that forms an allylic hydroperoxide group (C–OOH) on the polyisoprene chain. The hydroperoxide must still be on the chain at the end.

## Retained pathway

![Retained events in sequence](path.svg)

Brackets with ‡ show proposed bond changes. Electronic labels describe the proposed states.

## First answer

The pathway is confirmed (path_id ecb1f03b4a0c). Here is what was actually built and verified.

## The mechanism (5 committed elementary steps, 1 chain expansion, 0 supplies/withdrawals)

**Starting pool:** a polyisoprene window `[*:1]CC(COO)=CC[*:2]` (the pre-existing hydroperoxide sits as a –CH₂–OOH on the isoprenic methyl carbon, C3–O4–O5–H10) plus triplet O₂ (O8=O9). I expanded one open site so C1 has a real sp³ neighbour (C14) — needed so the final motif's –[C&X4] neighbour exists in the graph.

1. **hν, n→σ\* absorption** at O4–O5 (both O carry lone pairs). One photon recorded; σ connectivity unchanged; singlet excited state. *This is the distinct absorption step.*
2. **O–O homolysis** from the excited state → chain alkoxyl radical **C3–O4•** + hydroxyl radical **•O5–H10** (singlet-coupled radical pair).
3. **Allylic H-abstraction:** •OH removes H16 from the allylic methylene **C1** → **water** (mol_6, O5–H10,H16) + resonance-stabilized allylic radical **C1•**.
4. **O₂ capture:** C1• adds triplet O₂ — O₂ π bond consumed to form the **C1–O8 σ bond**, leaving the **peroxyl radical on terminal O9** (cf. A4: no entrance barrier for alkyl radical + O₂).
5. **Hydroperoxide formation / propagation:** the peroxyl O9• abstracts allylic **H17 from C7** → **O9–H17**, i.e. a hydroperoxide **C1–O8(H0)–O9(H1)**, and the radical is passed to the allylic **C7•**.

**Final chain (mol_8):** C1 now carries H1, an –O8–O9–H17 hydroperoxide, is bonded to the alkene **C2=C6**, and to the sp³ **C14** — the allylic hydroperoxide is *on the chain*. The endpoint motif matched pool atoms [1, 2, 6, 8, 9, 14].

## Atom-level accounting
- Net new bonds: O5–H16 (water), C1–O8, O9–H17.
- Bonds broken: the O4–O5 σ bond, the O₂ π bond, two allylic C–H bonds (C1–H16, C7–H17).
- Charge is 0 throughout (no ions formed); a singlet radical-pair coupling is carried through the H-abstractions.

## What is verified vs. what remains unchecked
- **Verified by the engine:** bond/electron bookkeeping, the H transfers, the photon step feeding the product, and the endpoint structure match. Net release: one molecule of water; the hydroperoxide is retained on the chain.
- **Not verified / left as assumptions:** the light account (`absorption_verified:false, electronic_evolution_verified:false`) — the n→σ\* assignment of the hydroperoxide O–O near-UV band and its energetics were not computed, and spin coupling was assigned, not proven. No barriers or energies were computed (no DFT job was run), so this is a plausible, electronically self-consistent path, not a barrier-verified one. The geometry hint (C7···O9 ≈ 3.54 Å minimum) is only a distance, not a barrier.
- **Unfinished by design:** the chain alkoxyl radical **O4•** and the newly formed **C7•** radical remain in the pool as chain carriers; full autooxidation would consume more O₂ at C7 and quench O4 (e.g. to the alcohol). Those further propagation steps were not needed to place and keep the allylic hydroperoxide on the chain, so I stopped at the requested structural outcome.

<details>
<summary>Starting pool, declared endpoint and event ledger</summary>

### Starting pool

Submitted SMILES · `[*:1]CC(COO)=CC[*:2].O=O`

Mapped structures in the initial material pool

`*[CH2:1][C:2]([CH2:3][O:4][O:5][H:10])=[CH:6][CH2:7]*`

`[O:8]=[O:9]` · X3Sigma_g-

### Modelling assumptions

The polyisoprene is represented by a finite window of the regular 1,4 repeat –CH2–C(CH3)=CH–CH2– with open continuations at both ends; no stereochemistry is specified.

The pre-existing hydroperoxide is taken as a chain-bound hydroperoxymethyl substituent on the isoprenic methyl group, so that the requested final allylic backbone hydroperoxide is distinct from the initial group.

Air supplies ground-state triplet dioxygen (O=O); no water or other medium is supplied.

UV illumination is taken from the question and is not rewritten as a separate reagent.

### Declared endpoint

- chain · `[C&X4&H1](-[O&X2&H0]-[O&X2&H1])(-C=C)-[C&X4]`

### Event ledger

1. **hν · Absorption · n→σ*** · ground → S* · 4, 5
2. **Homolysis ↔ recombination** · Excitation from step 1 · Break O4–O5 · O4 unpaired e⁻ 0→1 · O5 unpaired e⁻ 0→1
3. **Radical 3-centre relay** · Form O5–H16 · C1 implicit H 2→1 · C1 unpaired e⁻ 0→1 · O5 unpaired e⁻ 1→0
4. **Homolysis ↔ recombination** · Form C1–O8 · O8–O9 2→1 · C1 unpaired e⁻ 1→0 · O9 unpaired e⁻ 0→1 · O8–O9 triplet→∅
5. **Radical 3-centre relay** · Form O9–H17 · C7 implicit H 2→1 · C7 unpaired e⁻ 0→1 · O9 unpaired e⁻ 1→0

</details>
