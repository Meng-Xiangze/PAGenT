# 60 · Photolysis of a PE ketone to acyl and alkyl radicals

[All cases](../README.md)  ·  [Operation record](record.json)  ·  [← 59](../59/README.md)  ·  [61 →](../61/README.md)

**Answered** · declared target matched · 8 requests

## Original question

Consider a polyethylene chain containing one ketone group, –CH2–C(=O)–CH2–, in its backbone, exposed to sunlight. Propose a plausible elementary pathway that cleaves the chain at that ketone, leaving a chain-end acyl radical on one fragment and an alkyl radical end on the other.

## Retained pathway

![Retained events in sequence](path.svg)

Brackets with ‡ show proposed bond changes. Electronic labels describe the proposed states.

## First answer

A plausible Norrish-type-I α-cleavage is verified structurally.

**Committed pathway**

1. **Photon absorption:** One photon excites the ketone O lone pair into the C=O π* orbital, giving a singlet n→π* state. The carbonyl C–O bond is formally reduced to single order, and the carbonyl carbon C2 and oxygen O3 each carry one unpaired electron. No sigma bond is changed.

2. **Primary α-cleavage:** On that excited-state surface, a radical three-centre relay occurs: the O3 radical and the carbonyl-carbon unpaired electron are booked as reforming the C=O π bond, concerted with cleavage of the C2–C4 σ bond. The resulting products retain one unpaired electron on C2, the acyl carbon, and place one unpaired electron on C4, the alkyl carbon.

**Verified atom changes**

- C2–O3 bond order: 1 → 2
- C2–C4 bond order: 1 → 0
- O3 unpaired electrons: 1 → 0
- C4 unpaired electrons: 0 → 1
- C2 remains an unpaired-electron centre

The chain therefore separates at the former ketone–methylene bond into:
- an open-site acyl-radical fragment, `[*]-CH2–C(=O)•`, containing atoms 1, 2, 3; and
- an open-site alkyl-radical fragment, `•CH2–[*]`, containing atom 4.

The path was confirmed with **2 committed steps**, **1 recorded photon absorption**, **0 withdrawals**, **0 expansions**, and **0 added supplies**. One provisional check was rejected because the first attempted cleavage primitive did not include both excited sites; it was corrected to a radical three-centre relay and does not count as a withdrawal or as evidence of impossibility.

This is a mechanistically plausible direct Norrish-I route requiring no oxygen or water. The engine verified connectivity, electron bookkeeping and the requested cleavage, but it did not verify the actual sunlight absorption spectrum, excited-state lifetime, spin evolution, cage recombination, conformer geometry or barrier height; those remain assumptions.

<details>
<summary>Starting pool, declared endpoint and event ledger</summary>

### Starting pool

Submitted SMILES · `[*:1][CH2:1][C:2](=[O:3])[CH2:4][*:2]`

Mapped structures in the initial material pool

`*[CH2:1][C:2](=[O:3])[CH2:4]*`

### Modelling assumptions

The star-terminated window [*]-CH2-C(=O)-CH2-[*] is one ketone defect in an otherwise linear polyethylene backbone; stars are chain continuations, not end groups.

Sunlight supplies the photochemical excitation; no oxygen, water, or other reagent is explicitly supplied, so a direct Norrish type I alpha-cleavage is considered.

The two alpha C-C bonds adjacent to the ketone are equivalent; cleavage of either one is representative.

The required acyl and alkyl ends are recorded as neutral open-shell polymer chain motifs; secondary radical reactions are outside the requested endpoint.

### Declared endpoint

- cleaved · `[C&H2]-[C:1](=O)-[C&H2:2]`
- chain · `[C&H0&X2](=[O&X1])-[C&H2]`
- chain · `[C&H2&X3]-[C&H2]`

### Event ledger

1. **hν · Absorption · n→π*** · ground → S* · 3, 2
2. **Radical 3-centre relay** · Excitation from step 1 · C2–O3 1→2 · Break C2–C4 · O3 unpaired e⁻ 1→0 · C4 unpaired e⁻ 0→1

</details>
