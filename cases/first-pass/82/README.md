# Case 82

[All questions](../README.md) · [Operation record](record.json)

**reported** · declared target matched · 8 requests

## Original question

A polyethylene chain containing one isolated in-chain ketone group, –CH2–C(=O)–CH2–, is irradiated with UV light in air. Oxygen is in unlimited supply. Propose a plausible elementary pathway that forms superoxide anion (O₂•⁻). The superoxide anion must be present at the end.

## Starting pool

Submitted SMILES · `*CC(=O)C*.O=O`

Mapped structures in the initial material pool

`*[CH2:1][C:2](=[O:3])[CH2:4]*`

`[O:5]=[O:6]` · X3Sigma_g-

### Modelling assumptions

The polyethylene backbone is saturated and contains exactly one isolated in-chain ketone, with no other defects or specified end groups.

The minimal drawn window *CC(=O)C* preserves the ketone's two methylene neighbors and represents continuation of the PE chain at both ports.

Air supplies ordinary triplet dioxygen O=O in abundance; no water or protic medium is specified.

The superoxide product is assumed to be observable as O2•− rather than being immediately protonated or otherwise irreversibly consumed.

The UV dose is unspecified beyond continuous illumination, so no finite photon cap is imposed.

## Retained pathway

![Retained steps](path.svg)

Each row shows the participating species. The engine checked these edits against the material pool. It did not establish kinetics, chemical preference or agreement with the original question.

1. **Homolysis ↔ recombination** · Break C1–C2 · C1 unpaired e⁻ 0→1 · C2 unpaired e⁻ 0→1

2. **Single-electron transfer** · C2–O3 2→3 · O5–O6 2→1 · C2 unpaired e⁻ 1→0 · O3 charge 0→1 · O5 charge 0→-1 · O6 unpaired e⁻ 0→1 · O5–O6 triplet→∅

### Declared endpoint

- free · `[O-][O]`

## Computation

no new calculation

## First answer

**Proposed pathway (structurally confirmed in the pool):**

1. **UV-driven Norrish type I α-cleavage of the in-chain ketone.**\
   The ketone C1–C2 bond is homolytically broken. In the numbered pool:
   - **C1** becomes the chain-end alkyl radical (C1–C2 1→0; C1 unpaired electron 0→1).
   - **C2** becomes the acyl radical, still bonded to O3 and C4 (C2 unpaired electron 0→1).\
   This is a genuine chain scission at the ketone.

2. **Electron transfer from the acyl radical to triplet O₂.**\
   One electron from the acyl radical C2 is transferred to oxygen atom O5 of the O₂ molecule:
   - C2 loses its unpaired electron and becomes the acylium center; the C2–O3 bond is represented as the standard acylium resonance C≡O⁺, with the positive charge on O3.
   - O5 receives the electron, acquires formal charge −1, and its radical is paired.
   - The O5–O6 bond is reduced to a single bond, leaving O6 as the remaining radical.\
   The resulting O₂ fragment is **[O⁻][O•]**, i.e. superoxide **O₂•⁻**.

**Confirmed endpoint:** the free species `[O-][O]` was verified as present at the end, before 0 and after 1, using atoms 5 and 6. The path contains **2 accepted steps**, **0 expansions**, **0 supplements**, **0 withdrawals**, and **0 rejected step checks**.

**Important qualifications:**\
- The engine verifies bond changes, electron bookkeeping and the declared endpoint; it does **not** establish that photoexcitation or the excited-state α-cleavage surface was actually accessed. One photon was recorded, but absorption and electronic evolution remain unverified.
- Electron transfer from an acyl radical to O₂ is structurally consistent, but in isolated gas phase it may be strongly endergonic; cage/ion-pair stabilization in the polymer or condensed phase would matter. No barrier was calculated here, and the engine does not exclude competing H-abstraction/peroxyl pathways.
- Spin coupling of the geminate radicals and the triplet-O₂/superoxide electronic evolution are not resolved by this structural check.
- No water or protic medium was included, so the pathway terminates at superoxide rather than hydroperoxyl.
