# Case 82

[All questions](../README.md) · [Operation record](record.json)

**reported** · declared target matched · 8 requests

## Original question

A polyethylene chain containing one isolated in-chain ketone group, –CH2–C(=O)–CH2–, is irradiated with UV light in air. Oxygen is in unlimited supply. Propose a plausible elementary pathway that forms superoxide anion (O₂•⁻). The superoxide anion must be present at the end.

## Starting pool

Submitted SMILES · `[*]CC(=O)C[*].[O]=[O]`

Mapped structures in the initial material pool

`*[CH2:1][C:2](=[O:3])[CH2:4]*`

`[O:5]=[O:6]` · X3Sigma_g-

### Modelling assumptions

The window [*]CC(=O)C[*] represents one isolated in-chain ketone in polyethylene; the unmarked terminal continuations are open sites on the two flanking CH2 carbons, corresponding to –CH2–C(=O)–CH2– within the chain.

Air supplies ground-state O2 in unlimited amount; no finite photon dose is specified.

## Retained pathway

![Retained steps](path.svg)

Each row shows the participating species. The engine checked these edits against the material pool. It did not establish kinetics, chemical preference or agreement with the original question.

1. **Homolysis ↔ recombination** · C2–O3 2→1 · C2 unpaired e⁻ 0→1 · O3 unpaired e⁻ 0→1

2. **Single-electron transfer** · O5–O6 2→1 · C2 charge 0→1 · C2 unpaired e⁻ 1→0 · O5 charge 0→-1 · O6 unpaired e⁻ 0→1 · O5–O6 triplet→∅

### Declared endpoint

- present · `[O-][O]`

## Computation

no new calculation

## First answer

## Confirmed pathway (2 accepted elementary steps)

**Pool:** one in-chain ketone window `[*]CH₂–C(=O)–CH₂[*]` (mol_1) plus ground-state triplet O₂ (mol_2, written `O=O`, `X3Sigma_g-`, unlimited air supply).

**Step 1 — UV excitation of the ketone carbonyl (n→π\*), recorded as one absorbed photon.**\
Rule `primitive.homolysis_recombination`, roles a = C2 (carbonyl carbon), b = O3 (carbonyl oxygen).\
Verified change: **C2–O3 bond order 2 → 1**, with one unpaired electron on C2 and one on O3. The ketone is now the excited carbonyl diradical `·C2–O3·` (a single-bonded C–O pair). This is the chromophore step the question's UV irradiation supplies.

**Step 2 — Single-electron transfer from the excited ketone to O₂.**\
Rule `primitive.single_electron_transfer`, donor = C2, acceptor = O5.\
Verified changes on the two products:
- **C2:** radical 1 → 0, formal charge 0 → **+1**;
- **O5:** formal charge 0 → **−1**, unpaired 0 → 0;
- **O6:** unpaired 0 → **+1 electron count change 0 → 1** (i.e. one unpaired electron now resides on O6);
- **O5–O6 bond order 2 → 1**.

The resulting O₂ unit (mol_5) is O5(−)–O6•: a **single-bonded O₂ with one unpaired electron and charge −1**, which is exactly superoxide, O₂•⁻. It is present at the end of the confirmed path. The other product, mol_4, is the ketone-derived radical cation C2(+1)–O3• (carbonyl carbon electron-deficient, oxygen carrying the remaining unpaired electron). Net charge is conserved: +1 + (−1) = 0. The two open chain sites s1 and s2 (the original –CH₂–C(=O)–CH₂– connections) are intact; no chain scission, no expansion and no added supply occurred.

**Endpoint check:** `confirm_path` confirmed `endpoint_verified: true`; the required “superoxide anion must be present at the end” matched the present species `[O][O-]` (one occurrence after the steps, none before).

**Operation counts:** 2 steps, 0 expansions, 0 supplies, 0 withdrawals, 0 rejected step checks.

## What the engine did **not** verify

- `light.absorption_verified: false` and `electronic_evolution_verified: false`: the photon count (1) is recorded as a hypothesis for the n→π\* absorption, but the engine does not compute whether the ketone absorbs at the irradiated wavelength or the excited-state lifetime.
- No barrier or rate calculation was performed for either step. The pathway is a plausible elementary sequence in air, not a proven kinetic route.
- Spin coupling after step 1 and after step 2 is left unassigned (“spin coupling on 2,3 / 3,6 unassigned”). The overall spin and cage behaviour of the radical-cation/superoxide pair were not evaluated.
- The charge-separated pair C2(+1)–O3• / O₂•⁻ in the gas phase is a high-energy species; the engine checks charge and electron bookkeeping and the declared endpoint, not its stability or lifetime. In a real polymer/air environment a nearby donor or the polymer itself could neutralise the radical cation, but that is outside the confirmed path.
- Alternative routes (for example Norrish type I α-cleavage giving acyl + alkyl radicals followed by O₂ addition or electron transfer, or excited-state energy transfer to give ¹O₂ then electron transfer) were not tested, so the engine does not exclude them.

No step was withdrawn and no proposed step was rejected; the two-step path was accepted as written and the declared structural endpoint is satisfied.
