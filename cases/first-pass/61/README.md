# Case 61

[All questions](../README.md) · [Operation record](record.json)

**reported** · declared target matched · 5 requests

## Original question

An aliphatic polydisulfide with the backbone repeat –CH2CH2–S–S– is irradiated with UV light under nitrogen, with no O2. Propose a plausible elementary pathway in which a backbone S–S bond is cleaved and forms sulfur-centered radical chain ends.

## Starting pool

Submitted SMILES · `[*:1][CH2:1][CH2:2][S:3][S:4][*:2]`

Mapped structures in the initial material pool

`*[CH2:1][CH2:2][S:3][S:4]*`

### Modelling assumptions

The material is treated as a regular linear chain of –CH2CH2–S–S– repeats joined through C–S bonds between repeats.

Nitrogen is an inert atmosphere; no O2, oxygen species, or water participates.

UV irradiation is recorded as illumination with an unspecified photon dose.

## Retained pathway

![Retained steps](path.svg)

Each row shows the participating species. The engine checked these edits against the material pool. It did not establish kinetics, chemical preference or agreement with the original question.

1. **Homolysis ↔ recombination** · Break S3–S4 · S3 unpaired e⁻ 0→1 · S4 unpaired e⁻ 0→1

### Declared endpoint

- cleaved · `[S:1]-[S:2]`
- chain · `[S&H0&v1]`

## Computation

no new calculation

## First answer

## Mechanism (one committed step, path confirmed)

**Reactant pool (established, n = 1):** one repeat window `[*:1]CH2(1)–CH2(2)–S(3)–S(4)[*:2]`, C₂H₄S₂, all closed-shell, S3–S4 single bond, no O₂ present, illumination recorded with no photon cap.

**Step 1 — homolysis of the backbone S–S bond** (`primitive.homolysis_recombination`, forward, roles a = S3, b = S4)

- Bond change in the accepted edit: **S3–S4, order 1 → 0** (one σ bond broken; no π bonds involved, no ring opened, no chain bond touched).
- Electron bookkeeping: both S atoms go from 0 → 1 unpaired electron; net unpaired 0 → +2; net formal charge stays 0; element counts C₂H₄S₂ conserved. One molecule splits into two fragments.
- Product fragments: **mol_2** = ·S(3)–CH₂–CH₂–[*:1] and **mol_3** = ·S(4)–[*:2], i.e. a thiyl radical at each new chain end — exactly the requested "sulfur-centered radical chain ends".
- Step facts report a two-centre, open-chain TS on (S3, S4), no hypercoordination, no rings. That is the expected shallow σ* surface for a weak S–S bond.

**Why this step and not something else:** the backbone S–S bond is a weak σ bond whose σ* is the chromophore accessed by UV light; the recorded absorption (1 photon, hypothesis only) is booked on this bond-cleaving step. Under N₂ with no O₂, no radical trap or electron acceptor is available, so simple homolysis is the only bond-making/bond-breaking event needed; there is no proton to move and no polar partner, so no polar_3center relay or ion pair was considered. The engine does not rank alternatives, so "plausible" rests on the bond being the one photon-accessible σ bond here, not on an engine-exclusion argument.

**Endpoint verification:** cleaved check `[S:1]-[S:2]` matched with broken bond atoms [3,4] (not across units); chain check `[S&H0&v1]` matched on atom 3. One linked product step, no unlinked cleavages, no unlinked photon steps. Operations: 1 step, 0 expansions, 0 supplements, 0 withdrawals, 0 rejected checks.

**Unresolved / not verified**

- Photon absorption was recorded but is not verified by the engine; excited-state accessibility and any surface crossing are not checked.
- The spin coupling of the two unpaired electrons (geminate singlet radical pair vs. free triplet-like thiyls) is left unassigned by the step; whether the pair escapes the cage or recombines is a medium/cage question the engine does not decide.
- No barrier was computed; I ran no DFT. An ordering such as "homolysis beats any competing channel" is not established here.
- Only the declared repeat window was modeled; subsequent cage recombination (the microscopic reverse) or chain-transfer to a neighbouring S–S would need separate steps beyond the asked endpoint.
