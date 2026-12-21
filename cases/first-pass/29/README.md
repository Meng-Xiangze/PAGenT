# Case 29

[All questions](../README.md) · [Operation record](record.json)

**reported** · declared target matched · 13 requests

## Original question

Consider poly(ethylene terephthalate) (PET) undergoing hydrolysis in alkaline aqueous solution. Propose a plausible sequence of elementary reactions that releases free terephthalate.

## Starting pool

Submitted SMILES · `[*:1]OCCOC(=O)c1ccc(cc1)C(=O)[*:2].[OH-]`

Mapped structures in the initial material pool

`*[O:1][CH2:2][CH2:3][O:4][C:5](=[O:6])[c:7]1[cH:8][cH:9][c:10]([C:13](*)=[O:14])[cH:11][cH:12]1`

`[O-:15][H:16]`

### Modelling assumptions

The PET is treated as a regular linear chain with the ethylene terephthalate repeat retained at both continuations.

Alkaline aqueous conditions supply hydroxide explicitly and bulk water through the aqueous medium.

Free terephthalate is taken as the terephthalate dianion in alkaline solution, neutralizing to terephthalic acid only on work-up.

## Retained pathway

![Retained steps](path.svg)

Each row shows the participating species. The engine checked these edits against the material pool. It did not establish kinetics, chemical preference or agreement with the original question.

1. **Closed-shell 3-centre relay** · Break O4–C5 · Form C5–O15 · O4 charge 0→-1 · O15 charge -1→0

2. **Closed-shell 3-centre relay** · Form O4–H16 · Break O15–H16 · O4 charge -1→0 · O15 charge 0→-1

3. **Closed-shell 3-centre relay** · Break C13–O22 · Form C13–O31 · O22 charge 0→-1 · O31 charge -1→0

4. **Closed-shell 3-centre relay** · Form O22–H32 · Break O31–H32 · O22 charge -1→0 · O31 charge 0→-1

### Declared endpoint

- free · `[O-]C(=O)c1ccc(cc1)C(=O)[O-]`
- cleaved · `[C:1](=O)-[O:2]`
- cleaved · `[C:1](=O)-[O:2]`

## Computation

no new calculation

## First answer

**Proposed alkaline-hydrolysis sequence (verified in the pool)**

I modeled one terephthalate unit inside a linear PET chain and released it as the free terephthalate dianion.

1. **First acyl substitution at C5 (step 1).** Hydroxide O15 attacks the terephthalate carbonyl carbon C5 and displaces the ethylene-glycol oxygen O4. The verified bond edits are O15–C5 0→1 and C5–O4 1→0; O15 goes −1→0 and O4 0→−1. This converts the first ester into a carboxylic acid and gives a chain alkoxide.

2. **First proton transfer (step 2).** The acid proton H16 moves from O15 to the alkoxide O4. Verified edits: O15–H16 1→0, O4–H16 0→1; O4 −1→0 and O15 0→−1. This gives the first terephthalate carboxylate and a neutral −CH₂CH₂OH chain end.

3. **Second acyl substitution at C13 (step 3).** A second hydroxide O31 attacks the other terephthalate carbonyl C13 and displaces O22. Verified edits: C13–O22 1→0 and C13–O31 0→1; O22 0→−1 and O31 −1→0. This cleaves the second ester bond.

4. **Second proton transfer (step 4).** H32 moves from O31 to the chain alkoxide O22. Verified edits: O31–H32 1→0 and O22–H32 0→1; O22 −1→0 and O31 0→−1.

**Result.** A separate, open-site-free molecule containing atoms 5–15 and 31 remains: the terephthalate dianion `[O-]C(=O)c1ccc(cc1)C(=O)[O-]`. `confirm_path` matched both required C(=O)–O cleavages — bond 4–5 in step 1 and bond 13–22 in step 3 — and the free terephthalate product via atoms 5–15 and 31. Product steps are 1–4, with no unlinked cleavages.

**Pool operations:** 4 committed steps, 1 chain expansion, 1 added hydroxide supply, 0 withdrawals, and 0 rejected check steps. The expansion was needed to expose the second ester oxygen O22; the extra hydroxide was supplied because alkaline hydrolysis stoichiometrically consumes base to form the dianion.

**Conditions and qualifications.** The transfers were treated as direct, closed-shell 3-centre events. That is reasonable as a bookkeeping description in water: the carboxylic acid → alkoxide proton transfers are strongly downhill, and the retained charges are solvated in aqueous medium, so an explicit water relay was not needed. The engine’s acyl substitutions are 3-centre concerted models; they do not represent a verified tetrahedral intermediate or establish a barrier. No DFT or other barrier calculation was run, and the engine verifies connectivity, charge and electron bookkeeping rather than transition-state accessibility. No alternative route was tested, so its exclusion is not claimed.
