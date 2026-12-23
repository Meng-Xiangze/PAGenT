# 95 · Electron-beam degradation of PTFE

[All cases](../README.md)  ·  [Operation record](record.json)  ·  [← 94](../94/README.md)

**Answered** · declared target matched · 13 requests

## Original question

Polytetrafluoroethylene (PTFE) is irradiated with an electron beam in the absence of oxygen. Propose a plausible pathway that accounts for fluoride ion release, main-chain scission and formation of a terminal perfluorovinyl group on a polymer fragment.

## Retained pathway

![Retained events in sequence](path.svg)

Brackets with ‡ show proposed bond changes. Electronic labels describe the proposed states.

## First answer

A structurally verified three-step pathway has the path ID `7242c6590034` and was confirmed against the requested endpoint.

**Mechanism**

1. **Main-chain ionization and scission.**\
   Electron-beam ionization removes an electron from the C1–C5 main-chain bond. The engine records:
   - C1–C5 bond broken (order 1 → 0),
   - C1 becomes cationic,
   - C5 becomes a radical,
   - one electron is emitted.\
   This is step 1 and directly supplies the main-chain cleavage.

2. **Beta-fluorine elimination to form the perfluorovinyl end group.**\
   The C5 radical is adjacent to C8–F7. A three-centre radical relay:
   - forms C5=C8 (bond order 1 → 2),
   - breaks C8–F7,
   - quenches the C5 radical and creates an F7 radical.\
   The resulting polymer-bound fragment contains the verified sequence\
   **–C11(F)₂–C8(F)=C5(F)₂**, i.e. a terminal **–CF=CF₂** group. This is step 2.

3. **Fluoride formation.**\
   The emitted electron from step 1 is captured by the isolated F7 radical. F7 becomes closed-shell **F⁻**. This is step 3 and accounts for fluoride release without introducing an external electron source.

**What was checked**

- `confirm_path` returned **confirmed**, `endpoint_verified: true`.
- Cleaved requirement matched the broken C1–C5 bond at step 1.
- Vinyl chain motif matched the fragment containing atoms 4, 5, 6, 8, 9, 10, 11 and 12.
- Free-product requirement matched one **F⁻** (atom 7) formed only after step 3.
- All three committed steps are linked to the final products.
- Operation counts: **3 steps, 3 chain expansions, 0 supplies, 0 withdrawals, 0 rejected step checks**. The emitted electron balance is closed: one emitted, one captured, **0 remaining**.

**Limits of what was established**

The calculation verifies atom connectivity, bond changes, charge and electron bookkeeping only. It does **not** establish activation barriers, reaction rates, product yields, radical-pair spin, or surface-crossing probabilities. A C1-containing carbocation fragment remains as the charge-balancing partner to F⁻ in the model; no counterion, proton trap, or secondary neutralization was specified. The choice of C1–C5 scission is representative of an ideal linear PTFE chain, and the two fluorine atoms on the relevant CF₂ units are chemically equivalent in the ideal chain.

<details>
<summary>Starting pool, declared endpoint and event ledger</summary>

### Starting pool

Submitted SMILES · `[*:1]C(F)(F)[*:2]`

Mapped structures in the initial material pool

`*[C:1](*)([F:2])[F:3]`

### Modelling assumptions

PTFE is modeled as an ideal linear polytetrafluoroethylene chain with -CF2- as the shortest repeat and C-C as the inter-repeat junction.

The irradiation is by an external electron beam in the absence of oxygen; no O2, water, or other additive is supplied.

A representative main-chain C-C scission event is considered; the released fluoride is recorded as free F- without specifying a counterion or proton trap.

The terminal perfluorovinyl group is represented as a polymer-bound -CF=CF2 unit, with the vinyl carbon single-bonded to a backbone CF2 carbon.

### Declared endpoint

- cleaved · `[C&X4:1](-F)(-F)-[C&X4:2](-F)-F`
- free · `[F-]`
- chain · `[C&X4](-F)(-F)-[C&X3](-F)=[C&X3](-F)-F`

### Event ledger

1. **Ionization · e⁻ out** · Break C1–C5 · C1 charge 0→1 · C5 unpaired e⁻ 0→1
2. **Radical 3-centre relay** · C5–C8 1→2 · Break F7–C8 · C5 unpaired e⁻ 1→0 · F7 unpaired e⁻ 0→1
3. **Electron capture · e⁻ in** · Electron from step 1 · F7 charge 0→-1 · F7 unpaired e⁻ 1→0

</details>
