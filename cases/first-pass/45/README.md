# Case 45

[All questions](../README.md) · [Operation record](record.json)

**reported** · declared target matched · 14 requests

## Original question

An unoxidized polyethylene article is kept in heated air next to an unlimited supply of tert-butyl hydroperoxide. Propose a plausible elementary pathway by which tert-butyl hydroperoxide leads to a hydroperoxide group on the polyethylene chain.

## Starting pool

Submitted SMILES · `[*:1]CC[*:2].O=O.CC(C)(C)OO`

Mapped structures in the initial material pool

`*[CH2:1][CH2:2]*`

`[O:3]=[O:4]` · X3Sigma_g-

`[CH3:5][C:6]([CH3:7])([CH3:8])[O:9][O:10][H:11]`

### Modelling assumptions

The polyethylene article is represented as a regular linear -CH2-CH2- chain with open continuation at both ends; chain branching, additives, and prior oxidation are omitted.

The unlimited tert-butyl hydroperoxide supply is represented by one explicit parent molecule; additional molecules may be supplied as the pathway requires.

Heated air supplies O2 as written; no bulk water or other medium is assumed.

No temperature, pressure, light/dark state, or dose of photons was specified.

## Retained pathway

![Retained steps](path.svg)

Each row shows the participating species. The engine checked these edits against the material pool. It did not establish kinetics, chemical preference or agreement with the original question.

1. **Homolysis ↔ recombination** · Break O9–O10 · O9 unpaired e⁻ 0→1 · O10 unpaired e⁻ 0→1

2. **Radical 3-centre relay** · Form O9–H21 · C2 implicit H 2→1 · C2 unpaired e⁻ 0→1 · O9 unpaired e⁻ 1→0

3. **Homolysis ↔ recombination** · Form C2–O3 · O3–O4 2→1 · C2 unpaired e⁻ 1→0 · O4 unpaired e⁻ 0→1 · O3–O4 triplet→∅

4. **Radical 3-centre relay** · Form O4–H20 · Break O19–H20 · O4 unpaired e⁻ 1→0 · O19 unpaired e⁻ 0→1

### Declared endpoint

- chain · `[C&H2]-[C&H1](-[C&H2])-O-O-[#1]`

## Computation

no new calculation

## First answer

A plausible radical-chain pathway is:

1. **Initiation — TBHP O–O homolysis**\
   \[
   \mathrm{(CH_3)_3C{-}O{-}OH \rightarrow (CH_3)_3C{-}O^\bullet + {}^\bullet OH}
   \]
   This is a reasonable thermal initiation mode for heated tert-butyl hydroperoxide.

2. **Hydrogen abstraction from polyethylene**\
   The *tert*-butoxy radical abstracts a secondary H from the chain:
   \[
   \mathrm{PE{-}CH_2{-}H + (CH_3)_3C{-}O^\bullet
   \rightarrow PE{-}CH^\bullet + (CH_3)_3C{-}OH}
   \]

3. **O₂ capture**\
   The secondary carbon radical adds triplet O₂ to make a chain peroxyl radical:
   \[
   \mathrm{PE{-}CH^\bullet + O_2 \rightarrow PE{-}CH{-}OO^\bullet}
   \]

4. **Hydroperoxide formation by chain transfer**\
   The chain peroxyl radical abstracts the O–H hydrogen from another TBHP molecule:
   \[
   \mathrm{PE{-}CH{-}OO^\bullet + (CH_3)_3C{-}OOH
   \rightarrow PE{-}CH{-}OOH + (CH_3)_3C{-}OO^\bullet}
   \]
   The resulting *tert*-butyl peroxyl radical can continue the radical chain by abstracting another chain H, while the unlimited TBHP supply replenishes the O–H donor.

The verified atom changes were:

- TBHP O9–O10 bond broken, giving O9 and O10 radicals.
- H21 transferred from polyethylene carbon C2 to O9, forming *tert*-butanol and a C2 radical.
- C2–O3 formed; O3–O4 order changed **2→1**, leaving the unpaired electron on O4. This gave the chain peroxyl radical.
- H20 transferred from the second TBHP molecule’s O19–H20 bond to O4, forming the chain hydroperoxide O4–H20 and putting the radical on O19.

The final chain contains\
\[
\mathrm{{-}CH_2{-}CH(OOH){-}CH_2{-}}
\]
with C2 as the substituted secondary carbon. The endpoint check matched atoms 1, 2, 3, 4 and 12, and `confirm_path` returned **confirmed**. Operation counts were 4 steps, 1 chain expansion, 1 added reagent molecule, 0 withdrawals and 0 rejected checks.

Limits: the engine verifies connectivity, bond orders, electron bookkeeping and the declared target, not activation barriers or absolute rates. Spin coupling after O–O homolysis was left unassigned. Alternative initiation or hydrogen-donor routes were not excluded; this is a standard and chemically plausible radical mechanism consistent with heated air and excess TBHP.
