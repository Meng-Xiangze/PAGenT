# Case 36

[All questions](../README.md) · [Operation record](record.json)

**reported** · declared target matched · 11 requests

## Original question

A cellulose acetate film is stored in moist air. Acetic acid has already formed. Propose a plausible elementary pathway by which that acetic acid leads to cleavage of another acetate side group, releasing a free acetic acid molecule and leaving a hydroxyl group on the chain.

## Starting pool

Submitted SMILES · `CC(=O)OC[C@H]1O[C@@H](*)[C@H](O)[C@@H](O)[C@@H]1O*.CC(=O)O.O.O=O`

Mapped structures in the initial material pool

`*[C@@H:8]1[O:7][C@H:6]([CH2:5][O:4][C:2]([CH3:1])=[O:3])[C@@H:13]([O:14]*)[C@H:11]([O:12][H:23])[C@H:9]1[O:10][H:22]`

`[CH3:15][C:16](=[O:17])[O:18][H:24]`

`[O:19]([H:25])[H:26]`

`[O:20]=[O:21]` · X3Sigma_g-

### Modelling assumptions

The representative cellulose acetate window has one C6 acetate and free C2/C3 hydroxyls; other acetate positions are treated as analogous.

Moist air is represented by one explicit water molecule and triplet O2; the film is not treated as bulk aqueous solution.

The already-formed acetic acid is separate from the polymer-bound acetate and is treated as the acid mediator.

The requested 'another acetate side group' is the polymer-bound acetate in this window.

## Retained pathway

![Retained steps](path.svg)

Each row shows the participating species. The engine checked these edits against the material pool. It did not establish kinetics, chemical preference or agreement with the original question.

1. **6-centre cyclic concerted** · C2–O3 2→1 · Form C2–O19 · Form O3–H24 · Break O18–H24 · Form O18–H25 · Break O19–H25

2. **6-centre cyclic concerted** · C2–O3 1→2 · Break C2–O4 · Break O3–H24 · Form O4–H25 · Form O18–H24 · Break O18–H25

### Declared endpoint

- cleaved · `[OX2:1]-[CX3:2](=[O])-C`
- chain · `[C&H2&X4]-[O&H1]`
- free · `CC(=O)O`

## Computation

no new calculation

## First answer

A plausible route is a two-step, neutral, acid-relayed hydrolysis. The engine accepted both elementary steps and confirmed the stored path (`path_id 34a9692c6d6b`).

### Step 1 — water addition with acetic-acid proton relay

The carbonyl of the polymer-bound acetate is attacked by water while the pre-existing acetic acid acts as a proton shuttle in a monocyclic six-centre transition structure:

- Water oxygen O19 forms a bond to acetyl carbon C2.
- The ester C2=O3 double bond becomes single.
- The acetic-acid O18–H24 bond breaks; H24 moves to O3.
- Water O19–H25 breaks; H25 moves to O18, regenerating acetic acid.

This gives a neutral tetrahedral intermediate without forming a gas-phase ion pair. Atom-level result: C2–O3 is now single, C2–O19 is newly formed, O3–H24 is present, and acetic acid is restored as O18–H25.

### Step 2 — collapse of the tetrahedral intermediate with proton transfer

The regenerated acetic acid again serves as a six-centre proton relay while the tetrahedral intermediate collapses:

- C2–O3 goes from single to double, restoring the carbonyl.
- C2–O4 breaks, so the acetate group is cleaved from the cellulose chain.
- The O3–H24 proton is transferred to O18 through the relay.
- Acetic acid O18–H25 transfers H25 to the departing alkoxy oxygen O4.

Consequently, O4 remains attached to chain carbon C5 and now carries H25, giving the required chain hydroxyl, `–CH2–OH`. The acetyl fragment C2(=O3)–O19H26 becomes a free acetic acid molecule, while the original acetic acid is regenerated as O18–H24. Thus the pool goes from one free acetic acid to two.

### Verification and scope

- `confirm_path` reports **confirmed**: the C2–O4 acetate bond is broken by step 2; the `C–O(H)` chain motif at atoms 4–5 is present; and free `CC(=O)O` count increases from 1 to 2.
- Operations recorded: **2 accepted steps, 0 expansions, 0 supplements, 2 withdrawals, 0 rejected step checks**.
- The two withdrawn proposals were not declared infeasible: one separated-ion proton transfer was discarded as poorly suited to the gas phase, and one intramolecular bridged six-centre collapse was discarded in favour of the less constrained monocyclic relay.
- The triplet O₂ present in the modelled moist air was not used.
- This verifies connectivity, electron bookkeeping and the stated endpoint only. No barrier was calculated, so the relative height of the six-centre routes and the real film’s accessibility remain unquantified.
