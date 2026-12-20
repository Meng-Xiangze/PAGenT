# Case 87

[All questions](../README.md) · [Operation record](record.json)

**reported** · declared target matched · 7 requests

## Original question

A polyethylene chain bears a secondary hydroperoxide group, –CH2–CH(OOH)–CH2–, and triphenyl phosphite is present in unlimited supply, in the dark, without oxygen. Propose a plausible elementary pathway by which the chain hydroperoxide is converted to an alcohol group, –CH2–CH(OH)–CH2–, and triphenyl phosphite is converted to triphenyl phosphate.

## Starting pool

Submitted SMILES · `*CC(OO)C*.c1ccccc1OP(Oc2ccccc2)Oc3ccccc3`

Mapped structures in the initial material pool

`*[CH2:1][CH:2]([O:3][O:4][H:28])[CH2:5]*`

`[cH:6]1[cH:7][cH:8][cH:9][cH:10][c:11]1[O:12][P:13]([O:14][c:15]1[cH:16][cH:17][cH:18][cH:19][cH:20]1)[O:21][c:22]1[cH:23][cH:24][cH:25][cH:26][cH:27]1`

### Modelling assumptions

The polyethylene is a saturated linear chain, and the drawn window is the smallest local segment containing its secondary hydroperoxide group.

Triphenyl phosphite is supplied in excess as stated; one molecule is entered in the initial pool.

No O2, ozone, peroxide other than the substrate, or water is added; the stated condition is dark.

The alcohol product remains attached to the same polyethylene chain, and triphenyl phosphate is the named net product.

## Retained pathway

![Retained steps](path.svg)

Each row shows the participating species. The engine checked these edits against the material pool. It did not establish kinetics, chemical preference or agreement with the original question.

1. **Closed-shell 3-centre relay** · Break O3–O4 · Form O4–P13 · O3 charge 0→-1 · P13 charge 0→1

2. **Closed-shell 3-centre relay** · Form O3–H28 · O4–P13 1→2 · Break O4–H28 · O3 charge -1→0 · P13 charge 1→0

### Declared endpoint

- cleaved · `[O:2]-[O:3]`
- chain · `[C&H1](-[O&H1])(-[C&H2])-[C&H2]`
- formed · `P=O`
- free · `O=P(Oc1ccccc1)(Oc1ccccc1)Oc1ccccc1`

## Computation

no new calculation

## First answer

The pathway is confirmed (path 060cc079f98f, 2 accepted elementary steps, no withdrawals, no rejected checks). It is a classical Perkow-type P(III)→P(V) deoxygenation of a hydroperoxide, needing no O₂, no light and no added base or water.

**Step 1 — nucleophilic O-transfer with O–O cleavage (accepted, n = 2).**
The phosphorus lone pair of triphenyl phosphite (P13) attacks the terminal, hydroxyl-bearing peroxide oxygen O4 while the weak O3–O4 bond breaks in the same three-centre event: P13–O4 formed, O3–O4 broken. This produces an intimate ion pair: a four-coordinate phosphonium [P13–O4(H)]⁺ and the chain alkoxide O3⁻ at the secondary carbon. Charge bookkeeping: P13 0→+1, O3 0→−1, no radicals formed, no bonds to the chain touched. Being an ion pair within the polymer matrix (no bulk ions required), it avoids an unassisted four-centre H shift.

**Step 2 — proton transfer inside the pair plus P=O formation (accepted, n = 3).**
The chain alkoxide O3 takes the hydrogen H28 (originally the hydroperoxide O–H) from O4: O3–H28 formed, O4–H28 broken; O3 −1→0 and O4 0→−1. The resulting P⁺–O⁻ zwitterion is relaxed by the electron rearrangement included in the same committed step: P13–O4 is raised from order 1 to order 2 and both formal charges return to zero, giving neutral O=P(OPh)₃. Both hydrogens were tracked: the O–H proton ends on the chain oxygen, so the secondary hydroperoxide –CH₂–CH(OOH)–CH₂– becomes the secondary alcohol –CH₂–CH(OH)–CH₂– (O3 now bonded to C2 and H28, with the C1–C2–C5 chain intact and both open sites retained), while the peroxide oxygen O4 becomes the phosphoryl oxygen of triphenyl phosphate, which is present as a net new species.

**What the engine verified vs. what it did not.**
- Verified (confirm_path true): loss of the O3–O4 bond, the C–H(O)–C alcohol motif on the chain with the same atom connectivity, the formed P=O, intact C–C chain, and triphenyl phosphate present after the step (only after). Element counts and electron/charge bookkeeping are balanced at every step.
- Not verified: barriers or kinetics. The engine checks connectivity and bookkeeping only; it does not establish that the direct three-centre attack is lower in barrier than a hydroperoxide-first proton transfer or a radical route, nor does it exclude alternatives. No DFT was run here.
- Uncertain in reality: the tightness/ion-pair stabilization of the [phosphonium][alkoxide] intermediate in a crystalline or amorphous polyethylene matrix. A truly concerted variant would likely be higher in barrier (a strained four-centre H transfer plus O–O cleavage), by analogy with the reported penalty for combining acid–base and cleavage steps, but that is a qualitative expectation, not a computed number for this system.
- Analogy caveat: R1 (thermal O–O homolysis of isolated secondary alkyl ROOH) is a different starting system and does not apply here, since the phosphite intercepts the peroxide oxygen before homolysis; A4/A6 (radical O₂ capture) are irrelevant under dark, O₂-free conditions.
