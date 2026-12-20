# Case 83

[All questions](../README.md) · [Operation record](record.json)

**reported** · declared target matched · 5 requests

## Original question

Consider a polylactic acid (PLA) chain with a carboxylic acid chain end (–COOH), in contact with superoxide anion (O₂•⁻). Superoxide anion is in unlimited supply. Propose a plausible elementary pathway that forms the hydroperoxyl radical (HOO•). The hydroperoxyl radical must be present at the end.

## Starting pool

Submitted SMILES · `*[O:1][CH:2]([CH3:3])[C:4](=[O:5])[OH:6].[O-:7][O:8]`

Mapped structures in the initial material pool

`*[O:1][CH:2]([CH3:3])[C:4](=[O:5])[O:6][H:9]`

`[O-:7][O:8]`

### Modelling assumptions

The drawn PLA window is one terminal lactyl repeat ending in a real carboxylic acid, with the rest of the polymer continuing through the starred oxygen.

The other PLA chain end and molecular weight are unspecified and are not needed for this end-group reaction.

Superoxide anion is present as a separate unlimited reagent; no solvent, illumination, or heating condition is stated.

## Retained pathway

![Retained steps](path.svg)

Each row shows the participating species. The engine checked these edits against the material pool. It did not establish kinetics, chemical preference or agreement with the original question.

1. **Closed-shell 3-centre relay** · Break O6–H9 · Form O7–H9 · O6 charge 0→-1 · O7 charge -1→0

### Declared endpoint

- present · `[O][OH]`

## Computation

no new calculation

## First answer

A plausible single elementary step is direct proton transfer from the PLA carboxylic acid end to superoxide anion:

\[
\mathrm{PLA{-}C(=O)O{-}H + {}^{-}O{-}O^{\bullet}}
\;\longrightarrow\;
\mathrm{PLA{-}C(=O)O^{-} + H{-}O{-}O^{\bullet}}
\]

**Verified atom-level changes**
- The carboxylic acid proton **H9** on oxygen **O6** is transferred to the anionic oxygen **O7** of superoxide.
- The **O6–H9** bond (order 1) breaks; the **O7–H9** bond forms.
- **O7** changes from formal charge −1 to 0; **O6** changes from 0 to −1, giving the PLA carboxylate end.
- The unpaired electron remains on **O8**, so the product is the hydroperoxyl radical **H–O7–O8•**, not the hydroperoxide anion.
- Total charge and radical count are conserved.

The engine confirmed the endpoint requirement that hydroperoxyl radical be present after **one elementary step**, with no chain expansion, extra supply, or withdrawn steps.

**Scope and uncertainties**
This is a structural and electron-bookkeeping verification, not a kinetic calculation. No barrier was computed, and the engine does not establish whether this direct three-centre proton transfer outcompetes solvent-mediated proton relays or other reactions in a particular medium. No solvent or thermal/light conditions were specified, so the pathway is proposed on acid–base plausibility under the stated unlimited superoxide supply.
