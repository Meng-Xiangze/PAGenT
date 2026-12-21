# Case 28

[All questions](../README.md) · [Operation record](record.json)

**reported** · declared target matched · 15 requests

## Original question

Consider poly(lactic acid) (PLA) undergoing hydrolysis in alkaline aqueous solution. Propose a plausible sequence of elementary reactions that releases free lactate.

## Starting pool

Submitted SMILES · `CC(O)C(=O)OC(C)C(=O)O.O.[OH-]`

Mapped structures in the initial material pool

`[CH3:1][CH:2]([O:3][H:14])[C:4](=[O:5])[O:6][CH:7]([CH3:8])[C:9](=[O:10])[O:11][H:15]`

`[O:12]([H:16])[H:17]`

`[O-:13][H:18]`

### Modelling assumptions

A finite hydroxyl/carboxyl-terminated lactic-acid dimer is used as the smallest representative PLA ester linkage; longer PLA chains follow the same local ester-hydrolysis steps.

Alkaline aqueous solution supplies water and hydroxide, with hydroxide in excess sufficient to neutralize the carboxylic acid product.

Free lactate is taken as the lactate anion, CC(O)C(=O)[O-], the dominant species in alkaline water.

## Retained pathway

![Retained steps](path.svg)

Each row shows the participating species. The engine checked these edits against the material pool. It did not establish kinetics, chemical preference or agreement with the original question.

1. **Closed-shell 3-centre relay** · C4–O5 2→1 · Form C4–O13 · O5 charge 0→-1 · O13 charge -1→0

2. **Closed-shell 3-centre relay** · C4–O5 1→2 · Break C4–O6 · O5 charge -1→0 · O6 charge 0→-1

3. **Closed-shell 3-centre relay** · Form O6–H16 · Break O12–H16 · O6 charge -1→0 · O12 charge 0→-1

4. **Closed-shell 3-centre relay** · Form O12–H18 · Break O13–H18 · O12 charge -1→0 · O13 charge 0→-1

5. **Closed-shell 3-centre relay** · Break O11–H15 · Form H15–O19 · O11 charge 0→-1 · O19 charge -1→0

### Declared endpoint

- cleaved · `[C:1](=[O])([#6])[O:2][#6]`
- free · `CC(O)C(=O)[O-]`

## Computation

no new calculation

## First answer

**Proposed sequence (PLA dimer model, alkaline water) — path `b85bf4221bf0`, confirmed**

All five steps were built on the numbered pool and the path was confirmed: the ester C4–O6 bond is broken (step 2) and both halves finish as free lactate, CC(O)C(=O)[O⁻] (2 equivalents, 0 → 2). Net stoichiometry: one ester + 2 OH⁻ → 2 lactate⁻ + H₂O.

**Step 1 – Hydroxide addition (BAC2, addition half).** Hydroxide O13 attacks carbonyl C4; the C4=O5 π bond (2→1) collapses onto O5, which becomes O⁻. Product: tetrahedral alkoxide, C4 bonded to O13(H18), O5⁻, O6, C2. Charge −1 on O13 → 0; −1 now on O5.

**Step 2 – Breakdown of the tetrahedral intermediate.** C4–O6 cleaves while C4=O5 is restored to a double bond; the ester O6 leaves as alkoxide (charge 0→−1), O5 returns to neutral. Two fragments result: neutral lactic acid (O13 still bears H18) and the alkoxide O6⁻ of the second lactyl unit. This is the step that actually loses the inter-unit ester bond [4,6].

**Step 3 – Alkoxide protonation by solvent water.** Water O12 donates H16 to O6⁻, giving HO–CH(CH₃)–COOH plus hydroxide O12⁻ (H17). No hypercoordination; charge balanced.

**Step 4 – Neutralization of the first –COOH.** The hydroxide O12⁻ generated in step 3 abstracts H18 from O13, regenerating water (O12–H17, O12–H18) and giving the first lactate anion (charge on O13).

**Step 5 – Neutralization of the second –COOH.** The remaining hydroxide O19⁻ (hydroxide in excess per recorded conditions) abstracts H15 from O11, giving water (O15/O19/O20) and the second lactate anion (charge on O11).

**Final pool:** two lactate anions (atoms 1,2,3,4,5,13 and 6,7,8,9,10,11), two waters (O12 and O19). Operations: 5 accepted steps, 1 supply addition (second OH⁻), 0 expansions, 0 withdrawals, 0 rejected checks.

**Unchecked requirements / caveats**
- The engine verified bonds, electron/charge bookkeeping and the declared targets only; no barriers were computed. I did not run DFT, so the ordering "addition → collapse → proton transfers" is mechanistically standard for base-promoted ester hydrolysis (BAC2) and is analogous to the recorded H1/H2 water-relay precedents, but I make no quantitative claim about the tetrahedral-intermediate breakdown barrier.
- The proton transfers were executed as two separate open 3-centre steps through a real water/hydroxide shuttle rather than one concerted relay; whether a single water relay or direct intermolecular transfer is preferred in this medium was not tested, so an alternative proton-shuttle path is not excluded.
- Each step was accepted without withdrawal; no proposal was rejected.
- Only the local ester linkage of a finite dimer was modelled. Repeat units of longer PLA follow the same steps at each ester, and the terminal –COOH/–OH of a real chain would be treated identically, but chain-length effects were not examined.
