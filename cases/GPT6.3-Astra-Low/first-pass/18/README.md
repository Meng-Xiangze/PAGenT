# 18 · Triene ring closure in PE

[All cases](../README.md)  ·  [Operation record](record.json)  ·  [← 17](../17/README.md)  ·  [19 →](../19/README.md)

**Answered** · declared target matched · 5 requests

## Original question

Consider a polyethylene chain containing one conjugated triene unit, –CH2–CH=CH–CH=CH–CH=CH–CH2–, in its backbone, heated in the dark without oxygen. Propose a plausible elementary pathway that forms a six-membered ring from that unit.

## Retained pathway

![Retained events in sequence](path.svg)

Brackets with ‡ show proposed bond changes. Electronic labels describe the proposed states.

## First answer

A plausible pathway is a **thermal 6π electrocyclic ring closure** of the conjugated triene, producing a **1,3-cyclohexadiene unit** embedded in the polyethylene backbone.

### 1. Reaction scheme

Number the backbone carbon atoms as follows:

```text
–CH₂–CH=CH–CH=CH–CH=CH–CH₂–
  1   2  3  4  5  6  7  8
              │
              │ Δ (heat, dark, oxygen-free)
              ▼
           CH—CH
          ╱╱    ╲╲
        CH        CH
         │        │
 –CH₂–––CH────────CH–––CH₂–
```

The six carbon atoms of the original conjugated triene constitute the newly formed ring.

### 2. Elementary mechanism

The reaction proceeds through a **single concerted, six-centre pericyclic transition state**, involving the simultaneous redistribution of six π electrons.

| Bond | Initial | Final |
|---|---|---|
| C2–C3 | Double | Single |
| C3–C4 | Single | Double |
| C4–C5 | Double | Single |
| C5–C6 | Single | Double |
| C6–C7 | Double | Single |
| C2–C7 | Absent | Single (new σ bond) |

The net transformation is:

$$
\boxed{3\pi \longrightarrow 2\pi+1\sigma}
$$

No radical or ionic intermediate is required.

### 3. Orbital-symmetry justification

According to the **Woodward–Hoffmann rules**:

- The conjugated triene contains six π electrons.
- It is a $`4n+2`$ electron system, with $`n=1`$.
- Under thermal conditions, the symmetry-allowed electrocyclic closure is **disrotatory**.
- The terminal p orbitals rotate in opposite directions to achieve constructive overlap and form the new C2–C7 σ bond.

### 4. Mechanistic assumptions and verification

The proposed pathway requires a suitable configuration of the triene, particularly a **Z central double bond**, and sufficient conformational flexibility to bring its terminal carbons together.

The mechanism has been structurally verified:

- **Elementary steps:** 1
- **Six-membered ring formation:** Confirmed
- **Polymer backbone continuity:** Preserved
- **Atom and charge balance:** Preserved
- **External reagents or photons:** None
- **Radical intermediates:** None

The verification establishes the bond rearrangement, not the activation barrier or accessibility of the reactive conformation within the polymer matrix.

**Conclusion:** A thermally allowed, concerted, disrotatory 6π electrocyclization provides a plausible oxygen-independent pathway for intramolecular ring formation in the unsaturated polyethylene backbone.

<details>
<summary>Starting pool, declared endpoint and event ledger</summary>

### Starting pool

Submitted SMILES · `*CC=CC=CC=CC*`

Mapped structures in the initial material pool

`*[CH2:1][CH:2]=[CH:3][CH:4]=[CH:5][CH:6]=[CH:7][CH2:8]*`

### Modelling assumptions

Double-bond configurations are unspecified; assume a Z central double bond and access to a folded conformation.

### Declared endpoint

- chain · `{'ring_size': 6, 'path': 'C~C~C~C~C~C', 'from_groups': ['[CH]=[CH]-[CH]=[CH]-[CH]=[CH]']}`

### Event ledger

1. **6-centre cyclic concerted** · C2–C3 2→1 · Form C2–C7 · C3–C4 1→2 · C4–C5 2→1 · C5–C6 1→2 · C6–C7 2→1

</details>
