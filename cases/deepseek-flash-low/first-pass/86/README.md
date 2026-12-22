# 86 · Trapping of a PE alkyl radical by TEMPO

[All cases](../README.md)  ·  [Operation record](record.json)  ·  [← 85](../85/README.md)  ·  [87 →](../87/README.md)

**Answered** · declared target matched · 5 requests

## Original question

A polyethylene chain bears a secondary alkyl radical, –CH2–CH·–CH2–, and 2,2,6,6-tetramethylpiperidin-1-oxyl is present in unlimited supply, in the dark, without oxygen. Propose a plausible elementary pathway by which the radical-bearing carbon on the chain becomes bonded to the oxygen of the nitroxyl radical, giving the corresponding alkoxyamine, and the alkyl radical is consumed.

## Retained pathway

![Retained events in sequence](path.svg)

Brackets with ‡ show proposed bond changes. Electronic labels describe the proposed states.

## First answer

**Path confirmed** (path_id 664fa47bc48a; 1 step, 0 expansions, 0 supplies, 0 withdrawals, 0 rejected checks).

**Mechanism: one elementary radical–radical coupling step**

The pathway is a single elementary step: reverse of homolysis/recombination. In the starting pool there were two species, each carrying exactly one unpaired electron — the secondary chain carbon (C2, –CH2–CH·–CH2–) and the nitroxyl oxygen (O14) of TEMPO (N13–O14•). The check step showed:

- Bond change: O14···C2 (intermolecular) → O14–C2, formed as one σ bond; no σ or π bonds broken; no ring formed or opened.
- Unpaired electrons: 2 → 0, specifically C2 1→0 and O14 1→0.
- Formal charges unchanged (0 → 0 on both atoms); two molecules became one; element counts and the polyethylene segment unchanged.
- Coordination at O14 1/2/2 (nitroxyl O keeps its N–O bond, gains C2); C2 3/4/4; no hypercoordination.

After committing, the verified product has the connectivity **N13–O14–C2** on the chain, i.e. the alkoxyamine: the radical-bearing carbon is now bonded to the nitroxyl oxygen and the alkyl radical is consumed. The endpoint check for the required N–O–C link (atoms 2, 13, 14) matched, and the step is linked to that product.

**Why this is plausible under the stated conditions**

- In the dark with no O2, the only radical source is the chain carbon radical plus the persistent nitroxyl; no photon step or O2-derived pathway is involved (max_photons = 0, oxygen term not set).
- Coupling of a carbon-centred radical with a persistent nitroxyl radical is the classical, essentially barrierless (diffusion-controlled) radical-trapping reaction that yields an alkoxyamine — the basis of nitroxide-mediated polymerization and radical scavenging by TEMPO. The only bond edit is the new C–O σ bond, with perfect electron bookkeeping (two doublets recombine to a closed-shell singlet), requiring no proton relay, no charge separation, and no medium stabilization, consistent with gas-phase or nonpolar conditions.

**Scope and limits of what the engine verified**

The engine checked bonds, electron bookkeeping, element/charge balance and the declared endpoint; it did not exclude untested alternatives (e.g., further reactions of the alkoxyamine such as C–ON bond homolysis back to radicals is the microscopic reverse and is suppressed in the dark). Radical-pair spin coupling was unassigned before the step (two independent doublets merging to a closed shell is spin-allowed); no surface crossings or excited states are involved. No local DFT was run, and no barrier was computed — "barrierless" rests on the accepted analogy to known nitroxide radical trapping, not on an engine calculation.

<details>
<summary>Starting pool, declared endpoint and event ledger</summary>

### Starting pool

Submitted SMILES · `[*]C[CH]C[*].CC1(C)CCCC(C)(C)N1[O]`

Mapped structures in the initial material pool

`*[CH2:1][CH:2][CH2:3]*`

`[CH3:4][C:5]1([CH3:6])[CH2:7][CH2:8][CH2:9][C:10]([CH3:11])([CH3:12])[N:13]1[O:14]`

### Modelling assumptions

The polyethylene segment is represented by the smallest window containing the required –CH2–CH·–CH2– triad, with continuation marks at both ends.

There is one secondary alkyl radical at the indicated chain carbon; other chain positions are ordinary CH2 groups.

2,2,6,6-Tetramethylpiperidin-1-oxyl is present in unlimited supply and acts as a nitroxyl radical trap.

The reaction is dark and oxygen-free; no photochemical excitation or O2-derived pathway is included.

### Declared endpoint

- chain · `N-O-C`

### Event ledger

1. **Homolysis ↔ recombination** · Form C2–O14 · C2 unpaired e⁻ 1→0 · O14 unpaired e⁻ 1→0

</details>
