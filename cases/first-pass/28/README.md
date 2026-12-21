# Case 28

[All questions](../README.md) · [Operation record](record.json)

**reported** · declared target matched · 14 requests

## Original question

Consider poly(lactic acid) (PLA) undergoing hydrolysis in alkaline aqueous solution. Propose a plausible sequence of elementary reactions that releases free lactate.

## Starting pool

Submitted SMILES · `[*:1]OC(C)C(=O)[*:2].[OH-].O`

Mapped structures in the initial material pool

`*[O:1][CH:2]([CH3:3])[C:4](*)=[O:5]`

`[O-:6][H:8]`

`[O:7]([H:9])[H:10]`

### Modelling assumptions

The polymer is written as one regular lactyl repeat, [-O-CH(CH3)-C(=O)-], with unspecified chain length and stereochemistry.

Alkaline aqueous medium is represented by hydroxide ion and water; no other catalyst or buffer is stated.

## Retained pathway

![Retained steps](path.svg)

Each row shows the participating species. The engine checked these edits against the material pool. It did not establish kinetics, chemical preference or agreement with the original question.

1. **Closed-shell 3-centre relay** · C4–O5 2→1 · Form C4–O6 · O5 charge 0→-1 · O6 charge -1→0

2. **6-centre cyclic concerted** · C4–O6 1→2 · Break C4–O18 · Break O6–H8 · Form O7–H8 · Break O7–H9 · Form H9–O18

3. **Closed-shell 3-centre relay** · C14–O15 2→1 · Form C14–O21 · O15 charge 0→-1 · O21 charge -1→0

4. **6-centre cyclic concerted** · Form O1–H8 · Break O1–C14 · Break O7–H8 · Form O7–H22 · C14–O21 1→2 · Break O21–H22

### Declared endpoint

- cleaved · `[O:1][C:2](=O)`
- free · `CC(O)C(=O)[O-]`

## Computation

no new calculation

## First answer

The path is confirmed: 4 elementary steps, 2 chain expansions, 1 supplementary hydroxide, 0 withdrawals, 0 rejected step checks. "Confirmed" here means the engine verified bond bookkeeping, electron and charge balance, and the declared endpoint (the broken O–C(=O) linkage at atoms 1–14 in step 4, and free lactate CC(O)C(=O)[O-] with atoms 1–6, 8 appearing on step 4). It does not establish barriers.

## Mechanism: alkaline hydrolysis of the ester links flanking one lactyl unit

Set-up: the pool holds one lactyl repeat CC(O[s1])C(=O)[s2], one hydroxide (O6–H8, atom 6 = –, H8) and one water (O7–H9, H10). I expanded the repeat at both ports, which supplied the flanking residue's carbonyl carbon C14(=O15) attached to O1 (port s1) and the next residue's ester oxygen O18 attached to C4 (port s2). Because alkaline saponification consumes one OH⁻ per ester cleaved, a second hydroxide (O21–H22) was added as an allowed supply. The water O7 serves as proton carrier in both collapses, so it is regenerated at the end (mol_11, O7–H10/H22).

1. **OH⁻ addition at the outgoing carbonyl, step 1.** Hydroxide O6 attacks C4; the C4=O5 π pair moves onto O5. Result: tetrahedral alkoxide C4(OH)(O5⁻)(O18)(C2); O6 loses its negative charge, O5 gains it.
2. **Water-relayed collapse, step 2.** O5 is not the leaving group; the C4–O6 bond becomes the C=O and the ester bond C4–O18 breaks. A six-membered relay through water O7 moves H8 (from the attacking OH) to O7 and H9 (from water) onto O18. Products: the middle residue is now carboxylate C4(=O6)(O5⁻), the next residue ends in a neutral –OH at O18, water O7 is restored.
3. **Second OH⁻ addition at the incoming carbonyl, step 3.** Hydroxide O21 attacks C14; C14=O15 becomes C14–O15⁻. Tetrahedral intermediate C14(OH)(O15⁻)(O1)(C12).
4. **Second water-relayed collapse, step 4.** C14=O21 forms and the ester bond C14–O1 breaks; the same water relay puts H8 back onto O1 (making the lactyl hydroxyl) and returns H22 to O7. Outputs: free lactate O1(H)–C2(CH3)–C4(=O6)(O5⁻) (mol_10, atoms 1–6, 8) and the previous residue as its carboxylate at C14 (mol_12). The verified cleavage is O1–C14, and the new C=O is C14=O21.

Net for the released unit: two ester bonds hydrolysed, two OH⁻ consumed, charge conserved at each step (sum of formal charges 1 → 1, 2 → 2, etc.), no radicals, no photons, medium water throughout.

## What is and is not established

- **Established by the engine:** each step's bond edits, atom and charge balance, Lewis electron count, and the endpoint trace (lactate's O1–C2–C4 skeleton with O1–H8 and carboxylate O5/O6 comes from the expanded actual atoms; the cleaved bond sits on the same step).
- **Precedent-based judgment, not computed:** the preference for a water relay over a tight OH⁻···H⁺ transfer in the collapse (analogous to H1), and the expectation that hydroxide adds to the ester carbonyl in aqueous base. A direct uncatalysed four-centre variant was not tested here, and no barriers were calculated (no DFT was run).
- **Unverified:** actual transition-state geometries/barriers, the lifetime of the two tetrahedral intermediates in bulk water, ion pairing/solvation of the carboxylates, and whether competing pathway such as base-promoted elimination or random chain scission order changes kinetics. Spin, crossing and excited-state issues are irrelevant here (closed-shell singlets throughout).
- **Scope notes:** the repeat is treated as a regular all-lactyl chain with unspecified length/stereochemistry; hydrolysis is shown for one interior residue becoming free lactate, which is the repeating event of full PLA depolymerisation. The previous residue remains a chain carboxylate with its s1 site open (mol_12), and the next residue ends in a hydroxyl (mol_8), so further OH⁻ equivalents continue the same two-step motif down the chain. No step was withdrawn and none was rejected by the engine.
