# Case 74

[All questions](../README.md) · [Operation record](record.json)

**reported** · declared target matched · 7 requests

## Original question

A polybutadiene rubber is exposed, in the dark, to air containing a trace of ozone that is continuously replenished. Propose a plausible elementary pathway by which ozone cuts the chain and leaves an aldehyde chain end.

## Starting pool

Submitted SMILES · `[*:1][CH2:2][CH:3]=[CH:4][CH2:5][*:6].[O-][O+]=O.O=O`

Mapped structures in the initial material pool

`*[CH2:1][CH:2]=[CH:3][CH2:4]*`

`[O-:5][O+:6]=[O:7]`

`[O:8]=[O:9]` · X3Sigma_g-

### Modelling assumptions

The rubber is treated as regular 1,4-polybutadiene; its unspecified alkene stereochemistry is not fixed.

Only the initial polymer, replenished O3 and atmospheric O2 are included; water and other additives are not assumed.

Dark exposure means no photochemical excitation was specified.

## Retained pathway

![Retained steps](path.svg)

Each row shows the participating species. The engine checked these edits against the material pool. It did not establish kinetics, chemical preference or agreement with the original question.

1. **5-centre dipolar [3+2]** · C2–C3 2→1 · Form C2–O5 · Form C3–O7 · O6–O7 2→1 · O5 charge -1→0 · O6 charge 1→0

2. **5-centre dipolar [3+2]** · Break C2–C3 · C2–O5 1→2 · C3–O7 1→2 · Break O6–O7 · O5 charge 0→1 · O6 charge 0→-1

### Declared endpoint

- cleaved · `[CH:1]=[CH:2]`
- chain · `[*][CH2][CH]=O`

## Computation

no new calculation

## First answer

A plausible dark, gas-phase pathway was verified in two elementary steps, using the segment \*–CH₂–CH=CH–CH₂–\* and one O₃ molecule. No photons were used, and the triplet O₂ supply was left unchanged.

1. **Ozone cycloaddition to the double bond.**\
   O₃ adds across C2=C3 by a concerted 5-centre dipolar [3+2] step. The C2–C3 double bond becomes single, C2–O5 and C3–O7 bonds form, and the O6=O7 double bond becomes single. This gives the five-membered primary ozonide ring containing O5–O6–O7.

2. **Ring opening/cleavage.**\
   The reverse 5-centre dipolar cleavage breaks both the C2–C3 bond and the O6–O7 bond. C2–O5 and C3–O7 become double bonds. The chain is therefore cut at the original alkene bond. On the C3/C4 side, C3 bears H and is attached to CH₂(C4), giving the verified aldehyde chain end:

   \[
   \*-\mathrm{CH_2(C4)-CH(C3)=O7}
   \]

   The other fragment is the zwitterionic Criegee intermediate\
   \(\mathrm{CH_2(C1)-CH(C2)=O5^{+}-O6^{-}}\).

The confirmation check matched both required features: the original C2=C3 linkage is completely broken, and the retained chain contains the motif `[*][CH2][CH]=O`. The engine verified connectivity, charge and electron bookkeeping; it does not establish the barrier or exclude other ozonolysis routes. In particular, the fate of the Criegee end—reaction with water, further ozone, or rearrangement—was not modeled, and only the aldehyde end required by the question was verified. There were two accepted steps, no withdrawals, and no rejected step checks.
