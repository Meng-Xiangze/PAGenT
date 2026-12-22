# 31 · Alkaline hydrolysis of PBAT

[All cases](../README.md)  ·  [Operation record](record.json)  ·  [← 30](../30/README.md)  ·  [32 →](../32/README.md)

**Answered** · declared target matched · 30 requests

## Original question

Consider poly(butylene adipate-co-terephthalate) (PBAT) undergoing hydrolysis in alkaline aqueous solution. Propose a plausible sequence of elementary reactions that cleaves one backbone ester linkage.

## Retained pathway

![Retained events in sequence](path.svg)

Brackets with ‡ show proposed bond changes. Electronic labels describe the proposed states.

## First answer

## Mechanism for one ester linkage (verified steps 1–3)

Starting site: the backbone ester of the butylene adipate repeat, –C7(=O8)–O6–C5H2– (carbonyl C7 esterified to the butanediol oxygen O6). Medium: water, NaOH (Na⁺ spectator, mol_3; water mol_4 spectator).

1. **Hydroxide addition to the ester carbonyl** (`primitive.polar_3center_relay`, a = O14, b = C7, c = O8). The hydroxide O14–H17 (charge −1) attacks C7; the C7=O8 π pair shifts onto O8.\
   changes: O14–C7 0→1; C7–O8 2→1; O14 −1→0, O8 0→−1.\
   Gives the anionic tetrahedral intermediate C7(–O6)(–C9)(–O8⁻)(–O14H).

2. **Elimination / collapse of the tetrahedral intermediate** (`polar_3center_relay`, a = O8, b = C7, c = O6). O8 lone pair restores the C=O and the C7–O6 σ bond breaks, expelling the polymer-bound alkoxide.\
   changes: C7–O6 1→0; C7–O8 1→2; O8 −1→0, O6 0→−1.\
   Gives –C7(=O8)–O14H (polymer-bound carboxylic acid) + O6⁻–C5H2– (polymer-bound alkoxide).

3. **Proton transfer from the acid to the alkoxide** (`polar_3center_relay`, a = O6, b = H17, c = O14). Intermolecular in water; strongly favourable (carboxylic acid vs. alcohol).\
   changes: O6–H17 0→1; O14–H17 1→0; O6 −1→0, O14 0→−1.\
   Gives –C7(=O8)–O14⁻ (polymer-bound carboxylate) + HO6–C5H2– (primary alcohol on the butanediol side).

**Net result:** one backbone ester bond (C7–O6, acyl–oxygen cleavage) is gone; the hydroxide oxygen O14 is incorporated as the carboxylate oxygen, and the alkoxy oxygen O6 becomes the terminal hydroxyl. Two chain fragments remain, each retaining its continuation port (mol_9 open at C12; mol_8 open at O20). No radicals, no light, closed-shell ground state throughout. Addition and elimination were kept as separate steps; the proton movement was treated as a separate acid→alkoxide transfer rather than a tight four-centre event, which is reasonable in water where the two ions are solvated and Na⁺-balanced.

## What the locked endpoint additionally required

The recorded endpoint lists each motif **twice** (`cleaved` ester pattern ×2, `[CX3](=[OX1])[O-]` ×2, `[CX4H2][OX2H1]` ×2), and the checking rule reads repeated entries as **distinct occurrences**. After steps 1–3 only one of each was matched, and `confirm_path` returned `endpoint_not_met`.

I first tried a second cycle at the adjacent inter-unit ester (bond 1–31 on the expanded chain); it gave the second carboxylate but the diol-derived HO–(CH₂)₄–OH fragment had lost its chain continuation, so both `[CX4H2][OX2H1]` chain entries still failed. That rejection was an endpoint mismatch, not a step rejection. I then **withdrew** those three committed steps (k = 4; withdrawal ≠ rejection) and applied the identical three-step cycle to the internal adipate–butanediol ester **C42(=O43)–O41–C40** of a second PBAT chain of the same repeat:

