# Case 33

[All questions](../README.md) · [Operation record](record.json)

**reported** · declared target matched · 11 requests

## Original question

Poly(methyl methacrylate) is immersed in aqueous sodium hydroxide. Propose a plausible elementary pathway by which hydroxide hydrolyzes a methyl ester side group and releases free methanol, leaving a carboxylate group on the polymer. Free methanol must be present at the end.

## Starting pool

Submitted SMILES · `[*:1]CC(C)(C(=O)OC)[*:2].[Na+].[OH-]`

Mapped structures in the initial material pool

`*[CH2:1][C:2](*)([CH3:3])[C:4](=[O:5])[O:6][CH3:7]`

`[Na+:8]`

`[O-:9][H:10]`

### Modelling assumptions

The polymer is represented as an ideal head-to-tail poly(methyl methacrylate) chain; tactic stereochemistry is unspecified and does not change the side-chain hydrolysis.

Aqueous sodium hydroxide supplies hydroxide ion as the nucleophile and water as the medium; sodium ion is a spectator.

The ester is assumed to hydrolyze by an addition-elimination (acyl-oxygen cleavage) route, with proton transfer making methanol and a polymer-bound carboxylate.

## Retained pathway

![Retained steps](path.svg)

Each row shows the participating species. The engine checked these edits against the material pool. It did not establish kinetics, chemical preference or agreement with the original question.

1. **Closed-shell 3-centre relay** · C4–O5 2→1 · Form C4–O9 · O5 charge 0→-1 · O9 charge -1→0

2. **Closed-shell 3-centre relay** · C4–O5 1→2 · Break C4–O6 · O5 charge -1→0 · O6 charge 0→-1

3. **Closed-shell 3-centre relay** · Form O6–H10 · Break O9–H10 · O6 charge -1→0 · O9 charge 0→-1

### Declared endpoint

- cleaved · `[C:1](=[O])[O:2]C`
- chain · `[C&H0&X4](-[C&H2])(-[C&H2])(-[C&H3])-[C&X3](=[O&X1])-[O&-&X1]`
- free · `CO`

## Computation

no new calculation

## First answer

## Proposed mechanism (verified in the pool)

**Starting pool (one PMMA repeat plus supplies):** `[*:1]CC(C)(C(=O)OC)[*:2]` (the ester carbonyl C4, carbonyl O5, ester O6, methyl C7), `[Na+]`, `[OH−]` (O9–H10). Medium: water. The chain was extended once at `s2` to expose the second backbone CH2 (new atoms 11–17) needed for the declared chain endpoint; that is an expansion, not a chemical step.

An addition–elimination (B_AC2 / acyl–oxygen cleavage) route:

1. **Hydroxide addition to the ester carbonyl** — closed-shell 3-centre polar relay (O9 → C4, C4=O5).
   - C4–O5 order 2 → 1, new C4–O9 bond; O9 charge −1 → 0, O5 0 → −1.
   - Gives the tetrahedral alkoxide intermediate: C4 bearing O5⁻, O9H, O6CH3, and the chain C2. This is the standard first step of base-promoted ester hydrolysis;

2. **Collapse of the tetrahedral intermediate / C4–O6 cleavage** — polar relay (O5 lone pair → C4, C4–O6 breaks).
   - C4–O5 1 → 2, C4–O6 1 → 0; O5 −1 → 0, O6 0 → −1.
   - Yields the polymer-bound carboxylic acid C4(=O5)–O9H plus free methoxide O6⁻–C7. The acyl–oxygen bond (C4–O6) is the bond cleaved;

3. **Proton transfer from the carboxylic acid to methoxide** — polar relay (O6 → H10, O9–H10 breaks).
   - New O6–H10 bond, O9–H10 broken; O6 −1 → 0, O9 0 → −1.
   - Gives the **polymer-bound carboxylate** C4(=O5)–O9⁻ and **free methanol** CH3–O6–H10 (atoms 6, 7, 10).

## Verified endpoint

`confirm_path` returned **confirmed** with `endpoint_verified: true`:

- **cleaved** `[C:1](=[O])[O:2]C`: matched, broken bond **[4, 6]**, from step 2;
- **chain** `[C&H0&X4](-[C&H2])(-[C&H2])(-[C&H3])-[C&X3](=[O&X1])-[O&-&X1]`: matched (atoms 1, 2, 3, 4, 5, 9, 17) — backbone quaternary carbon retained with two CH2 neighbours and CH3, now bearing the carboxylate;
- **free** `CO`: matched, methanol count 0 → 1 after the path (atoms 6, 7, plus H10).

Final pool: `mol_7` = chain with carboxylate (atoms 1–5, 9, 11–17), `mol_8` = CH3OH (6, 7, 10), `mol_2` = Na⁺ spectator.

## Operation accounting

- 3 committed elementary steps, 1 chain expansion, 0 supplements, **0 withdrawals**.
- **1 rejected step check**: the first attempt at step 2 returned `ambiguous_direction` because both directions matched the same atoms; it was resubmitted with `direction="forward"` and then accepted. A rejection is not a withdrawal and not a chemical step; it is recorded in the receipt.
- Endpoint matched on the first `confirm_path`; no refinement/transcription correction was needed.

## What the engine did not check

- No barriers or energies were computed here (no local DFT or literature-energy input). Step 1 has a real kinetic barrier in practice; this route is the accepted addition–elimination course rather than a computed minimum-energy path.
- Step 3 is written as a direct acid–base proton transfer between a carboxylic acid and methoxide, which is strongly downhill on pKa grounds; in bulk water it would more realistically be solvent-mediated (explicit water relay), which was not modelled. The water medium was set, but no explicit water molecules were added.
- Na⁺ is a spectator and was not given a contact-ion-pair step with the carboxylate; ion pairing could stabilize products but was not asserted.
- The engine checks declared connectivity, bond orders, formal charges and unpaired-electron bookkeeping on the stated structures. Radical-pair spin, surface crossings, excited states, and whether any alternative route is lower in energy remain unverified and are not excluded.
