# 29 · Terephthalate release from PET in base

[All cases](../README.md)  ·  [Operation record](record.json)  ·  [← 28](../28/README.md)  ·  [30 →](../30/README.md)

**Answered** · declared target matched · 22 requests

## Original question

Consider poly(ethylene terephthalate) (PET) undergoing hydrolysis in alkaline aqueous solution. Propose a plausible sequence of elementary reactions that releases free terephthalate.

## Retained pathway

![Retained events in sequence](path.svg)

Brackets with ‡ show proposed bond changes. Electronic labels describe the proposed states.

## First answer

Path confirmed (`e83edcec39c7`, endpoint verified). Here is the mechanism.

## Verified sequence — alkaline hydrolysis of PET releasing free terephthalate

Pool: PET repeat `[O–(CH₂)₂–O–C(=O)]–C₆H₄–[C(=O)]` with one repeat unit on each side, in water, plus hydroxide supplies. The terephthalate unit tracked is C5(=O6)···ring C7–C12···C13(=O14), with its left ester C5–O4 and right ester C13–O20 (O20 revealed by expanding the chain at site s2).

| step | elementary reaction | numbered atoms | verified change |
|---|---|---|---|
| 1 | OH⁻ adds to left carbonyl C5 | O29 → C5, O6 | C5–O6 2→1, C5–O29 0→1; O29 −1→0, O6 0→−1 (tetrahedral alkoxide) |
| 2 | collapse, alkoxide expulsion | O4 leaves C5 | C5–O4 1→0, C5–O6 1→2; O4 0→−1 (first acyl–O cleavage) |
| 3 | deprotonation of the resulting COOH | H30 (on O29) → O31 | O29–H30 broken, O31–H30 formed; O29 0→−1 (carboxylate) |
| 4 | OH⁻ adds to right carbonyl C13 | O33 → C13, O14 | C13–O14 2→1, C13–O33 0→1; O33 −1→0, O14 0→−1 |
| 5 | collapse, alkoxide expulsion | O20 leaves C13 | C13–O20 1→0, C13–O14 1→2; O20 0→−1 (second acyl–O cleavage) |
| 6 | deprotonation of the second COOH | H34 (on O33) → O35 | O33–H34 broken, O35–H34 formed; O33 0→−1 |

**Product check** (engine): the `cleaved` requirement `[C:1](=[O])-[O:3]` matches the broken bond **C5–O4 at step 2**, and the `free` requirement `[O-]C(=O)c1ccc(C(=O)[O-])cc1` is matched by **mol_14** — benzene-1,4-dicarboxylate dianion with both carboxylates on the original benzoate carbons C5 (O29⁻) and C13 (O33⁻), carrying C7–C12 of the benzene ring. Two waters (mol_8, mol_15) were released by the two deprotonations. The leftovers are the expected non-terephthalate fragments: mol_4 (`⁻O–CH₂–CH₂–O–` continuing into the previous unit) and mol_12 (a truncated neighbour unit ending in alkoxide O20⁻), i.e. the second ester's counterparts.

## Chemical reading
Standard base-catalysed ester saponification: nucleophilic addition → tetrahedral alkoxide → collapse expelling alkoxide → irreversible deprotonation. Each ester consumed 2 OH⁻, releasing 1 H₂O; the two alkoxides left (O4, O20) would be protonated by water in bulk, which is the source of the net OH⁻ regeneration. The driving force is the low pKa of the aromatic carboxylic acid and the poor leaving ability of aryl carboxylate relative to alkoxide under basic conditions. Both additions are written as direct intermolecular attack because the medium is aqueous hydroxide with no proton-shuttle needed; a concerted collapse/proton-transfer relay (analogy A3/H1: water relays lowered barrier for tetrahedral-intermediate breakdown) is a plausible lower-energy variant I did **not** test.

## Unchecked requirements and caveats
- Barriers were not computed; the order "addition/collapse then separate deprotonation" is mechanistic convention, not established by the engine. Only bonds, electron and charge bookkeeping, and declared targets were verified.
- The chain was truncated to one repeat unit on each side; the flanking ester C16–O17 (next unit) was left untouched, so no statement is made about ester cleavage occurring preferentially at chain ends versus interior.
- One step check was rejected for a missing direction flag (`ambiguous_direction`) and re-run — a tool/input issue, not a chemical failure; no withdrawals occurred.
- The remaining alkoxides were not protonated to alcohol ends in the pool; that is a bookkeeping choice, not a claim that they persist.

<details>
<summary>Starting pool, declared endpoint and event ledger</summary>

### Starting pool

Submitted SMILES · `[*:1]OCCOC(=O)c1ccc(cc1)C(=O)[*:2]`

Mapped structures in the initial material pool

`*[O:1][CH2:2][CH2:3][O:4][C:5](=[O:6])[c:7]1[cH:8][cH:9][c:10]([C:13](*)=[O:14])[cH:11][cH:12]1`

### Modelling assumptions

PET is represented by its regular ethylene terephthalate repeat unit with open continuation sites at the ester junction.

Alkaline aqueous conditions imply hydroxide/water as the attacking medium; no temperature or catalyst is specified.

"Free terephthalate" is taken to mean the fully deprotonated benzene-1,4-dicarboxylate dianion.

### Declared endpoint

- cleaved · `[C:1](=[O])-[O:3]`
- free · `[O-]C(=O)c1ccc(cc1)C(=O)[O-]`

### Event ledger

1. **Closed-shell 3-centre relay** · C5–O6 2→1 · Form C5–O29 · O6 charge 0→-1 · O29 charge -1→0
2. **Closed-shell 3-centre relay** · Break O4–C5 · C5–O6 1→2 · O4 charge 0→-1 · O6 charge -1→0
3. **Closed-shell 3-centre relay** · Break O29–H30 · Form H30–O31 · O29 charge 0→-1 · O31 charge -1→0
4. **Closed-shell 3-centre relay** · C13–O14 2→1 · Form C13–O33 · O14 charge 0→-1 · O33 charge -1→0
5. **Closed-shell 3-centre relay** · C13–O14 1→2 · Break C13–O20 · O14 charge -1→0 · O20 charge 0→-1
6. **Closed-shell 3-centre relay** · Break O33–H34 · Form H34–O35 · O33 charge 0→-1 · O35 charge -1→0

</details>
