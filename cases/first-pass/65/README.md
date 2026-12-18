# Case 65

[All questions](../README.md) · [Operation record](record.json)

**reported** · declared target matched · 11 requests

## Original question

Polystyrene is exposed to sunlight in air. Propose a plausible elementary pathway that forms a hydroperoxide group (C–OOH) on a backbone benzylic carbon, the carbon that carries the phenyl ring. The hydroperoxide must still be on the polystyrene chain at the end.

## Starting pool

Submitted SMILES · `*CC(c1ccccc1)*.O=O`

Mapped structures in the initial material pool

`*[CH2:1][CH:2](*)[c:3]1[cH:4][cH:5][cH:6][cH:7][cH:8]1`

`[O:9]=[O:10]` · X3Sigma_g-

### Modelling assumptions

Sunlight is treated as unspecified illumination, so no finite photon dose is assigned.

Air supplies molecular oxygen; the default triplet ground state is used.

The hydroperoxide may form at any backbone benzylic position of polystyrene.

No chain scission is required; the hydroperoxide remains covalently attached to the polymer backbone.

The detailed radical initiation source is not specified; plausible photo-oxidation initiation is left to mechanism inference.

## Retained pathway

![Retained steps](path.svg)

Each row shows the participating species. The engine checked these edits against the material pool. It did not establish kinetics, chemical preference or agreement with the original question.

1. **Radical 3-centre relay** · O9–O10 2→1 · Form O9–H11 · C2 implicit H 1→0 · C2 unpaired e⁻ 0→1 · O10 unpaired e⁻ 0→1 · O9–O10 triplet→∅

2. **Homolysis ↔ recombination** · Form C2–O20 · O20–O21 2→1 · C2 unpaired e⁻ 1→0 · O21 unpaired e⁻ 0→1 · O20–O21 triplet→∅

3. **Radical 3-centre relay** · O9–O10 1→2 · Break O9–H11 · Form H11–O21 · O10 unpaired e⁻ 1→0 · O21 unpaired e⁻ 1→0 · O9–O10 ∅→unknown

### Declared endpoint

- chain · `[CH2][C;H0](c1ccccc1)([O;H0][OH])[CH2]`

## Computation

no new calculation

## First answer

## Proposed elementary pathway

The structure check confirms a three-step route that leaves a hydroperoxide attached to a backbone benzylic carbon. The verified endpoint is the chain motif

`[CH2][C;H0](c1ccccc1)([O;H0][OH])[CH2]`

so the benzylic carbon still lies between two backbone CH₂ groups and still carries its phenyl ring.

### Steps actually committed

1. **Initiation by benzylic H transfer to triplet O₂**\
   Benzylic `C2–H11` was transferred to `O9` of the first O₂ (`O9–O10`). This gave a benzylic polymer radical at `C2` and `HO₂•` on `O9/O10`.\
   Verified changes: C2–H11 broken, O9–H11 formed, O9–O10 lowered to single, unpaired electrons on C2 and O10.

2. **O₂ capture at the benzylic radical**\
   A second O₂ (`O20–O21`, added as another allowed air oxygen molecule) recombined at `C2`: `C2–O20` formed, `O20–O21` remained single, and the unpaired electron ended on terminal `O21`. This gave a polymer-bound benzylic peroxyl radical, `PS–C(Ph)–O20–O21•`.

3. **Hydroperoxide formation by H transfer from HO₂•**\
   `O21` abstracted `H11` from the `HO₂•` produced in step 1. Verified changes: O9–H11 broken, O21–H11 formed, and the remaining O9/O10 pair became `O=O`. The polymer atom now carries `C2–O20–O21–H11`, i.e. `C–OOH`.

### Check result and bookkeeping

- Endpoint confirmed: **yes**
- Accepted elementary steps: **3**
- Chain expansions: **1**
- Added supplies: **1 additional O₂**
- Withdrawals: **0**
- Rejected step checks: **0**
- Atom balance and chain attachment were checked by the engine; the hydroperoxide remains on `mol_7`.

### Important limitation

The engine verified connectivity, bond orders, electron bookkeeping and the declared chain endpoint. It did **not** verify light absorption, excited-state access, spin conservation, surface crossings or a barrier. In particular, direct abstraction of a benzylic H by ground-state triplet O₂ (step 1) is a high-barrier initiation and is not established as a sunlight-driven elementary step. Real polystyrene photo-oxidation usually depends on an adventitious chromophore, structural defect, or pre-existing hydroperoxide to initiate. That alternative was not present in the material pool and was not tested. Thus the propagation and hydroperoxide-forming sequence is structurally verified; the precise photochemical initiation remains the uncertain step.
