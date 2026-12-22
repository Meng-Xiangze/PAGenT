# 07 · Styrene release from PS

[All cases](../README.md)  ·  [Operation record](record.json)  ·  [← 06](../06/README.md)  ·  [08 →](../08/README.md)

**Answered** · declared target matched · 11 requests

## Original question

Polystyrene is heated in the dark without oxygen. Propose a plausible reaction pathway that releases styrene.

## Retained pathway

![Retained events in sequence](path.svg)

Brackets with ‡ show proposed bond changes. Electronic labels describe the proposed states.

## First answer

**Pathway confirmed by the engine (path e320c3baec78, 2 accepted steps, 3 expansions, 0 withdrawals, 0 rejected step checks).**

## What was run

The material pool was a regular linear polystyrene window: `[*:1]CC(c1ccccc1)[*:2]` (repeat –CH₂–CH(Ph)–, junction C–C), with the repeat-unit atoms C1 (CH₂) and C2 (CH, ring C3–C8). Before any chemistry I lengthened the chain (expand_chain) at s1, s2 and s4, giving the backbone atoms
C14–C13(Ph)–C1–C2(Ph)–C22–C21(Ph)–C30–C29(Ph), with no oxygen, water, initiator or light (max_photons 0).

**Step 1 — initiation, backbone homolysis (accepted, n = 2).**
`primitive.homolysis_recombination`, a = C1, b = C2. Verified edit: only C1–C2 order 1 → 0; one unpaired electron appears on each carbon; charge stays 0; no ring touched; one molecule becomes two. The two fragments are C1(H₂)(C13)• (mol_2) and C2(H)(Ph)•–C22–C21… (mol_3). This is the random mid-chain scission accepted for thermal polystyrene degradation.

**Step 2 — depropagation (accepted, n = 3).**
`primitive.radical_3center_relay`, a = C2, b = C22, c = C21. Verified edits: C2–C22 order 1 → 2 (the styrene π bond), C22–C21 order 1 → 0, unpaired electron on C2 1 → 0 and on C21 0 → 1. Products: a closed-shell molecule mol_4, atoms C2(H)–C22(H₂)–Ph = **CH₂=CHPh (styrene)**, with no open site, plus mol_5 retaining the chain with the radical now on C21, which is benzylic (bonded to ring C20, CH₂ C30, one H, one unpaired electron) — the same radical type that entered step 2. So the radical walks one repeat unit down the chain, releasing exactly one styrene per turn.

**Endpoint verification (confirm_path, confirmed = true, endpoint_verified = true).**
- `cleaved` `[CH:1](c2ccccc2)-[CH2:2]` matched: bond C1–C2 broken in step 1 (a backbone CH(Ph)–CH₂ bond, the bond type the quote refers to).
- `free` `C=Cc1ccccc1`: count 0 → 1, atoms C2, C3–C8, C22, from step 2.
- `product_steps` [1, 2], no unlinked cleavages, no photon steps, element counts unchanged (C32H32 → C32H32 overall).

## The mechanism in words

1. **Initiation.** On heating in the dark with no O₂, a small fraction of backbone CH₂–CH(Ph) bonds homolyse thermally, giving two macroradicals (a benzylic one and a primary CH₂• one).
2. **Depropagation (unzipping).** The benzylic macroradical performs a β-scission: its unpaired electron pairs with the C–CH₂ bond to make the styrene double bond, while the bond from that CH₂ to the next benzylic carbon breaks, moving the radical to the next benzylic position. Repeating this cycle peels off styrene until the radical is quenched.
3. **Termination** (not executed here): radical–radical recombination, disproportionation, or H-abstraction from the polymer.

## Limits and unchecked items

- The engine verified bonds, electron/unpaired bookkeeping, charge and the declared endpoints only. It did not test any barrier, cage escape, diffusion in the melt, molar-mass distribution, or yields; no DFT was run, so no barrier is claimed. Spin coupling of the radical pair in step 1 is left unassigned by the engine.
- Data I hold elsewhere (barrierless O₂ capture of alkyl radicals; O–O homolysis of dialkyl peroxides) concerns other systems and was not used as evidence.
- Only one unzipping turn was executed; the primary radical mol_2 (C1•) was left unquenched, and 3 expansions at s1/s2/s4 were structural setup, not chemical steps. Alternative routes (e.g. chain-end initiation at a defect, or intermolecular H transfer) were not tested and are not excluded.

<details>
<summary>Starting pool, declared endpoint and event ledger</summary>

### Starting pool

Submitted SMILES · `[*:1]CC(c1ccccc1)[*:2]`

Mapped structures in the initial material pool

`*[CH2:1][CH:2](*)[c:3]1[cH:4][cH:5][cH:6][cH:7][cH:8]1`

### Modelling assumptions

Assume a regular linear polystyrene chain with repeat -CH2-CH(Ph)-; tacticity and molecular-weight distribution are unspecified.

The stated dark, oxygen-free heating is treated as purely thermal, with no oxygen, water, initiator, catalyst, or other additives supplied.

### Declared endpoint

- cleaved · `[CH:1](c2ccccc2)-[CH2:2]`
- free · `C=Cc1ccccc1`

### Event ledger

1. **Homolysis ↔ recombination** · Break C1–C2 · C1 unpaired e⁻ 0→1 · C2 unpaired e⁻ 0→1
2. **Radical 3-centre relay** · C2–C22 1→2 · Break C21–C22 · C2 unpaired e⁻ 1→0 · C21 unpaired e⁻ 0→1

</details>
