# Case 89

[All questions](../README.md) · [Operation record](record.json)

**reported** · declared target matched · 7 requests

## Original question

Polyethylene is present with 2-hydroxybenzophenone in unlimited supply, under UV light, under nitrogen, without oxygen. Propose a plausible elementary pathway in which 2-hydroxybenzophenone absorbs one photon and returns to the ground state, with no chemical change to the molecule itself and no chemical change to the polyethylene chain.

## Starting pool

Submitted SMILES · `[*:1]CC[*:2].Oc1ccccc1C(=O)c1ccccc1`

Mapped structures in the initial material pool

`*[CH2:1][CH2:2]*`

`[O:3]([c:4]1[cH:5][cH:6][cH:7][cH:8][c:9]1[C:10](=[O:11])[c:12]1[cH:13][cH:14][cH:15][cH:16][cH:17]1)[H:18]`

### Modelling assumptions

The inert atmosphere is nitrogen and oxygen is absent.

The polyethylene is represented as one complete -CH2-CH2- repeat unit with open continuations, the smallest periodic window.

One molecule of 2-hydroxybenzophenone represents the unlimited supply; no net chemical consumption is required.

UV excitation is treated as absorption of one photon by 2-hydroxybenzophenone, with all subsequent relaxation returning the same molecular graph to the ground state.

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

## Proposed photophysical–mechanistic cycle

This is an **excited-state intramolecular proton-transfer (ESIPT) cycle** of 2-hydroxybenzophenone, followed by reverse ground-state proton transfer and nonradiative energy dissipation. It leaves both 2-hydroxybenzophenone and polyethylene chemically unchanged.

### 1. Photon absorption and intramolecular proton transfer

The phenolic O3–H18 and carbonyl C10=O11 form a six-membered intramolecular hydrogen-bonding arrangement; the sampled O3···O11 distances were 2.61 Å before the first transfer (and 2.58 Å before the reverse transfer). These are geometry estimates only, not barriers.

One photon is recorded at the first graph-changing step. In the excited-state manifold, H18 transfers from O3 to O11, accompanied by conjugated π reorganization:

- Break O3–H18; form O11–H18.
- O3–C4: 1 → 2
- C4–C5: 2 → 1
- C5–C6: 1 → 2
- C6–C7: 2 → 1
- C7–C8: 1 → 2
- C8–C9: 2 → 1
- C9–C10: 1 → 2
- C10–O11: 2 → 1

The relay alone would produce an O3⁻/O11⁺ contact form; the accompanying π rearrangement neutralizes it, giving a closed-shell, neutral keto tautomer with O11–H18.

### 2. Return to the ground state and reverse proton transfer

After nonradiative decay back to the ground-state keto tautomer, H18 returns from O11 to O3, and the π system reverses:

- Break O11–H18; form O3–H18.
- O3–C4: 2 → 1
- C4–C5: 1 → 2
- C5–C6: 2 → 1
- C6–C7: 1 → 2
- C7–C8: 2 → 1
- C8–C9: 1 → 2
- C9–C10: 2 → 1
- C10–O11: 1 → 2

This restores the exact original 2-hydroxybenzophenone graph, including H18 on O3 and the original alternating bond orders. The electronic energy is released nonradiatively as heat in the nitrogen/inert polymer environment.

## What the verified path establishes

- **Steps accepted:** 2
- **Photon cap/recorded:** 1/1
- **Endpoint checks:** 2-hydroxybenzophenone is still present; the final molecular graph and count are identical to the starting material.
- **Polyethylene:** no atom, bond, radical, charge, or open-site change was made; the chain is untouched.
- **Net release or consumption:** none.
- **Expansions / supplies / withdrawals / rejected step checks:** 0 / 0 / 0 / 0.

## Caveats

The engine verified atom connectivity, charge and electron bookkeeping, the single-photon count, and restoration of the same structure. It explicitly reports **`absorption_verified: false`** and **`electronic_evolution_verified: false`**. Thus the excited-state ESIPT and ground-state reverse transfer are a plausible mechanistic proposal, not a computed excited-state surface or barrier calculation. It also does not exclude a direct internal-conversion route without ESIPT.
