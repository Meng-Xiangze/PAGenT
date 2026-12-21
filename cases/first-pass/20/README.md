# 20 · Acid hydrolysis of PLA

[All cases](../README.md)  ·  [Operation record](record.json)  ·  [← 19](../19/README.md)  ·  [21 →](../21/README.md)

**Answered** · declared target matched · 31 requests

## Original question

Consider poly(lactic acid) (PLA) undergoing hydrolysis in acidic aqueous solution. Propose a plausible sequence of elementary reactions that releases free lactic acid.

## Retained pathway

![Retained events in sequence](path.svg)

Brackets with ‡ show proposed bond changes. Electronic labels describe the proposed states.

## First answer

## Result

A plausible acid-catalyzed hydrolysis sequence was verified that releases one free lactic acid molecule, `CC(O)C(=O)O`, from a PLA segment in acidic water. The confirmed path is `837cfe67191b`; the endpoint checks are satisfied.

The modeled segment was extended by two repeat units so that one internal lactic-acid unit was flanked by two ester bonds. Hydrolyzing the two acyl–oxygen bonds on either side of that unit releases it as free lactic acid. This is an `A_AC2`-type acid-catalyzed ester hydrolysis, carried out twice.

## Verified elementary sequence

All proton transfers were represented with actual hydronium/water donors and acceptors rather than as bare protons.

### First ester hydrolysis: cleavage of C4–O20

1. **Protonation of carbonyl O5.** Hydronium O7 donates H10 to carbonyl oxygen O5; O5 becomes `+1`, O7 becomes neutral water.
2. **Water attack at C4.** Water O6 attacks the protonated carbonyl C4, forming C4–O6 and reducing C4=O5 from order 2 to 1; O6 becomes `+1`.
3. **Deprotonation of O6.** Water O7 accepts H8 from O6, regenerating hydronium and giving a neutral tetrahedral intermediate.
4. **Protonation of the leaving alkoxy O20.** Hydronium O7 transfers H8 to O20, converting O20 into a protonated alcohol leaving group.
5. **Collapse and C–O cleavage.** The O6 lone pair reforms C4=O6 while C4–O20 breaks, releasing the right-hand chain fragment as its alcohol and giving a protonated carboxylic acid at C4.
6. **Deprotonation of O6.** Water O7 accepts H9, giving the neutral carboxylic acid and regenerating hydronium.

### Second ester hydrolysis: cleavage of C16–O1

7. **Protonation of carbonyl O17.** Hydronium O7 transfers H11 to O17.
8. **Second water attack at C16.** Water O23 attacks protonated C16, forming C16–O23 and reducing C16–O17 to single.
9. **Deprotonation of O23.** Water O7 accepts H24, giving the neutral second tetrahedral intermediate.
10. **Protonation of O1.** Hydronium O7 transfers H9 to O1, making the alkoxy oxygen on the candidate lactic-acid unit a good leaving group.
11. **Collapse and decisive cleavage.** O23 reforms C16=O23 while C16–O1 breaks. This releases atoms 1–6 as neutral lactic acid: O1–C2(CH3)–C4(=O6)–O5H.
12. **Deprotonation of O23.** Water O7 accepts H25, giving the neutral carboxylic acid on the retained chain fragment and regenerating hydronium.

## Confirmed endpoint and bookkeeping

- `confirm_path` reports **confirmed**, with the cleaved ester motif `[C:1](=[O])([C])[O:2]` matched by breaking bond **1–16** in step 11.
- Free lactic acid `CC(O)C(=O)O` is present as `mol_23`, formed from atoms **1, 2, 3, 4, 5, 6**, plus H9 and H10; it has no open sites.
- The other fragments retain their polymer-continuation open sites and are not free lactic acid.
- Operations recorded: **12 accepted elementary steps**, **2 chain expansions**, **1 water supply addition**, **0 withdrawals**, and **1 rejected step check**.
- The rejected check was only an `ambiguous_direction` error in a reversible-rule call; rerunning the same step with `direction: "forward"` succeeded. It was **not** a rejected chemical transformation.
- Two water molecules are consumed—one for each ester hydrolysis—while hydronium is regenerated as the acid catalyst.

This verifies structural and electron-bookkeeping feasibility within the declared structures; it does not establish a unique mechanism, transition-state barriers, tacticity effects, or kinetics.

<details>
<summary>Starting pool, declared endpoint and event ledger</summary>

### Starting pool

Submitted SMILES · `[*:1]OC(C)C(=O)[*:2].[OH2].[OH3+]`

Mapped structures in the initial material pool

`*[O:1][CH:2]([CH3:3])[C:4](*)=[O:5]`

`[O:6]([H:8])[H:9]`

`[O+:7]([H:10])([H:11])[H:12]`

### Modelling assumptions

The PLA is treated as a regular linear polyester of racemic/unspecified alpha-carbon stereochemistry; no tacticity is specified.

Water is present as bulk aqueous medium, and hydronium represents the acidic catalyst.

The question asks for a plausible elementary sequence, not a unique or kinetically proven mechanism.

### Declared endpoint

- cleaved · `[C:1](=[O])([C])[O:2]`
- free · `CC(O)C(=O)O`

### Event ledger

1. **Closed-shell 3-centre relay** · Form O5–H10 · Break O7–H10 · O5 charge 0→1 · O7 charge 1→0
2. **Closed-shell 3-centre relay** · C4–O5 2→1 · Form C4–O6 · O5 charge 1→0 · O6 charge 0→1
3. **Closed-shell 3-centre relay** · Break O6–H8 · Form O7–H8 · O6 charge 1→0 · O7 charge 0→1
4. **Closed-shell 3-centre relay** · Break O7–H8 · Form H8–O20 · O7 charge 1→0 · O20 charge 0→1
5. **Closed-shell 3-centre relay** · C4–O6 1→2 · Break C4–O20 · O6 charge 0→1 · O20 charge 1→0
6. **Closed-shell 3-centre relay** · Break O6–H9 · Form O7–H9 · O6 charge 1→0 · O7 charge 0→1
7. **Closed-shell 3-centre relay** · Break O7–H11 · Form H11–O17 · O7 charge 1→0 · O17 charge 0→1
8. **Closed-shell 3-centre relay** · C16–O17 2→1 · Form C16–O23 · O17 charge 1→0 · O23 charge 0→1
9. **Closed-shell 3-centre relay** · Form O7–H24 · Break O23–H24 · O7 charge 0→1 · O23 charge 1→0
10. **Closed-shell 3-centre relay** · Form O1–H9 · Break O7–H9 · O1 charge 0→1 · O7 charge 1→0
11. **Closed-shell 3-centre relay** · Break O1–C16 · C16–O23 1→2 · O1 charge 1→0 · O23 charge 0→1
12. **Closed-shell 3-centre relay** · Form O7–H25 · Break O23–H25 · O7 charge 0→1 · O23 charge 1→0

</details>
