# Case 17

[All questions](../README.md) · [Operation record](record.json)

**reported** · declared target matched · 5 requests

## Original question

An aliphatic polydisulfide with the backbone repeat –CH2CH2–S–S– is heated in the dark without oxygen. Propose a plausible elementary pathway in which a backbone S–S bond is cleaved to give sulfur-centered radicals.

## Starting pool

Submitted SMILES · `[*:1][CH2:1][CH2:2][S:3][S:4][*:2]`

Mapped structures in the initial material pool

`*[CH2:1][CH2:2][S:3][S:4]*`

### Modelling assumptions

The material is an unbranched linear homopolymer whose shortest complete repeat is -CH2CH2SS-; continuation bonds are S-C between repeat units.

The requested elementary event is homolytic thermal scission of one backbone S-S bond; the resulting sulfur ends are neutral thiyl radicals attached to the two polymer fragments.

No reagent, catalyst, solvent, oxygen, or photochemical initiation is supplied because none was stated.

## Retained pathway

![Retained steps](path.svg)

Each row shows the participating species. The engine checked these edits against the material pool. It did not establish kinetics, chemical preference or agreement with the original question.

1. **Homolysis ↔ recombination** · Break S3–S4 · S3 unpaired e⁻ 0→1 · S4 unpaired e⁻ 0→1

### Declared endpoint

- cleaved · `[CH2]-[S:1]-[S:2]`
- cleaved · `[S:1]-[S:2]`
- formed · `[SX1]`

## Computation

no new calculation

## First answer

## Plausible elementary step: thermal homolysis of a backbone S–S bond

**One verified elementary step** (path confirmed, endpoint_verified = true; operations: 1 step, 0 expansions, 0 supplies, 0 withdrawals).

**Starting material (pool, 1 repeat unit).** Atoms numbered by the engine: C1(H₂)–C2(H₂)–S3–S4, i.e. the repeat [–CH₂CH₂–S–S–] with open continuation sites s1 at C1 and s2 at S4, which in the real polymer are the S–C junctions to the neighbouring repeat units. S3–S4 is a single sigma bond.

**What the step did (verified edits, `primitive.homolysis_recombination`, step 1).**
- Bond change: S3–S4, order 1 → 0. One sigma bond broken, no pi bond, no other bond touched — C1–C2 and C2–S3 are unchanged, so the –CH₂CH₂– backbone and the S–C junction bonds are retained.
- Electron bookkeeping: S3 and S4 each go from 0 to 1 unpaired electron. Total unpaired 0 → 2 (net +2), which is exactly the electron pair of the broken sigma bond split one electron per sulfur.
- Charges: both sulfurs stay neutral; sum |formal charge| 0 → 0. No ion pair, no proton movement.
- Connectivity: 1 molecule → 2 molecules — the chain is cut at S3–S4. Fragment A: C1–C2–S3(•), still carrying open site s1 (the S–C junction to the previous repeat). Fragment B: S4(•), still carrying open site s2 (the S–C junction to the next repeat). Both radical centres are thus trivalent-sulfur thiyl radicals attached to the chain ends, not free sulfur.
- TS topology: open-chain two-centre (S3, S4); no ring formed or opened; no hypercoordination; coordination at S3 and S4 is 2/2/1 (before/TS/after).

**Why this is the plausible elementary event under the stated conditions.**
- Dark (0 photons, no excitation): the step is a thermal ground-state bond cleavage, so no photochemical initiation is implied.
- Absence of O₂ and of any acid/base or redox partner means the S–S bond has no reagent to be attacked, so unimolecular homolysis is the only elementary bond-breaking option available in the pool; heterolysis to a cation/anion pair would need charge separation in a low-dielectric aliphatic medium, which nothing here supplies or stabilises.
- The S–S bond is the weakest link in the repeat: an S–S bond is typically much weaker than C–S and C–C, and the two resulting thiyl radicals are resonance/thermochemically the most accessible radical products of this backbone. So heating alone can populate this channel.
- Endpoint match: the requested outcomes "a backbone S–S bond is cleaved" and "to give sulfur-centered radicals" are traced to the same step (broken bond [3,4], radical atoms 3 and 4; confirm_path reports both cleavages and the formed radical motif matched at step 1, and no cleavage is a cross-unit event — s1/s2 are the real S–C junctions, so the break is inside one repeat).

**What the engine checked and what it did not.** It checked bond orders, electron/charge bookkeeping, atom balance (C₂H₄S₂ → C₂H₄S₂) and the declared targets. It did not compute a barrier: the S–S bond dissociation energy, the cage effect and the fate of the two geminate thiyl radicals (recombination, β-scission of the C–S junction, or H-abstraction from a neighbouring CH₂) are not verified here. Note also that the spin pairing of the two radical electrons is left unassigned; a singlet geminate pair or a triplet pair are both open possibilities and no spin-crossing statement is made. A plausible continuation, not modelled here, is β-scission or chain transfer of the thiyl radicals, but that is a separate elementary step and is not part of the confirmed path.
