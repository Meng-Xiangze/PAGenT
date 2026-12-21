# Case 77

[All questions](../README.md) · [Operation record](record.json)

**reported** · declared target matched · 11 requests

## Original question

Polyamide 6 (PA6, nylon 6), repeating unit –(CH2)5–C(=O)–NH–, is exposed to hydroxyl radicals (HO•) in air. The hydroxyl radicals are in unlimited supply. Propose a plausible elementary pathway, initiated by HO•, that forms an N-vicinal backbone hydroperoxide, that is a –CH(OOH)–NH–C(=O)– group on the polyamide chain. The hydroperoxide must still be on the PA6 chain at the end.

## Starting pool

Submitted SMILES · `[*:1]NC(=O)CCCCC[*:2].O=O.[OH]`

Mapped structures in the initial material pool

`*[N:1]([C:2](=[O:3])[CH2:4][CH2:5][CH2:6][CH2:7][CH2:8]*)[H:12]`

`[O:9]=[O:10]` · X3Sigma_g-

`[O:11][H:13]`

### Modelling assumptions

PA6 is represented as a regular linear chain by one complete repeat period with open continuations at both ends.

The hydroxyl radical is represented as neutral HO• and is available in unlimited amount as stated.

Air supplies molecular O2, written O=O and treated as triplet oxygen by the pool.

The hydroperoxide is required on a backbone methylene carbon directly adjacent to the amide NH; other chain atoms and continuations are retained unless a later step requires a specific change.

## Retained pathway

![Retained steps](path.svg)

Each row shows the participating species. The engine checked these edits against the material pool. It did not establish kinetics, chemical preference or agreement with the original question.

1. **Radical 3-centre relay** · Form O11–H23 · O11 unpaired e⁻ 1→0 · C20 implicit H 2→1 · C20 unpaired e⁻ 0→1

2. **Homolysis ↔ recombination** · O9–O10 2→1 · Form O9–C20 · O10 unpaired e⁻ 0→1 · C20 unpaired e⁻ 1→0 · O9–O10 triplet→∅

3. **Radical 3-centre relay** · Form O10–H33 · O10 unpaired e⁻ 1→0 · C29 implicit H 2→1 · C29 unpaired e⁻ 0→1

### Declared endpoint

- chain · `[C&H1](-O-[O&H1])-[N&H1]-C=O`

## Computation

no new calculation

## First answer

## Verified pathway

The exploration ended with `confirm_path` on path `42ddf062483b` returning **confirmed: true / endpoint_verified: true**. The engine's trace matched the required motif on atoms 1, 2, 3, 9, 10, 20:

`[C&H1](-O-[O&H1])-[N&H1]-C=O` → the –CH(OOH)–NH–C(=O)– group, with the hydroperoxide still attached to the PA6 chain.

### Steps actually executed (3 steps, 1 chain expansion, 1 supply, 0 withdrawals, 0 rejected checks)

**0. Chain expansion (not a chemical step).** The open site `s1` on the amide N (atom 1) was expanded, exposing the preceding repeat's N-vicinal methylene **C20** (with hydrogen H23) and the amide N–H12 / C2(=O3) environment. This C20 is the carbon that becomes –CH(OOH)–.

**1. Initiation — H abstraction by HO•** (`primitive.radical_3center_relay`, a = O11, b = H@20, c = C20)
- O11–H23 formed; C20–H23 broken; unpaired electron on O11 (1→0), on C20 (0→1).
- Products: H2O (O11 with H13 and H23, mol_5) + backbone α-carbon radical **C20•** on the PA6 chain (mol_4).
- Chemically: the strong O–H bond formed outweighs the weaker secondary C–H broken; this is the standard radical initiation at the carbon α to the amide N.

**2. O2 capture — peroxyl radical formation** (`primitive.homolysis_recombination`, reverse direction; a = C20, b = O9 of triplet O2)
- C20–O9 formed; O9–O10 bond order changed 2→1 in the pool's triplet representation; unpaired electrons: C20 1→0, O9 1→0, leaving the terminal **O10•**.
- Product: chain-bound peroxyl radical **–CH(OO•)–NH–C(=O)–** (mol_6). This is the fast, essentially barrierless radical–triplet-O2 recombination step of hydrocarbon autoxidation (precedent A4/A6 concern the same class of C–O bond formation).

**3. Propagation — H transfer to the peroxyl radical** (`primitive.radical_3center_relay`, a = O10, b = H@29, c = C29)
- A second PA6 chain (mol_7, added via `supplement_pool` as `another_chain`, atoms 24–32 — justified because the polymer is present in bulk) served as the H donor.
- O10–H33 formed; C29–H33 broken; unpaired electron O10 1→0, C29 0→1.
- Products: the **backbone hydroperoxide –CH(OOH)–NH–C(=O)–** at C20 (C20 now carries H1, O9–O10–H33; mol_8) plus a carbon-centred radical at C29 on the donor chain (mol_9).

### Net result
HO• + ³O2 + PA6 → **PA6–CH(OOH)–NH–C(=O)–** + H2O, with the radical site relocated to another PA6 chain. The hydroperoxide is covalently on the original chain; only water was released, and the chain continuations (open sites s1 at C8, s2 at N21) were retained.

### What remains unchecked / uncertain
- The engine verified only connectivity, electron/charge bookkeeping and the declared structural target (`scope: declared_structures_only`). No barriers were computed; no local DFT or paper evidence was run for this path.
- The donor choice (a second chain) is a model decision; **intramolecular** abstraction from a neighbouring methylene on the same chain is a chemically plausible alternative that was not tested, so this pathway does not exclude it.
- Triplet-O2 spin handling, cage escape/branching, and the fate of the radical on the donor chain (further O2 capture, termination, or H-donation) are outside what the engine validates.
- Medium was not specified beyond "in air"; no explicit solvent or acid/base conditions were set, so ion-pair or solvent-assisted variants were not explored.
- No withdrawals or rejections occurred; every proposed check was committed as returned.
