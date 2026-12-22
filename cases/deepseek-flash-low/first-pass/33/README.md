# 33 · PMMA side-chain saponification

[All cases](../README.md)  ·  [Operation record](record.json)  ·  [← 32](../32/README.md)  ·  [34 →](../34/README.md)

**Answered** · declared target matched · 10 requests

## Original question

Poly(methyl methacrylate) is immersed in aqueous sodium hydroxide. Propose a plausible elementary pathway by which hydroxide hydrolyzes a methyl ester side group and releases free methanol, leaving a carboxylate group on the polymer. Free methanol must be present at the end.

## Retained pathway

![Retained events in sequence](path.svg)

Brackets with ‡ show proposed bond changes. Electronic labels describe the proposed states.

## First answer

A plausible verified pathway is the conventional base-promoted ester hydrolysis (saponification) sequence. It uses the numbered atoms from the pool:

1. **Hydroxide addition to the ester carbonyl.**\
   O9 of hydroxide attacks carbonyl carbon C3. The C3=O4 π bond becomes a C3–O4 single bond.\
   - Formed: C3–O9\
   - Changed: C3–O4, 2 → 1\
   - Charge: O9(−1) → 0; O4(0) → −1\
   This gives a tetrahedral oxyanion intermediate.

2. **Collapse of the tetrahedral intermediate with loss of methoxide.**\
   The O4 oxyanion reforms the C3=O4 carbonyl, and the C3–O5 ester bond breaks.\
   - Changed: C3–O4, 1 → 2\
   - Broken: C3–O5\
   - Charge: O4(−1) → 0; O5(0) → −1\
   This leaves a polymer-bound carboxylic acid, C3(=O4)–O9H, and free methoxide, CH3O5(−).

3. **Proton transfer to form methanol and carboxylate.**\
   The acidic O9–H10 hydrogen moves to methoxide O5.\
   - Formed: O5–H10\
   - Broken: O9–H10\
   - Charge: O5(−1) → 0; O9(0) → −1\
   The products are neutral methanol, CH3O5H10, and a polymer-bound carboxylate, C3(=O4)–O9(−). Na8 remains as the spectator counterion.

**Verified outcome:** The path confirmation matched all three requirements: loss of the C3–O5 ester bond in step 2, retention of the polymer carboxylate motif C2–C3(=O4)–O9(−), and net appearance of one free methanol molecule containing atoms 5, 6, and 10. The carbon skeleton carrying the carboxylate, C2, and the methyl substituent C7 remains attached to the polymer chain.

**Operation record:** Three accepted elementary steps, no chain expansions, no supplements, and no withdrawals. There was one rejected step-check, caused solely by an omitted direction field that was then supplied; it was not a chemical rejection or evidence of impossibility.

**Unchecked points:** The engine verifies connectivity, charge, radical and bond bookkeeping, but not activation barriers, solvent stabilization, or whether an alternative route such as a water-assisted proton relay is lower in energy. The direct proton transfer in step 3 is strongly favorable in aqueous base; no DFT calculation was performed here.

<details>
<summary>Starting pool, declared endpoint and event ledger</summary>

### Starting pool

Submitted SMILES · `[*:1][CH2:1][C:2]([*:2])([C:3](=[O:4])[O:5][CH3:6])[CH3:7].[Na+:8].[OH-:9]`

Mapped structures in the initial material pool

`*[CH2:1][C:2](*)([C:3](=[O:4])[O:5][CH3:6])[CH3:7]`

`[Na+:8]`

`[O-:9][H:10]`

### Modelling assumptions

The PMMA stereoregularity is unspecified, so only its constitutional repeat is represented.

One ester-bearing repeat is shown in a local window, with * marks as continuations of the same polymer chain.

Aqueous NaOH is represented by water as the explicit medium together with Na+ and OH-; methanol is not included as starting material.

### Declared endpoint

- cleaved · `[CH3:6][O:5][C:3](=[O:4])`
- chain · `C-C(-[O&-])=O`
- free · `CO`

### Event ledger

1. **Closed-shell 3-centre relay** · C3–O4 2→1 · Form C3–O9 · O4 charge 0→-1 · O9 charge -1→0
2. **Closed-shell 3-centre relay** · C3–O4 1→2 · Break C3–O5 · O4 charge -1→0 · O5 charge 0→-1
3. **Closed-shell 3-centre relay** · Form O5–H10 · Break O9–H10 · O5 charge -1→0 · O9 charge 0→-1

</details>
