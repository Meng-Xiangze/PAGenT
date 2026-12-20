# Case 39

[All questions](../README.md) · [Operation record](record.json)

**reported** · declared target matched · 5 requests

## Original question

Poly(vinyl acetate) (PVAc), repeating unit –CH2–CH(OCOCH3)–, is heated under nitrogen, with no O2, in the presence of a trace of acetic acid already formed. Propose a plausible elementary pathway that forms a C=C bond on the polymer backbone and releases a free acetic acid molecule, so that acetic acid is still present at the end.

## Starting pool

Submitted SMILES · `[*:1]CC(OC(C)=O)[*:2].CC(=O)O`

Mapped structures in the initial material pool

`*[CH2:1][CH:2](*)[O:3][C:4]([CH3:5])=[O:6]`

`[CH3:7][C:8](=[O:9])[O:10][H:11]`

### Modelling assumptions

The polymer is represented by one repeat window with open C-C ports; the continuation beyond each * is PVAc.

The stated nitrogen atmosphere means oxygen-free conditions, and no O2 is included.

The trace acetic acid is represented by one acetic acid molecule in the input pool.

The thermal elimination is considered to occur within one -CH2-CH(OAc)- repeat, leaving the rest of the chain unchanged.

Acetic acid can act as a proton shuttle/acid catalyst and is regenerated while one additional free acetic acid molecule is released.

## Retained pathway

![Retained steps](path.svg)

Each row shows the participating species. The engine checked these edits against the material pool. It did not establish kinetics, chemical preference or agreement with the original question.

1. **6-centre cyclic concerted** · C1–C2 1→2 · Break C2–O3 · Form O3–H11 · Break O10–H11 · Form O10–H12 · C1 implicit H 2→1

### Declared endpoint

- cleaved · `[CH:1]-[O:2]C(=O)C`
- chain · `[C&H1]=[C&H1]`
- free · `CC(=O)O`
- present · `CC(=O)O`

## Computation

no new calculation

## First answer

A plausible pathway is a **concerted six-center β-H/acetate elimination**, with the trace acetic acid acting as a proton shuttle rather than as a stoichiometric reactant.

Using the numbered pool:

- **C1** is the backbone methylene carbon; **C2** is the backbone methine carbon bearing ester oxygen **O3**.
- The trace acetic acid supplies hydroxyl oxygen **O10** and its hydrogen **H11**.
- In one cyclic six-center transition state, arranged sequentially as\
  **C1–C2–O3···H11–O10···H(C1)**:
  1. C1–C2 rises from single to double bond.
  2. C2–O3 breaks.
  3. H11 transfers from the acetic-acid OH to the departing O3.
  4. The β-hydrogen on C1 transfers to O10, regenerating the original acetic acid.

The verified net result is:

- A backbone **–CH=CH–** unit is formed (both C1 and C2 end with one hydrogen and a C=C bond).
- The C2–O3 ester bond is completely cleaved.
- Atoms 3–6 plus H11 form one free acetic acid molecule, **CH₃CO₂H**.
- The shuttle acetic acid, atoms 7–10 plus the replacement H on O10, is regenerated.
- Acetic acid therefore increases from one molecule to two; it is both released and still present at the end.

The formal check confirms atom and charge balance, zero radicals, and a closed-shell concerted step with no separated ions. This is attractive in the stated oxygen-free, thermal polymer medium because a neutral six-membered relay avoids an uncompensated ionic pair.

The engine verified the bond changes and the four endpoint requirements: C2–O3 cleavage, backbone C=C formation, net free acetic acid formation, and residual acetic acid presence. There was **one committed step**, with no expansions, supplemental supplies, withdrawals, or rejected step checks. The barrier was **not calculated**, so this is a structurally plausible pathway rather than a demonstrated energetically preferred mechanism; alternative radical or base-assisted routes were not excluded.
