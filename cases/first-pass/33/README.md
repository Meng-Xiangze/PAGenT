# Case 33

[All questions](../README.md) · [Operation record](record.json)

**reported** · declared target matched · 13 requests

## Original question

Poly(methyl methacrylate) is immersed in aqueous sodium hydroxide. Propose a plausible elementary pathway by which hydroxide hydrolyzes a methyl ester side group and releases free methanol, leaving a carboxylate group on the polymer. Free methanol must be present at the end.

## Starting pool

Submitted SMILES · `[*:1]CC(C)(C(=O)OC)[*:2].[OH-].[Na+].[OH2]`

Mapped structures in the initial material pool

`*[CH2:1][C:2](*)([CH3:3])[C:4](=[O:5])[O:6][CH3:7]`

`[O-:8][H:11]`

`[Na+:9]`

`[O:10]([H:12])[H:13]`

### Modelling assumptions

The polymer is drawn as one repeat of the regular PMMA chain with open ports at both continuations.

Hydroxide is supplied as aqueous sodium hydroxide, so Na+ is present as spectator counterion and bulk water is the solvent.

Hydrolysis proceeds through the usual addition-elimination (BAC2) route: hydroxide addition to the ester carbonyl, then collapse of the tetrahedral intermediate expelling methoxide which is protonated to methanol.

The carboxylate left on the chain is the polymer-bound COO- with Na+ as counterion.

## Retained pathway

![Retained steps](path.svg)

Each row shows the participating species. The engine checked these edits against the material pool. It did not establish kinetics, chemical preference or agreement with the original question.

1. **Closed-shell 3-centre relay** · Break O6–C7 · Form C7–O8 · O6 charge 0→-1 · O8 charge -1→0

### Declared endpoint

- cleaved · `[C](=[O])[O:1][CH3:2]`
- chain · `[CX3](=[OX1])[O-]`
- free · `CO`

## Computation

no new calculation

## First answer

## Confirmed elementary pathway

The engine verified a **single-step alkyl–oxygen cleavage (BAl₂ / Sₙ2-at-methyl)** route, not the usual acyl-oxygen (BAC₂) addition–elimination.

Using the pool atom numbers:

- Hydroxide oxygen **O8** (with its H11, formal charge −1) attacks the ester methyl carbon **C7**.
- Concertedly, the ester C7–O6 bond breaks and the O8–C7 bond forms (open 3-centre TS; C7 transiently pentacoordinate).
- **O6** remains attached to the carbonyl carbon C4 and becomes the carboxylate oxygen, formal charge 0 → −1.
- **O8** loses its −1 charge and becomes neutral as methanolic O–H; no separate proton relay is needed because the hydroxide already carries H11.

Products:

- Polymer-bound carboxylate: C4(=O5)–O6⁻, with C4 still bonded to the PMMA quaternary carbon C2 and the chain intact. Na⁺ (atom 9) remains the spectator counterion.
- Free methanol: C7–O8–H11, i.e. CH₃OH.
- Water and Na⁺ are unchanged.

## Verification record

- Accepted steps: **1**
- Withdrawals: **1** (an earlier proposal was withdrawn; it was not a rejected chemical step)
- Rejected step checks: **0**
- Expansions: **0**; extra supplies: **0**
- `confirm_path` returned **confirmed: true**:
  - cleaved target matched broken bond **[6,7]**
  - polymer carboxylate chain matched atoms **[4,5,6]**
  - free methanol matched **CO**, atoms **[7,8]**

## Qualifications

- The recorded endpoint requires loss of **O6–C7** connectivity, which is alkyl–oxygen cleavage. A BAC₂ path that retains the O–CH₃ bond in methanol would not satisfy that recorded cleaved-pair requirement. This conflicts with a stored setup assumption mentioning BAC₂; the verified structural path is BAl₂. That assumption should be corrected if continued work depends on it.
- No barrier was computed. This is a connectivity/electron-bookkeeping check. BAl₂ displacement by OH⁻ on a methyl ester has electrostatic and solvation penalties and is generally less common than BAC₂ in water, so its kinetic preference is unresolved.
