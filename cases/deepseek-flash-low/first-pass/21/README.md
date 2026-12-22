# 21 · Acid hydrolysis of nylon 6

[All cases](../README.md)  ·  [Operation record](record.json)  ·  [← 20](../20/README.md)  ·  [22 →](../22/README.md)

**Answered** · declared target matched · 14 requests

## Original question

Consider nylon 6 (PA6) undergoing hydrolysis in acidic aqueous solution. Propose a plausible sequence of elementary reactions that cleaves a backbone amide bond.

## Retained pathway

![Retained events in sequence](path.svg)

Brackets with ‡ show proposed bond changes. Electronic labels describe the proposed states.

## First answer

The path was confirmed. Here is the acid-catalyzed PA6 backbone amide hydrolysis sequence that was actually built and verified.

## Starting situation
The pool came from `[*:1]NCCCCCC(=O)[*:2].O.[OH3+]`. An `expand_chain` at the carbonyl side (site s2 on C7) generated the adjacent repeat unit, creating the backbone amide bond **C7–N24**: C7 carries `=O8` and C6 of the upstream chain; N24 carries H25 and C23 of the downstream chain. H₃O⁺ = O10 (H12, H15, H16); H₂O = O9 (H12, H13 at that point).

## The five verified elementary steps

1. **Carbonyl activation** — O10–H14 breaks, O8–H14 forms (O8 charge 0→+1, O10 +1→0). H₃O⁺ protonates the amide carbonyl oxygen, giving the resonance-activated `C7(=O8H)⁺` and regenerating H₂O.

2. **Water attack** — C7–O8 order 2→1, new C7–O9 bond (O9 charge 0→+1, O8 +1→0). Water O9 adds to the protonated carbonyl, giving the tetrahedral oxonium intermediate C7(O8H)(OH₂⁺)(N24).

3. **Deprotonation of the oxonium** — O9–H12 breaks, O10–H12 forms (O9 +1→0, O10 0→+1). A solvent water (O10) takes H12 from the attacking water, giving the neutral tetrahedral intermediate and returning H₃O⁺.

4. **N-Protonation** — O8–H14 breaks, N24–H14 forms (O8 0→−1, N24 0→+1). Sampled geometry placed O8···N24 at 2.24–2.30 Å (1,4 across the tetrahedral carbon), consistent with an intramolecular proton shift that converts the amide nitrogen into a good leaving group (NH₂R⁺), leaving an alkoxide at O8.

5. **Collapse and C–N cleavage** — C7–O8 order 1→2, C7–N24 order 1→0 (O8 −1→0, N24 +1→0). The carbonyl reforms and the amine N24 departs. This is the bond that was cleaved: [7, 24].

## Products in the pool
- **Carboxyl fragment (mol_10):** C6–C7(=O8)–O9–H13, i.e. `[CX3](=[O])([OH])[#6]` with open site s1 on N1 — the acid end.
- **Amine fragment (mol_11):** H14–N24(–H25)–C23…, i.e. `[NH2][#6]`, with its own open site s1 on C18 (the next carbonyl in the chain).
- **Catalyst (mol_8):** O10(H12, H15, H16), i.e. H₃O⁺ restored. Net change is amide + H₂O → COOH + NH₂, exactly as expected for acid-catalyzed hydrolysis in water.

## What the engine checked, and what it did not
- **Checked:** bond and electron bookkeeping, charge neutrality of the total pool, the actual atom-by-atom edits of all five steps, the water oxygen O9 ending in the carboxylic acid, the proton H14 ending on nitrogen, regeneration of H₃O⁺, and the target motifs (cleaved amide; carboxylic acid; primary amine). `confirm_path` returned confirmed with `endpoint_verified: true`, `product_steps: [1,2,3,4,5]`, no unlinked cleavages. Operations: 5 steps, 1 expansion, 0 supplies, 0 withdrawals, 0 rejected checks.
- **Not established:** no transition-state or barrier calculation was run for any step, so the sequence is plausible on mechanistic and bookkeeping grounds (consistent with the aqueous acid hydrolysis precedent H2), not a computed energy profile. In particular the intramolecular N-protonation (step 4) was modelled as a direct 3-center shift; in real water it may proceed through an added water relay, which the pool here does not contain (only one solvent water was needed for the deprotonation in step 3). Proton transfers were treated as discrete elementary steps. Medium was not explicitly set beyond the two explicit water-derived species.

<details>
<summary>Starting pool, declared endpoint and event ledger</summary>

### Starting pool

Submitted SMILES · `[*:1]NCCCCCC(=O)[*:2].O.[OH3+]`

Mapped structures in the initial material pool

`*[N:1]([CH2:2][CH2:3][CH2:4][CH2:5][CH2:6][C:7](*)=[O:8])[H:11]`

`[O:9]([H:12])[H:13]`

`[O+:10]([H:14])([H:15])[H:16]`

### Modelling assumptions

Acidic aqueous solution is represented by explicit H3O+ and H2O.

The question asks for one plausible acid-catalyzed elementary sequence for cleavage of a single backbone amide bond; proton transfers are treated as elementary steps.

The polymer is regular nylon 6 and both chain ends remain open (*).

### Declared endpoint

- cleaved · `[C:1](=[O])([#6])-[N:2]([#6])`
- chain · `[CX3](=[O])([OH])[#6]`
- chain · `[NH2][#6]`

### Event ledger

1. **Closed-shell 3-centre relay** · Form O8–H14 · Break O10–H14 · O8 charge 0→1 · O10 charge 1→0
2. **Closed-shell 3-centre relay** · C7–O8 2→1 · Form C7–O9 · O8 charge 1→0 · O9 charge 0→1
3. **Closed-shell 3-centre relay** · Break O9–H12 · Form O10–H12 · O9 charge 1→0 · O10 charge 0→1
4. **Closed-shell 3-centre relay** · Break O8–H14 · Form H14–N24 · O8 charge 0→-1 · N24 charge 0→1
5. **Closed-shell 3-centre relay** · C7–O8 1→2 · Break C7–N24 · O8 charge -1→0 · N24 charge 1→0

</details>
