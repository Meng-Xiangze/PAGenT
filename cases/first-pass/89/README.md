# Case 89

[All questions](../README.md) · [Operation record](record.json)

**reported** · declared target matched · 8 requests

## Original question

Polyethylene is present with 2-hydroxybenzophenone in unlimited supply, under UV light, under nitrogen, without oxygen. Propose a plausible elementary pathway in which 2-hydroxybenzophenone absorbs one photon and returns to the ground state, with no chemical change to the molecule itself and no chemical change to the polyethylene chain.

## Starting pool

Submitted SMILES · `[*:1]CC[*:2].Oc1ccccc1C(=O)c1ccccc1`

Mapped structures in the initial material pool

`*[CH2:1][CH2:2]*`

`[O:3]([c:4]1[cH:5][cH:6][cH:7][cH:8][c:9]1[C:10](=[O:11])[c:12]1[cH:13][cH:14][cH:15][cH:16][cH:17]1)[H:18]`

### Modelling assumptions

The polyethylene chain is represented by its regular -CH2CH2- repeat and no chain atom takes part in this photophysical cycle.

Nitrogen is an inert atmosphere and does not participate; no oxygen and no water are present, so no intermolecular proton donor/acceptor and no charge-stabilizing polar medium exist.

One absorbed UV photon drives one cycle of 2-hydroxybenzophenone; the radiationless relaxation of the excited tautomer to its own ground state is not a bond-edit step in the rule library and is not represented separately.

The transient keto/quinonoid tautomer is written as its neutral Lewis structure rather than as a zwitterion because the medium offers no stabilization of separated charges.

## Retained pathway

![Retained steps](path.svg)

Each row shows the participating species. The engine checked these edits against the material pool. It did not establish kinetics, chemical preference or agreement with the original question.

1. **Closed-shell 3-centre relay** · O3–C4 1→2 · Break O3–H18 · C4–C5 2→1 · C5–C6 1→2 · C6–C7 2→1 · C7–C8 1→2 · C8–C9 2→1 · C9–C10 1→2 · C10–O11 2→1 · Form O11–H18

2. **Closed-shell 3-centre relay** · O3–C4 2→1 · Form O3–H18 · C4–C5 1→2 · C5–C6 2→1 · C6–C7 1→2 · C7–C8 2→1 · C8–C9 1→2 · C9–C10 2→1 · C10–O11 1→2 · Break O11–H18

### Declared endpoint

- same · `True`
- present · `Oc1ccccc1C(=O)c1ccccc1`

## Computation

no new calculation

## First answer

A plausible pathway is a reversible excited-state intramolecular proton-transfer (ESIPT) cycle of 2-hydroxybenzophenone, leaving both the stabilizer and polyethylene chemically unchanged.

### Proposed cycle

1. **UV absorption and intramolecular proton transfer.**\
   2-Hydroxybenzophenone absorbs one photon. Its phenolic O3–H18 and carbonyl O11 are already close enough for an intramolecular hydrogen bond: the sampled O3···O11 distance is 2.61 Å. On the excited surface, H18 transfers from O3 to O11. In the nonpolar polyethylene/nitrogen medium, where separated ions would be poorly stabilized, this is represented as proton motion coupled to a concerted π-bond rearrangement rather than a persistent zwitterion.

   Verified atom changes:
   - O3–H18 breaks; O11–H18 forms.
   - O3–C4 order 1→2.
   - C4–C5 2→1, C5–C6 1→2, C6–C7 2→1, C7–C8 1→2, C8–C9 2→1.
   - C9–C10 1→2; C10–O11 2→1.

   The resulting transient is the neutral keto/quinonoid tautomer, with no formal charges or unpaired electrons.

2. **Reverse proton transfer and return to the ground state.**\
   The transient tautomer relaxes and H18 returns from O11 to O3, with the π system shifting back:
   - O11–H18 breaks; O3–H18 forms.
   - O3–C4 2→1; C4–C5 1→2; C5–C6 2→1; C6–C7 1→2; C7–C8 2→1; C8–C9 1→2; C9–C10 2→1; C10–O11 1→2.

   This regenerates ground-state 2-hydroxybenzophenone. The acquired electronic energy is dissipated nonradiatively to the surroundings.

### Verification and limits

The recorded path contains **2 committed steps**, **0 expansions**, **0 supplemental supplies**, **0 withdrawals**, and **0 rejected step checks**. The photon cap and recorded absorption are both **1**. `confirm_path` succeeded: the original 2-hydroxybenzophenone structure is matched after the cycle, and the polyethylene chain was never edited.

The engine verified bond and electron bookkeeping and the declared endpoint. It did **not** verify photon absorption, excited-state surfaces, barriers, tautomer lifetime, or radiationless-decay rate; these remain mechanistic assumptions. The engine also does not exclude alternative photophysical routes such as direct radiationless decay without a proton-transfer excursion.
