# 37 · PET hydrolysis assisted by a carboxylic acid end

[All cases](../README.md)  ·  [Operation record](record.json)  ·  [← 36](../36/README.md)  ·  [38 →](../38/README.md)

**Answered** · declared target matched · 10 requests

## Original question

A PET chain that already has a carboxylic-acid end is kept in moist air. Propose a plausible elementary pathway in which that acid end leads to cleavage of a backbone ester.

## Retained pathway

![Retained events in sequence](path.svg)

Brackets with ‡ show proposed bond changes. Electronic labels describe the proposed states.

## First answer

A plausible two-step acid-assisted hydrolysis path was built and verified.

1. **Acid-end-assisted water addition to the backbone ester.**\
   The terminal carboxylic acid acts as a neutral proton shuttle. In one six-centre step, water oxygen O26 forms a bond to ester carbonyl carbon C10 while C10=O11 becomes C10–O11. Acid proton H29 moves from O3 to O11, and water proton H30 moves to O3. Thus the terminal acid is regenerated immediately, while a neutral tetrahedral intermediate forms at C10.

2. **Six-centre collapse and C–O cleavage.**\
   A second water molecule, O32, mediates proton transfer during collapse. C10–O11 increases to a double bond, C10–O12 breaks, H29 moves from O11 to O32, and water proton H33 is delivered to O12. This yields a new carboxylic-acid fragment containing C10(=O11)–O26H31, and an alcohol-terminated fragment beginning O12(H33)–C13.

The terminal acid end therefore participates directly as a proton relay but is restored. The verified cleavage is bond **10–12**, matching the requested loss of a backbone ester linkage `[C:1](=[O])(c1ccccc1)–[O:2]–[CH2]`. Triplet O₂ in the moist-air model was not consumed.

Verification record: 2 committed steps, 1 allowed water addition, 0 chain expansions, 0 withdrawals, 0 rejected step checks; `confirm_path` confirmed the cleavage through both product-forming steps with no unlinked cleavage.

Limitations: no DFT barrier was calculated. The first six-centre transition state is formally bridged by the aromatic backbone, whereas the second is monocyclic; sampled geometries are only plausibility checks. The engine verifies connectivity, electron bookkeeping and the declared endpoint, not kinetics or whether an alternative water-relay route would be lower in energy.

<details>
<summary>Starting pool, declared endpoint and event ledger</summary>

### Starting pool

Submitted SMILES · `O=C(O)c1ccc(cc1)C(=O)OCCOC(=O)c1ccc(cc1)C(=O)*.O.O=O`

Mapped structures in the initial material pool

`*[C:24]([c:21]1[cH:20][cH:19][c:18]([C:16]([O:15][CH2:14][CH2:13][O:12][C:10]([c:7]2[cH:6][cH:5][c:4]([C:2](=[O:1])[O:3][H:29])[cH:9][cH:8]2)=[O:11])=[O:17])[cH:23][cH:22]1)=[O:25]`

`[O:26]([H:30])[H:31]`

`[O:27]=[O:28]` · X3Sigma_g-

### Modelling assumptions

The PET chain is represented by an acid-ended window whose unresolved continuation is marked with *.

The moist air is modeled as water vapor (O) and triplet oxygen (O=O).

The proposed elementary pathway is an acid-catalyzed hydrolysis of a backbone terephthalate ester; no additional catalyst is assumed.

### Declared endpoint

- cleaved · `[C:1](=[O])(c1ccccc1)-[O:2]-[CH2]`

### Event ledger

1. **6-centre cyclic concerted** · Break O3–H29 · Form O3–H30 · C10–O11 2→1 · Form C10–O26 · Form O11–H29 · Break O26–H30
2. **6-centre cyclic concerted** · C10–O11 1→2 · Break C10–O12 · Break O11–H29 · Form O12–H33 · Form H29–O32 · Break O32–H33

</details>
