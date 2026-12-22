# 11 · PET scission to vinyl ester and acid ends

[All cases](../README.md)  ·  [Operation record](record.json)  ·  [← 10](../10/README.md)  ·  [12 →](../12/README.md)

**Answered** · declared target matched · 6 requests

## Original question

Poly(ethylene terephthalate) is heated in the dark without oxygen. Propose a plausible elementary pathway by which a backbone ester linkage is cleaved, giving a vinyl ester chain end and a carboxylic acid chain end.

## Retained pathway

![Retained events in sequence](path.svg)

Brackets with ‡ show proposed bond changes. Electronic labels describe the proposed states.

## First answer

A plausible simplest pathway is a **one-step, intramolecular, six-membered syn β-elimination**—the classical thermal ester-pyrolysis route. It requires no oxygen, water, radical initiator, or ionic intermediate, so it fits dark heating in the absence of oxygen.

Using the numbered PET window:

- The ester carbonyl is **C13(=O14)–O15–C16H₂–C17H₂–O18–…**
- The β-C–H bond is **C17–H29**.
- In the six-membered transition-state array\
  **H29···O14–C13–O15–C16–C17**, the changes are:
  - **C17–H29** breaks;
  - **C16–C17** becomes a double bond;
  - **O15–C16** breaks;
  - the C13=O14 π bond is consumed as **O14–H29** forms;
  - **C13–O15** becomes the new carbonyl double bond.

The resulting fragments are exactly:

- a **vinyl ester chain end**,\
  **CH₂=C(H)–O18–C19(=O)–Ar**, from C16=C17; and
- a **carboxylic acid chain end**,\
  **Ar–C13(=O15)–O14H**, bearing the transferred β-hydrogen.

Thus the carboxylic acid oxygen that receives the hydrogen is the original carbonyl oxygen O14, while the former alkoxy oxygen O15 becomes the acid carbonyl oxygen. All atoms remain neutral and closed-shell; the overall atom and charge counts are conserved.

The structural path was verified: cleavage of **O15–C16**, formation of the vinyl ester end, and formation of the carboxylic acid end all trace to the single accepted step. No auxiliary supply, expansion, photon, withdrawal, or rejected step was used.

This is a **plausible mechanism**, not a claim that the barrier or absolute rate was calculated here. Remaining unchecked points include the actual barrier in the PET solid/crystalline environment, competing radical or other thermal-degradation channels, and whether chain packing or mobility favors this conformation.

<details>
<summary>Starting pool, declared endpoint and event ledger</summary>

### Starting pool

Submitted SMILES · `[*:1][O:1][CH2:2][CH2:3][O:4][C:5](=[O:6])[c:7]1[cH:8][cH:9][c:10]([cH:11][cH:12]1)[C:13](=[O:14])[O:15][CH2:16][CH2:17][O:18][C:19](=[O:20])[c:21]1[cH:22][cH:23][c:24]([cH:25][cH:26]1)[C:27](=[O:28])[*:2]`

Mapped structures in the initial material pool

`*[O:1][CH2:2][CH2:3][O:4][C:5](=[O:6])[c:7]1[cH:8][cH:9][c:10]([C:13](=[O:14])[O:15][CH2:16][CH2:17][O:18][C:19](=[O:20])[c:21]2[cH:22][cH:23][c:24]([C:27](*)=[O:28])[cH:25][cH:26]2)[cH:11][cH:12]1`

### Modelling assumptions

The input is an intact linear PET backbone; only one local ester O–CH2 cleavage is examined in this window.

The two written continuations are open polymer ports; the material is regular PET and no oxygen or water is supplied because heating is in the dark without oxygen.

The particular equivalent backbone ester linkage chosen here is O15–CH2(16); all other equivalent ester linkages follow the same pathway.

Unrequested elementary intermediates and byproducts are inferred in the explanation and are not locked as mandatory endpoints.

### Declared endpoint

- cleaved · `[O:15]-[C&H2:16]`
- chain · `[C&H2]=[C&H1]-O-C(=O)-c`
- chain · `c-C(=O)-[O&H1]`

### Event ledger

1. **6-centre cyclic concerted** · C13–O14 2→1 · C13–O15 1→2 · Form O14–H29 · Break O15–C16 · C16–C17 1→2 · C17 implicit H 2→1

</details>
