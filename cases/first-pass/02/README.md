# Case 02

[All questions](../README.md) · [Operation record](record.json)

**reported** · declared target matched · 9 requests

## Original question

Consider polypropylene (PP) undergoing thermal degradation in the dark without oxygen. Propose a plausible sequence of elementary reactions that forms a carbon–carbon double bond on the polymer backbone.

## Starting pool

Submitted SMILES · `[*:1]CC(C)[*:2]`

Mapped structures in the initial material pool

`*[CH2:1][CH:2](*)[CH3:3]`

### Modelling assumptions

The polymer is represented as a regular head-to-tail linear polypropylene chain; tacticity is unspecified and therefore not fixed.

The stated thermal treatment supplies heat to generate radicals, while the medium is oxygen-free and dark.

The requested backbone alkene is represented as the terminal isopropenyl unsaturation produced by beta-scission of a backbone tertiary macroradical.

## Retained pathway

![Retained steps](path.svg)

Each row shows the participating species. The engine checked these edits against the material pool. It did not establish kinetics, chemical preference or agreement with the original question.

1. **Homolysis ↔ recombination** · C2 implicit H 1→0 · C2 unpaired e⁻ 0→1 · H10 unpaired e⁻ 0→1

2. **Radical 3-centre relay** · C1–C2 1→2 · Break C1–C5 · C2 unpaired e⁻ 1→0 · C5 unpaired e⁻ 0→1

### Declared endpoint

- chain · `[CH2]=[C;H0]([CH3])[CH2][#6]`

## Computation

no new calculation

## First answer

The path was confirmed (path_id `228e05502e2e`, 2 accepted steps, 2 chain expansions, 0 withdrawals, 0 rejected proposals).

**How the double bond was made**

Starting unit: regular head-to-tail PP window, −CH₂(1)–CH(2)(CH₃ 3)–, extended on both sides so the backbone run is C6–C5(CH₃ 4)–C1–C2(CH₃ 3)–C9–C10-equivalent path (C6–C5–C1–C2–C9–C8 with C8 bearing the forward continuation).

1. **Step 1 – tertiary C–H homolysis (C2 implicit H, 1→0).** The weak tertiary backbone C–H bond on the methine carbon C2 breaks in the dark, giving a backbone tertiary macroradical at C2 (one unpaired electron, 0→1) plus a free H atom (H10, unpaired electron 0→1). Heat, not light, supplies the energy: operation counts record light = dark, max_photons 0, and no photon was charged to any step.
2. **Step 2 – β-scission (radical 3-centre relay, a = C2, b = C1, c = C5).** The radical centre at C2 converts the existing C1–C2 σ bond into a π bond (order 1→2) while the C1–C5 bond opens (1→0); the unpaired electron moves from C2 to C5. Verified atom edits: C1–C2 1→2, C1–C5 broken, C2 unpaired 1→0, C5 unpaired 0→1. Net radical count and charge are conserved (one radical in, one radical out).

**Verified product motifs**

- On the retained chain (mol_4): C1H₂=C2(CH₃)–C9H₂–C8(H)(CH₃ 7)–… — the declared endpoint `[CH2]=[C;H0]([CH3])[CH2][#6]` matched on atoms 1, 2, 3, 9, 8. Atom C2 holds no hydrogen and carries the methyl plus the forward chain, i.e. the terminal isopropenyl (CH₂=C(CH₃)–) unsaturation typical of PP β-scission.
- Fragment released (mol_5): C4H₃–C5•H–C6H₂– with the unpaired electron on C5 — a new primary macroradical end, which in a real melt would propagate further β-scission/depropagation.

**What this does and does not establish**

- The engine checked bonds, electron bookkeeping, spin count and the declared endpoint only. Both steps passed with `none_needed` for rearrangement, because each rule itself produced the required electronic state.
- No barrier or rate was verified. Whether thermal tertiary C–H homolysis or prior hydroperoxide/weak-link scission dominates initiation in a given PP sample is not decided by this 2-step construction; the direct homolysis route shown is a standard textbook-style initiation. It is not the only conceivable initiation (e.g. random C–C scission followed by β-scission of a secondary radical could also be proposed) and no untested alternative was excluded by the engine.
- Consistency with the quoted cards (data, not proof): R1 documents O–O homolysis in isolated ROOH as a different starting system; A4 is only an analogy for O₂ capture, which is irrelevant here because the medium is oxygen-free. No card supplies a number for a backbone C–H homolysis barrier, so none is quoted.
- Radical-pair spin coupling, cage recombination of H10 with the chain radical (reforming saturated PP), and transfer of H10 to another chain are not explored; the H atom is left as a separate species in the pool.
- Tacticity and the actual length/distribution of the chain are unspecified; the fragment is a finite window with open sites, not a full polymer molecule.
