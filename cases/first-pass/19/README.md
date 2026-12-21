# Case 19

[All questions](../README.md) · [Operation record](record.json)

**reported** · declared target matched · 9 requests

## Original question

A copolymer of acrylonitrile and itaconic acid, with one itaconic acid unit followed by two acrylonitrile units along the chain, is heated in the dark without oxygen. Propose a plausible elementary pathway in which the carboxylic acid group of the itaconic acid unit reacts with the nitrile group of the neighbouring acrylonitrile unit and forms a six-membered ring that contains a C=N bond. The six-membered ring with the C=N bond must still be in the polymer at the end.

## Starting pool

Submitted SMILES · `[*:1]CC(C(=O)O)(CC(=O)O)CC(C#N)CC(C#N)[*:2]`

Mapped structures in the initial material pool

`*[CH2:1][C:2]([C:3](=[O:4])[O:5][H:18])([CH2:6][C:7](=[O:8])[O:9][H:19])[CH2:10][CH:11]([C:12]#[N:13])[CH2:14][CH:15](*)[C:16]#[N:17]`

### Modelling assumptions

The stated sequence is represented as a finite chain window with * continuations at both ends; the rest of the polymer is unspecified.

Dark heating is taken as thermal with photons = 0 and no O2 present.

## Retained pathway

![Retained steps](path.svg)

Each row shows the participating species. The engine checked these edits against the material pool. It did not establish kinetics, chemical preference or agreement with the original question.

1. **4-centre cyclic concerted** · Form O5–C12 · Break O5–H18 · C12–N13 3→2 · Form N13–H18

2. **6-centre cyclic concerted** · Break C3–O5 · Form C3–N13 · Form O5–H19 · Form O9–H18 · Break O9–H19 · Break N13–H18

### Declared endpoint

- chain · `{'ring_size': 6, 'path': 'C=N', 'from_groups': ['C(=O)[OH]', 'C#N']}`

## Computation

no new calculation

## First answer

## Verified pathway

The proposed thermal, dark, oxygen-free pathway has **two accepted elementary steps** and is tracked entirely within one polymer molecule. The six-membered C=N-containing ring remains attached to the polymer at the end.

1. **Intramolecular addition across the neighbouring nitrile.**\
   The directly attached itaconic-acid carboxyl group adds across the first acrylonitrile nitrile:
   - O5–H18 breaks and O5–C12 forms;
   - C12≡N13 is reduced to C12=N13;
   - N13–H18 forms.

   This closes the first six-membered ring containing O5, C3, C2, C10, C11, and C12. The intermediate is neutral and has an exocyclic C12=N13–H unit.

2. **Ring rearrangement through the neighbouring carboxylic acid relay.**\
   The second carboxylic acid of the itaconic-acid unit acts as a neutral proton relay rather than allowing a tight direct N–H/O–C exchange or separated ions:
   - N13–C3 forms and C3–O5 breaks;
   - N13–H18 transfers to O9;
   - O9–H19 transfers to O5.

   The O-containing ring therefore opens and is replaced by the six-membered ring **C3–C2–C10–C11–C12–N13**. Its C12=N13 bond remains double. O5 remains attached to C12 as an OH group, C3 retains its C=O4 carbonyl, and the second carboxyl group is regenerated after the hydrogen exchange. All atoms remain neutral, with zero unpaired electrons.

## Endpoint verification

`confirm_path` returned **confirmed** with `endpoint_verified: true`. The required chain motif matched ring atoms **2, 3, 10, 11, 12, 13**, including the six-membered ring and its ring C=N bond. Both accepted steps feed the product. The polymer continuation sites on atoms 1 and 15 remain intact, so the ring is retained in the polymer.

## Accounting and limitations

- Operations: **2 accepted steps, 0 expansions, 0 added supplies, 1 withdrawn pending check, 0 rejected step checks**.
- The withdrawal was simply an uncommitted proposal discarded before the accepted relay step; it is not a rejection, and no rejected check occurred.
- No water, oxygen, photon, or additional molecule was introduced; `photons = 0` in the dark.
- The engine checked connectivity, atom/charge balance, radical bookkeeping, and the declared ring target. It did not calculate a barrier. Sampled conformers showed plausible approach distances (about 3.5 Å for C3···N13 and 3.2 Å for O5···O9), but these are geometric clues only, not transition-state energies. Local DFT and saddle-point calculations were not performed, so the relative barrier and the possible superiority of other routes remain unverified.
