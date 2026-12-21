# Case 84

[All questions](../README.md) · [Operation record](record.json)

**reported** · declared target matched · 15 requests

## Original question

Poly(ethylene terephthalate) (PET), repeating unit –O–CH2CH2–O–C(=O)–C6H4–C(=O)–, is exposed to superoxide anion (O₂•⁻) in the dark. Superoxide anion is in unlimited supply. Propose a plausible elementary pathway that cleaves a backbone ester linkage and leaves a carboxylate chain end (–C(=O)O⁻). The carboxylate chain end must still be on a PET fragment at the end.

## Starting pool

Submitted SMILES · `[*:1]OCCOC(=O)c1ccc(cc1)C(=O)[*:2].[O-][O]`

Mapped structures in the initial material pool

`*[O:1][CH2:2][CH2:3][O:4][C:5](=[O:6])[c:7]1[cH:8][cH:9][c:10]([C:13](*)=[O:14])[cH:11][cH:12]1`

`[O-:15][O:16]`

### Modelling assumptions

The written [*:1]/[*:2] PET window is one repeat unit of a continuing linear PET chain; its inter-unit continuation is the ester bond between carbonyl carbon and the next ether/ester oxygen.

One superoxide anion is written initially to establish the supply; the stated unlimited supply permits further superoxide equivalents to be supplied later.

Dark means no photochemical excitation, so photons = 0.

## Retained pathway

![Retained steps](path.svg)

Each row shows the participating species. The engine checked these edits against the material pool. It did not establish kinetics, chemical preference or agreement with the original question.

1. **Closed-shell 3-centre relay** · Form O15–H18 · Break O17–H18 · O15 charge -1→0 · O17 charge 0→-1

2. **Closed-shell 3-centre relay** · C5–O6 2→1 · Form C5–O17 · O6 charge 0→-1 · O17 charge -1→0

3. **Closed-shell 3-centre relay** · Break O4–C5 · C5–O6 1→2 · O4 charge 0→-1 · O6 charge -1→0

4. **Closed-shell 3-centre relay** · Form O4–H19 · Break O17–H19 · O4 charge -1→0 · O17 charge 0→-1

### Declared endpoint

- cleaved · `[CX3:1](=[OX1])[OX2:2]`
- chain · `c-C(=O)-[O&-]`

## Computation

no new calculation

## First answer

The verified pathway cleaves the intra-repeat backbone ester bond C5–O4 and leaves the carboxylate on the aromatic PET fragment.

**Verified sequence (4 accepted elementary steps):**

1. **Superoxide/water proton transfer.** Superoxide O15 abstracts H18 from water O17:\
   O15–H18 forms and O17–H18 breaks, producing HO₂• (O15–O16•, atoms 15/16/18) and hydroxide O17–H19 (charge −1).\
   *Qualification:* this is an uphill acid–base pre-equilibrium (HO₂ pKa ≈ 4.8 versus water ≈ 15.7). Excess superoxide and subsequent hydroxide consumption can sustain a small hydroxide flux, but no barrier or equilibrium constant was calculated.

2. **Hydroxide addition to the ester carbonyl.** O17 attacks C5; C5=O6 becomes C5–O6 and C5–O17 forms. O17 becomes neutral and O6 becomes the tetrahedral alkoxide (−1).

3. **Acyl–oxygen cleavage.** O6 reforms C5=O6 while C5–O4 breaks. O4 becomes an alkoxide (−1), producing the PET carboxylic acid C5(=O6)–O17–H19 and the ethylene-fragment alkoxide. The engine records the required broken bond as **atoms 4–5** and the cleavage is linked to step 3.

4. **Proton transfer to the departing alkoxide.** O4 abstracts H19 from O17: O4–H19 forms and O17–H19 breaks. This gives neutral alcohol on the ethylene fragment and carboxylate O17 (−1).

**Final verified products:**

- **Aromatic PET fragment, mol_10:** C5(=O6)–O17⁻ attached through C7 to the aromatic ring and continuing through C13=O14 to open site s1. The engine matched the required chain `c-C(=O)-[O&-]` at atoms **5, 6, 7, 17**.
- **Ethylene fragment, mol_9:** open site O1–C2–C3–O4–H19, with O4 now a neutral hydroxyl.
- **HO₂ radical, mol_4:** O15–H18–O16•.

`confirm_path` returned **confirmed**, with `endpoint_verified: true`, no unlinked cleavages, and product steps 1–4 linked. The overall charge remains −1, residing on the PET carboxylate.

**Operation record:** 4 committed steps, 1 water supply addition, 0 chain expansions, 1 withdrawn proposal, and 1 rejected check. The rejection was an `ambiguous_direction` check for step 3 and was corrected by specifying forward direction; it was not a chemical impossibility. The withdrawal discarded an earlier direct-superoxide-addition proposal, which is not part of the verified pathway.

**What remains unchecked:** the engine verified connectivity, bond orders, charge/electron bookkeeping, and the declared endpoints, not activation barriers. In particular, step 1 is thermodynamically uphill and could be replaced by a more explicit aqueous relay or superoxide-disproportionation route; no claim is made here that all alternatives were excluded. Dark conditions were retained throughout (`photons = 0`).
