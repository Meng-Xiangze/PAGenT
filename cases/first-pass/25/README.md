# Case 25

[All questions](../README.md) · [Operation record](record.json)

**reported** · declared target matched · 9 requests

## Original question

A polyoxymethylene chain ends in a hemiacetal –CH2OH group and is in contact with a trace of acid and water. Propose a plausible elementary pathway by which this chain end releases formaldehyde.

## Starting pool

Submitted SMILES · `[*:6][O:1][CH2:2][O:3][CH2:4][OH:5].[OH2:10].[OH3+:11]`

Mapped structures in the initial material pool

`*[O:1][CH2:2][O:3][CH2:4][O:5][H:12]`

`[O:10]([H:13])[H:14]`

`[O+:11]([H:15])([H:16])[H:17]`

### Modelling assumptions

The drawn window is the shortest convenient POM segment terminating in the requested -O-CH2OH hemiacetal, with one open continuation at the other end.

Trace acid is represented by one hydronium ion and contact with water by explicit water molecules.

The counterion of the trace acid and any polymer end beyond the open continuation are not structurally specified.

## Retained pathway

![Retained steps](path.svg)

Each row shows the participating species. The engine checked these edits against the material pool. It did not establish kinetics, chemical preference or agreement with the original question.

1. **Closed-shell 3-centre relay** · Form O3–H15 · Break O11–H15 · O3 charge 0→1 · O11 charge 1→0

2. **Heterolysis ↔ coordination** · Break O3–C4 · C4–O5 1→2 · O3 charge 1→0 · O5 charge 0→1

3. **Closed-shell 3-centre relay** · Break O5–H12 · Form O10–H12 · O5 charge 1→0 · O10 charge 0→1

### Declared endpoint

- free · `[CH2]=O`

## Computation

no new calculation

## First answer

The pathway is confirmed in the engine (path `2cdaa465f3dc`, 3 elementary steps, endpoint `[CH2]=O` matched as a free product on atoms 4–5, zero rejected checks, zero withdrawals).

## Starting structure (pool)
Window `[*:6][O:1][CH2:2][O:3][CH2:4][OH:5]` plus one hydronium `[OH3+:11]` and one water `[OH2:10]`, medium = water. The hemiacetal terminus is O3–C4–O5(H12): O3 is the chain ether oxygen and O5 the terminal hydroxyl.

## Verified mechanism (acid-catalysed hemiacetal cleavage of the chain end)

**Step 1 — proton transfer from hydronium to the leaving oxygen O3** (`primitive.polar_3center_relay`, a=3, b=H15, c=11; forward)
- O11–H15 1→0, O3–H15 0→1; charge O11 +1→0, O3 0→+1.
- Result: the chain ether oxygen is now an oxonium (O3H⁺), water (O11H₂) is released. The proton charge never separates into an extra ion pair; the cation is simply transferred from hydronium to the hemiacetal.

**Step 2 — C4–O3 heterolysis with carbonyl π-bond formation** (`primitive.heterolysis_coordination`, a=4, b=3; forward, plus `electron_rearrangement`)
- O3–C4 1→0 (O3 takes the bond pair and returns to neutral, becoming the new chain-end –OH); C4–O5 1→2 (π bond); formal charges: O3 +1→0, C4 +1 was generated then relocated so that O5 ends +1 (O-protonated formaldehyde, CH₂=OH⁺).
- The engine's rule product was the hydroxycarbenium HØ–CH₂⁺; the accompanying O5 lone pair → C4 π donation is the resonance/Lewis form of the same cation, recorded as the electron rearrangement (bond 4–5 order 2, atom 4 charge 0, atom 5 charge +1). No σ bonds or hydrogens were added or removed.
- Chain fragment after the step: atoms 1–2–3–H15, i.e. `…O1–CH₂–O3H`, still carrying its open continuation s1 — the POM chain is shortened by one oxymethylene unit and retains exactly the same hemiacetal end group.

**Step 3 — deprotonation of the protonated formaldehyde by water** (`primitive.polar_3center_relay`, a=10, b=H12, c=5; forward)
- O10–H12 0→1, O5–H12 1→0; charges O10 0→+1, O5 +1→0.
- Result: neutral formaldehyde (atoms 4–5, C=O order 2, two H on C4) is released and hydronium (mol_9, O10H₃⁺) is regenerated — closing the acid catalytic cycle, so the trace acid is not consumed.

## What the engine verified vs. what it did not
- Verified: bond edits (one path per step, no spurious rings), atom and charge balance for every step, closed-shell singlet throughout, and that the free formaldehyde molecule (atoms 4–5) descends from the edited atoms of all three steps; the shortened hemiacetal chain (mol_6) retains its open site and CH₂–O connectivity.
- Not verified: barriers, TS geometries or kinetics. I did not run local DFT; the check was topological/electronic-bookkeeping only. In water the direct hydronium→O3 transfer of step 1 would in reality be solvent-relayed, and step 2 is a contact-ion-pair-like cleavage whose barrier would depend on solvation; an alternative concerted water- or hydronium-assisted six-centre elimination (breaking C4–O3 while O5–H relays to solvent) is a chemically reasonable variant that this exploration did not test and the engine cannot exclude. Also, step 2's cation was written as the O-protonated resonance form; the engine's bookkeeping accepts it, but which resonance contributor is the true TS is not settled by these calls.
