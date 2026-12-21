# Case 37

[All questions](../README.md) · [Operation record](record.json)

**reported** · declared target matched · 21 requests

## Original question

A PET chain that already has a carboxylic-acid end is kept in moist air. Propose a plausible elementary pathway in which that acid end leads to cleavage of a backbone ester.

## Starting pool

Submitted SMILES · `OC(=O)c1ccc(C(=O)OCCOC(=O)c2ccc(C(=O)*)cc2)cc1.O.O=O`

Mapped structures in the initial material pool

`*[C:20]([c:19]1[cH:18][cH:17][c:16]([C:14]([O:13][CH2:12][CH2:11][O:10][C:8]([c:7]2[cH:6][cH:5][c:4]([C:2]([O:1][H:29])=[O:3])[cH:25][cH:24]2)=[O:9])=[O:15])[cH:23][cH:22]1)=[O:21]`

`[O:26]([H:30])[H:31]`

`[O:27]=[O:28]` · X3Sigma_g-

### Modelling assumptions

Moist air is represented by molecular water and triplet oxygen; no peroxides, radicals, or other oxidants are supplied.

The carboxylic-acid end is a terephthalic-acid terminus of the PET chain.

The polymer is shown as a representative window with one open continuation; the cleavage site is not fixed to a particular backbone ester.

The proposed pathway is acid-catalyzed hydrolysis of a backbone ester, with water providing the attacking oxygen and the carboxylic-acid end acting as the internal acid catalyst; O2 is not required in the elementary hydrolysis steps.

## Retained pathway

![Retained steps](path.svg)

Each row shows the participating species. The engine checked these edits against the material pool. It did not establish kinetics, chemical preference or agreement with the original question.

1. **Closed-shell 3-centre relay** · Break O1–H29 · Form O26–H29 · O1 charge 0→-1 · O26 charge 0→1

2. **Closed-shell 3-centre relay** · Form O9–H29 · Break O26–H29 · O9 charge 0→1 · O26 charge 1→0

3. **Closed-shell 3-centre relay** · C8–O9 2→1 · Form C8–O26 · O9 charge 1→0 · O26 charge 0→1

4. **Closed-shell 3-centre relay** · Break O26–H30 · Form H30–O32 · O26 charge 1→0 · O32 charge 0→1

5. **Closed-shell 3-centre relay** · Form O1–H30 · Break H30–O32 · O1 charge -1→0 · O32 charge 1→0

6. **6-centre cyclic concerted** · C8–O9 1→2 · Break C8–O10 · Break O9–H29 · Form O10–H33 · Form H29–O32 · Break O32–H33

### Declared endpoint

- cleaved · `[C:1](=[O])([#6])-[O:3][#6]`

## Computation

no new calculation

## First answer

A plausible acid-catalyzed hydrolysis route is confirmed for one backbone ester of the PET chain. The verified pathway uses the existing carboxylic-acid end as a proton shuttle and water as the attacking nucleophile, with a second water acting as a proton relay during collapse.

### Verified elementary sequence

Atoms refer to the numbered pool; the cleaved backbone ester is **C8–O10**.

1. **Acid end to water:** O1–H29 is transferred to water O26, giving a terminal carboxylate and a transient hydronium.
2. **Hydronium to ester carbonyl:** O26–H29 protonates the backbone ester carbonyl oxygen O9; water O26 is regenerated.
3. **Water attack:** O26 attacks carbonyl carbon C8. The C8=O9 π bond becomes single and C8–O26 forms, giving a tetrahedral oxonium intermediate.
4. **Deprotonation by a second water:** O26–H30 is transferred to water O32, neutralizing the tetrahedral intermediate and producing hydronium.
5. **Catalyst restoration:** O32–H30 returns the proton to carboxylate O1, regenerating the terminal carboxylic acid.
6. **Collapse and cleavage:** A six-center relay involving O9–H29 and water O32 collapses the tetrahedral intermediate: C8–O10 breaks, C8=O9 reforms, and O10 gains H33. This produces:
   - a new carboxylic acid at C8, with O26–H31;
   - an alcohol terminus at O10–H33 on the retained chain fragment;
   - regenerated water O32 carrying H29 and H34.

Thus the terminal acid is restored while a backbone ester bond is hydrolytically cleaved.

### Engine verification and limits

- `confirm_path` succeeded: `confirmed: true`, `endpoint_verified: true`.
- The cleavage requirement matched: **broken bond [8,10]**, not an inter-unit expansion.
- Operations: **6 accepted steps, 0 expansions, 1 supplemental molecule, 2 withdrawals, 0 rejected step checks**. The withdrawals were discarded proposals, not rejected chemistry: a direct long-range acid-to-carbonyl proton transfer and a direct oxonium-to-carboxylate transfer were avoided in favor of water relays.
- Two explicit waters were used; \(O_2\) remained triplet and was not involved.
- No DFT or barrier calculation was run. The engine checked connectivity, electron bookkeeping, charges and the declared cleavage, but it does not establish kinetic accessibility. The pathway assumes transient ionic species are stabilized in the hydrated surface film of moist air; direct transfer would be disfavored over the sampled ~7 Å separation. Alternatives, including a different backbone ester or a different relay, were not excluded.
