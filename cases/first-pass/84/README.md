# Case 84

[All questions](../README.md) · [Operation record](record.json)

**reported** · declared target matched · 11 requests

## Original question

Poly(ethylene terephthalate) (PET), repeating unit –O–CH2CH2–O–C(=O)–C6H4–C(=O)–, is exposed to superoxide anion (O₂•⁻) in the dark. Superoxide anion is in unlimited supply. Propose a plausible elementary pathway that cleaves a backbone ester linkage and leaves a carboxylate chain end (–C(=O)O⁻). The carboxylate chain end must still be on a PET fragment at the end.

## Starting pool

Submitted SMILES · `[*:1]OCCOC(=O)c1ccc(C(=O)[*:2])cc1.[O-][O]`

Mapped structures in the initial material pool

`*[O:1][CH2:2][CH2:3][O:4][C:5](=[O:6])[c:7]1[cH:8][cH:9][c:10]([C:11](*)=[O:12])[cH:13][cH:14]1`

`[O-:15][O:16]`

### Modelling assumptions

PET is represented by one regular repeat period, –O–CH2CH2–O–C(=O)–C6H4–C(=O)–, with continuation from each terminal carbonyl carbon to the next ester oxygen.

Superoxide is transcribed as the radical anion [O-][O] and is present in unlimited supply.

No solvent, bulk medium or proton source was stated, so none is imposed.

The stated dark condition excludes photochemical excitation and is treated as thermal chemistry.

## Retained pathway

![Retained steps](path.svg)

Each row shows the participating species. The engine checked these edits against the material pool. It did not establish kinetics, chemical preference or agreement with the original question.

1. **Radical 3-centre relay** · Form O16–H19 · C2 implicit H 2→1 · C2 unpaired e⁻ 0→1 · O16 unpaired e⁻ 1→0

2. **Radical 3-centre relay** · C2–C3 1→2 · Break C3–O4 · C2 unpaired e⁻ 1→0 · O4 unpaired e⁻ 0→1

3. **Single-electron transfer** · O17–O18 1→2 · O4 charge 0→-1 · O4 unpaired e⁻ 1→0 · O17 charge -1→0 · O18 unpaired e⁻ 1→0 · O17–O18 ∅→unknown

### Declared endpoint

- cleaved · `[C](=[O])-[O:1]-[C:2]`
- chain · `[O-]C(=O)c1ccc(C(=O)OC)cc1`

## Computation

no new calculation

## First answer

The elementary pathway was executed and the requested endpoint was confirmed.

### Accepted steps

1. **Hydrogen-atom abstraction by superoxide** — `primitive.radical_3center_relay`\
   The superoxide radical centre O16 abstracts a hydrogen from the PET methylene carbon C2:
   - O16–H formed; C2–H broken.
   - The unpaired electron moves from O16 to C2.
   - The superoxide becomes hydroperoxide anion `⁻O–O–H`.

2. **β-Scission of the carbon radical** — `primitive.radical_3center_relay`\
   The C2 radical converts to a C2=C3 double bond while breaking the backbone C3–O4 bond:
   - C2–C3 bond order 1 → 2.
   - C3–O4 bond broken.
   - The unpaired electron moves onto ester oxygen O4, giving an acyloxy radical attached to the carbonyl carbon C5.

3. **Electron transfer from a second superoxide** — `primitive.single_electron_transfer`\
   A second O₂•⁻ transfers an electron to the O4 radical:
   - O4 radical → O4⁻, paired and negatively charged.
   - The second superoxide becomes neutral O₂.
   - The engine records the O₂ electronic term as **unknown**; its spin state was not established.

### Verified endpoint

- The backbone ester bond corresponding to C3–O4 is cleaved.
- Oxygen O4 remains bonded to carbonyl carbon C5 and is now the negatively charged carboxylate oxygen:\
  `–C(=O)O⁻` attached to the terephthalate-containing PET fragment.
- After expanding the retained chain at its open site, the carboxylate fragment matches the required PET fragment pattern, including the neighboring `–C(=O)–O–C` connectivity.
- The carboxylate is still on a PET fragment, as required.

### Operation record

- Accepted elementary steps: **3**
- Chain expansions: **1**
- Additional supplied molecules: **1** additional superoxide
- Withdrawals: **0**
- Rejected step checks: **0**
- Endpoint confirmation: **confirmed**

The engine verified connectivity, electron bookkeeping, charge balance and the declared endpoints. It did not establish activation barriers, kinetic accessibility of the initial H abstraction, or the spin term of the evolved O₂; no photochemical step was used under the stated dark condition.
