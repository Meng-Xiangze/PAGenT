# Case 86

[All questions](../README.md) · [Operation record](record.json)

**reported** · declared target matched · 6 requests

## Original question

A polyethylene chain bears a secondary alkyl radical, –CH2–CH·–CH2–, and 2,2,6,6-tetramethylpiperidin-1-oxyl is present in unlimited supply, in the dark, without oxygen. Propose a plausible elementary pathway by which the radical-bearing carbon on the chain becomes bonded to the oxygen of the nitroxyl radical, giving the corresponding alkoxyamine, and the alkyl radical is consumed.

## Starting pool

Submitted SMILES · `[*]C[CH]C[*].CC1(C)CCCC(C)(C)N1[O]`

Mapped structures in the initial material pool

`*[CH2:1][CH:2][CH2:3]*`

`[CH3:4][C:5]1([CH3:6])[CH2:7][CH2:8][CH2:9][C:10]([CH3:11])([CH3:12])[N:13]1[O:14]`

### Modelling assumptions

The written window [*]C[CH]C[*] represents the stated –CH2–CH·–CH2– segment and its continuations along the polyethylene chain.

A single TEMPO molecule is shown in the pool as the radical trap; its stated unlimited supply allows additional TEMPO to be present, and only one molecule is required to trap one chain radical.

The required elementary process is singlet radical–radical combination; dark conditions and exclusion of oxygen are taken as stated, with no solvent or phase specified.

## Retained pathway

![Retained steps](path.svg)

Each row shows the participating species. The engine checked these edits against the material pool. It did not establish kinetics, chemical preference or agreement with the original question.

1. **Homolysis ↔ recombination** · Form C2–O14 · C2 unpaired e⁻ 1→0 · O14 unpaired e⁻ 1→0

### Declared endpoint

- chain · `[C&H1]-O-N`

## Computation

no new calculation

## First answer

## Mechanism (verified, one elementary step)

**Starting pool (n = 1)**
- mol_1: the polyethylene window `[*]C[CH]C[*]`, i.e. –CH₂(C1)–CH•(C2)–CH₂(C3)– with open sites s1 on C1 and s2 on C3; C2 carries one unpaired electron, H count 1.
- mol_2: TEMPO, `CC1(C)CCCC(C)(C)N1[O]`; nitrogen N13, nitroxyl oxygen O14 bearing one unpaired electron, O14–N13 single bond.
- Conditions recorded: dark (0 photons), no oxygen in the pool.

**Elementary step 1 — radical–radical combination (reverse of homolysis/recombination)**

Rule `primitive.homolysis_recombination`, direction *reverse*, roles a = C2 (chain carbon radical), b = O14 (nitroxyl oxygen radical). The engine returned an open-chain two-centre TS at (O14, C2) with bond change O14–C2 0 → 1, no other bond touched, unpaired electrons 2 → 0, formal charges unchanged, two molecules → one.

After commit (n = 2), the single molecule mol_3 carries:
- **C2–O14 single bond** (new),
- O14–N13 single bond retained, N13 still bonded to the two quaternary ring carbons C5 and C10,
- C2 still –CH– with its H, still bonded to C1 and C3, so the chain and both open sites s1/s2 are kept intact.

The step was committed and `confirm_path` on path `11b75e88e888` returned **confirmed**: the required chain fragment `[C&H1]–O–N` is matched at atoms 2–14–13, endpoint verified, one step, no withdrawals, no rejected step checks, no expansions or supplies.

## Why this is the plausible route here

- TEMPO is a persistent nitroxyl radical; the alkyl carbon radical and the O-centred radical are both doublets, so a single two-centre combination pairs the two unpaired electrons and forms the C–O bond of the alkoxyamine. This is the microscopic reverse of alkoxyamine C–O homolysis and needs no photons, no oxygen and no proton shuttle — consistent with the stated dark, O₂-free conditions.
- The O–N bond is not the bond made or broken; no N–O cleavage, no β-scission and no disproportionation step is required to reach the stated endpoint.
- Net result: the alkyl radical is consumed, charge is 0 throughout, and the alkoxyamine oxygen is three-coordinate at the product (C2–O14–N13), which is the expected linkage.

## Limits of what was verified

- The engine checks bonds, electron bookkeeping, atom/charge balance and the declared endpoint; it does not prove a barrier or kinetics. No DFT was run, so this barrierless capture rests on the general precedent for radical–radical combination, not on a calculated profile.
- Spin pairing on C2/O14 is recorded as unassigned before the step; the singlet pairing is an assumption (both radicals are doublets in a cage). Triplet/singlet crossing probability in a real medium is unverified.
- Medium/phase is unspecified (no solvent declared), so cage effects, viscosity and any diffusion control of the trapping rate are unassessed.
- Only one TEMPO was used despite the unlimited supply, which is the stoichiometrically required amount per chain radical; excess TEMPO simply stays as unreacted nitroxide. Competing reactions of the secondary alkyl radical (e.g. H-abstraction from TEMPO's ring methyls or chain transfer) were not explored and are not excluded by these receipts.
