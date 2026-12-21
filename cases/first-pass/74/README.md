# Case 74

[All questions](../README.md) · [Operation record](record.json)

**reported** · declared target matched · 7 requests

## Original question

A polybutadiene rubber is exposed, in the dark, to air containing a trace of ozone that is continuously replenished. Propose a plausible elementary pathway by which ozone cuts the chain and leaves an aldehyde chain end.

## Starting pool

Submitted SMILES · `[*:1]CC=CC[*:2].O=O.[O-][O+]=O`

Mapped structures in the initial material pool

`*[CH2:1][CH:2]=[CH:3][CH2:4]*`

`[O:5]=[O:6]` · X3Sigma_g-

`[O-:7][O+:8]=[O:9]`

### Modelling assumptions

The rubber is taken as 1,4-polybutadiene with repeat -CH2-CH=CH-CH2- and unspecified alkene stereochemistry.

Air is represented by O2 together with a trace ozone supply, and ozone may be replenished during the exposure.

The requested aldehyde chain end is required at least at one scission end; aldehyde ends on both fragments are expected but not separately mandated.

## Retained pathway

![Retained steps](path.svg)

Each row shows the participating species. The engine checked these edits against the material pool. It did not establish kinetics, chemical preference or agreement with the original question.

1. **5-centre dipolar [3+2]** · C2–C3 2→1 · Form C2–O7 · Form C3–O9 · O8–O9 2→1 · O7 charge -1→0 · O8 charge 1→0

2. **Open-chain 4-bond concerted** · Break C2–C3 · C2–O7 1→2 · C3–O9 1→2 · Break O7–O8 · O8 charge 0→-1 · O9 charge 0→1

### Declared endpoint

- cleaved · `[CH2][CH:1]=[CH:2][CH2]`
- chain · `C[CH]=O`

## Computation

no new calculation

## First answer

A two-step, dark ozonolysis pathway is consistent with the verified pool.

1. **Ozone cycloaddition to the alkene.**\
   Ozone is represented as \( \mathrm{O7^-{-}O8^+{=}O9} \). It adds across the chain alkene \( \mathrm{C2{=}C3} \):
   - \( \mathrm{C2{=}C3 \rightarrow C2{-}C3} \)
   - \( \mathrm{O8{=}O9 \rightarrow O8{-}O9} \)
   - new \( \mathrm{C2{-}O7} \) and \( \mathrm{C3{-}O9} \) bonds form
   - O7 and O8 become neutral

   This gives a five-membered molozonide ring containing C2, C3, O7, O8 and O9.

2. **Molozonide fragmentation.**\
   The molozonide opens in an open-chain, five-centre elementary step:
   - the original alkene bond \( \mathrm{C2{-}C3} \) breaks
   - \( \mathrm{O7{-}O8} \) breaks
   - \( \mathrm{C2{=}O7} \) and \( \mathrm{C3{=}O9} \) form
   - O8 becomes anionic and O9 becomes cationic

   This directly gives:
   - the aldehyde chain end \( \mathrm{C1H_2{-}C2H{=}O7} \), with C1 retaining the polymer continuation; and
   - a carbonyl-oxide fragment \( \mathrm{C4H_2{-}C3H{=}O9^+{-}O8^-} \).

The chain is therefore cut specifically at the original C2–C3 bond, and the aldehyde is formed by conversion of C2–O7 into a carbonyl while C2–C3 is severed. The engine confirmed both the cleavage and the aldehyde chain-end motif.

This used one ozone molecule; the remaining triplet \( \mathrm{O_2} \) was not consumed, and no photon step was needed under the recorded dark conditions. The engine verifies the atom and bond bookkeeping and the structural endpoint, not a barrier height or reaction rate. The subsequent fate of the carbonyl oxide is not asserted here; it may decay or react further depending on the real condensed-phase environment.
