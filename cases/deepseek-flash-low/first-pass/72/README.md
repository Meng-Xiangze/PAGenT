# 72 · Endoperoxide formation at a diene in PE

[All cases](../README.md)  ·  [Operation record](record.json)  ·  [← 71](../71/README.md)  ·  [73 →](../73/README.md)

**Answered** · declared target matched · 5 requests

## Original question

Consider a polyethylene chain containing one conjugated diene unit, –CH2–CH=CH–CH=CH–CH2–, in its backbone, reacting with singlet molecular oxygen (¹O₂). Singlet oxygen is in unlimited supply. Propose a plausible elementary pathway that forms a cyclic endoperoxide at that unit.

## Retained pathway

![Retained events in sequence](path.svg)

Brackets with ‡ show proposed bond changes. Electronic labels describe the proposed states.

## First answer

A plausible one-step route is a concerted **[4+2] cycloaddition (hetero-Diels–Alder addition)** of singlet oxygen to the backbone conjugated diene.

**Verified atom changes**

- The conjugated unit is C2=C3–C4=C5, embedded through C1–C2 and C5–C6 in the polyethylene chain.
- Singlet O₂ is supplied as the closed-shell $`a^1\Delta_g`$ state, O7=O8.
- In one six-centre step:
  - C2–O7 and C5–O8 bonds form;
  - C2=C3 and C4=C5 become single bonds;
  - C3–C4 becomes a double bond;
  - O7=O8 becomes a single bond.
- This produces the six-membered endoperoxide ring C2–C3–C4–C5–O8–O7–C2. The polyethylene backbone remains intact through C1–C2 and C5–C6, with no chain cleavage and no net charge or radical formation.

The engine accepted one elementary step and confirmed the target cyclic endoperoxide path. Operation counts were: **1 step, 0 expansions, 0 supplements, 0 withdrawals, 0 rejected step checks**. The declared endpoint quote “forms a cyclic endoperoxide at that unit” matched the ring atoms [2,3,4,5,7,8].

This is a plausible pathway, but the tools verify connectivity, electron bookkeeping and the declared target—not the activation barrier, the degree of concertedness, solvent effects or chain-conformation requirements. No alternative pathway was excluded by these checks.

<details>
<summary>Starting pool, declared endpoint and event ledger</summary>

### Starting pool

Submitted SMILES · `[*:1][CH2:1][CH:2]=[CH:3][CH:4]=[CH:5][CH2:6][*:2].O=O`

Mapped structures in the initial material pool

`*[CH2:1][CH:2]=[CH:3][CH:4]=[CH:5][CH2:6]*`

`[O:7]=[O:8]` · a1Delta_g

### Modelling assumptions

The six-carbon diene segment is one local defect inside an otherwise polyethylene backbone; the two star marks are open continuations along that chain.

Singlet oxygen is present as 1O2 in the stated a1Delta_g state and may be consumed repeatedly because it is in unlimited supply.

The requested cyclic endoperoxide is the six-membered ring formed by bridging the two terminal carbons of the conjugated diene with the two oxygen atoms of one 1O2 molecule.

### Declared endpoint

- chain · `[C&H1]1-[C&H1]=[C&H1]-[C&H1]-O-O-1`

### Event ledger

1. **6-centre cyclic concerted** · C2–C3 2→1 · Form C2–O7 · C3–C4 1→2 · C4–C5 2→1 · Form C5–O8 · O7–O8 2→1 · O7–O8 a1Delta_g→∅

</details>
