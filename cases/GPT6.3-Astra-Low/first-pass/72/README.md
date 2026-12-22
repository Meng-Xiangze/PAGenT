# 72 · Endoperoxide formation at a diene in PE

[All cases](../README.md)  ·  [Operation record](record.json)  ·  [← 71](../71/README.md)  ·  [73 →](../73/README.md)

**Answered** · declared target matched · 5 requests

## Original question

Consider a polyethylene chain containing one conjugated diene unit, –CH2–CH=CH–CH=CH–CH2–, in its backbone, reacting with singlet molecular oxygen (¹O₂). Singlet oxygen is in unlimited supply. Propose a plausible elementary pathway that forms a cyclic endoperoxide at that unit.

## Retained pathway

![Retained events in sequence](path.svg)

Brackets with ‡ show proposed bond changes. Electronic labels describe the proposed states.

## First answer

## Proposed mechanism: singlet oxygen [4+2] cycloaddition

A plausible pathway is a **concerted Diels–Alder-type [4+2] cycloaddition** between the conjugated diene in the polyethylene backbone and singlet molecular oxygen (¹O₂), producing a six-membered cyclic endoperoxide.

### 1. Overall reaction

```text
–CH₂–CH=CH–CH=CH–CH₂–  +  ¹O₂

                 ↓  [4+2] cycloaddition

          O───────O
         /         \
–CH₂–CH             CH–CH₂–
         \         /
          CH ═══ CH
```

The product contains a **1,2-dioxacyclohexene ring** incorporated into the polyethylene backbone.

### 2. Elementary reaction mechanism

Number the backbone carbon atoms as follows:

$$
-\mathrm{CH_2^{(1)}-CH^{(2)}=CH^{(3)}
-CH^{(4)}=CH^{(5)}-CH_2^{(6)}}-
$$

The conjugated diene adopts an accessible **s-cis conformation**, allowing singlet oxygen to approach both terminal carbons of the diene simultaneously.

In a single concerted elementary step, the following bond changes occur:

| Bond | Initial | Final |
|---|---|---|
| C2–C3 | Double | Single |
| C3–C4 | Single | Double |
| C4–C5 | Double | Single |
| C2–O7 | Absent | Single |
| C5–O8 | Absent | Single |
| O7–O8 | Double (formal representation) | Single |

This proceeds through a six-centre cyclic transition state involving the four diene carbons and both oxygen atoms.

### 3. Mechanistic characteristics

- **Reaction type:** Concerted [4+2] cycloaddition.
- **Elementary steps:** One.
- **Oxygen consumption:** One molecule of ¹O₂ per conjugated diene.
- **Intermediate:** No discrete radical or ionic intermediate is required.
- **Product:** Six-membered cyclic endoperoxide containing an intact peroxide linkage (–O–O–) and one residual C=C bond.
- **Polymer backbone:** Preserved without chain scission.
- **Byproducts:** None.

### 4. Pathway verification

The proposed elementary pathway has been structurally verified for atom conservation, charge balance, bond connectivity, and formation of the requested cyclic endoperoxide at the original conjugated diene unit.

The mechanism is chemically plausible provided that polymer-chain mobility permits the reactive s-cis conformation. Its activation barrier and competitiveness against alternative singlet-oxygen reactions, such as the ene reaction, have not been established.

**Conclusion:** Direct singlet-oxygen [4+2] cycloaddition provides a plausible one-step pathway to the requested cyclic endoperoxide without requiring radical initiation or additional reagents.

<details>
<summary>Starting pool, declared endpoint and event ledger</summary>

### Starting pool

Submitted SMILES · `*CC=CC=CC*.O=O`

Mapped structures in the initial material pool

`*[CH2:1][CH:2]=[CH:3][CH:4]=[CH:5][CH2:6]*`

`[O:7]=[O:8]` · a1Delta_g

### Modelling assumptions

Singlet oxygen denotes the lowest singlet state.

Diene stereochemistry is unspecified; a reactive s-cis conformation is accessible.

### Declared endpoint

- chain · `[CH]1-O-O-[CH]-[CH]~[CH]1`

### Event ledger

1. **6-centre cyclic concerted** · C2–C3 2→1 · Form C2–O7 · C3–C4 1→2 · C4–C5 2→1 · Form C5–O8 · O7–O8 2→1 · O7–O8 a1Delta_g→∅

</details>