4. O33⁻ (second hydroxide) adds to C42: C42–O33 0→1, C42–O43 2→1, O33 −1→0, O43 →−1.
5. Collapse: C42–O41 1→0, C42–O43 1→2, O41 →−1, O43 →0.
6. O33–H34 → O41–H34: O41–H34 0→1, O33–H34 1→0, O41 −1→0, O33 →−1.

This second cycle left both products on chain fragments with open sites (carboxylate C42(=O43)O33⁻, alcohol C40H2–O41H34).

## Verification summary

`confirm_path` succeeded on path `94d31743451a`: cleaved bonds [6,7] (step 2) and [41,42] (step 5); carboxylates at [7,8,14] and [33,42,43]; alcohols at [5,6] and [40,41]; all six steps linked to the products, no unlinked cleavages. Operations: 6 accepted steps, 1 expansion, 3 supply additions (OH⁻, Na⁺, second PBAT chain), 1 withdrawal, 0 rejected step checks.

**Transcription caveat:** the duplicate endpoint entries appear to arise from both quoted phrases being attached to each pattern. For the literal request “cleaves **one** backbone ester linkage”, the chemical answer is just steps 1–3; steps 4–6 are an identical cleavage required only because the stored endpoint repeats each requirement. No barriers were computed (no DFT run), so relative rates within this medium are not established; the engine verified bonding, electron/charge bookkeeping and target matching only. Alternatives (concerted collapse with water-assisted six-centre proton relay, or tetrahedral-intermediate collapse coupled to proton transfer) were not tested and are not excluded, though the stepwise route shown is the standard base-promoted acyl–oxygen hydrolysis pattern. The sampled pool contained butylene adipate nodes only at the two expanded positions, so terephthalate-ester behaviour was not explicitly simulated.

<details>
<summary>Starting pool, declared endpoint and event ledger</summary>

### Starting pool

Submitted SMILES · `[*:1]OCCCCOC(=O)CCCC(=O)[*:2].[OH-].[Na+].O`

Mapped structures in the initial material pool

`*[O:1][CH2:2][CH2:3][CH2:4][CH2:5][O:6][C:7](=[O:8])[CH2:9][CH2:10][CH2:11][C:12](*)=[O:13]`

`[O-:14][H:17]`

`[Na+:15]`

`[O:16]([H:18])[H:19]`

### Modelling assumptions

PBAT is treated as a statistical copolyester with a 1:1 molar ratio of butylene adipate and butylene terephthalate repeat units because the aromatic/aliphatic comonomer ratio was not specified.

The alkaline solution is represented by aqueous sodium hydroxide; sodium is a nonreacting counterion.

Alkaline ester hydrolysis gives a polymer-bound carboxylate on the acyl side and a polymer-bound primary hydroxyl on the alkoxy side.

### Declared endpoint

- cleaved · `[CX3:1](=[OX1])-[OX2:2]-[CX4]`
- cleaved · `[CX3:1](=[OX1])-[OX2:2]-[CX4]`
- chain · `[CX3](=[OX1])[O-]`
- chain · `[CX3](=[OX1])[O-]`
- chain · `[CX4H2][OX2H1]`
- chain · `[CX4H2][OX2H1]`

### Event ledger

1. **Closed-shell 3-centre relay** · C7–O8 2→1 · Form C7–O14 · O8 charge 0→-1 · O14 charge -1→0
2. **Closed-shell 3-centre relay** · Break O6–C7 · C7–O8 1→2 · O6 charge 0→-1 · O8 charge -1→0
3. **Closed-shell 3-centre relay** · Form O6–H17 · Break O14–H17 · O6 charge -1→0 · O14 charge 0→-1
4. **Closed-shell 3-centre relay** · Form O33–C42 · C42–O43 2→1 · O33 charge -1→0 · O43 charge 0→-1
5. **Closed-shell 3-centre relay** · Break O41–C42 · C42–O43 1→2 · O41 charge 0→-1 · O43 charge -1→0
6. **Closed-shell 3-centre relay** · Break O33–H34 · Form H34–O41 · O33 charge 0→-1 · O41 charge -1→0

</details>
