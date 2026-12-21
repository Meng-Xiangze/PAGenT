# Case 67

[All questions](../README.md) · [Operation record](record.json)

**reported** · declared target matched · 13 requests

## Original question

Poly(ethylene oxide) (PEO, repeating unit *CCO*) undergoes photo-oxidation under UV light in air. Assume a discrete trace of tert-butyl hydroperoxide (t-BuOOH, CC(C)(C)OO) is already present as a peroxide photoinitiator. Propose a plausible elementary pathway that forms a backbone α-ether hydroperoxide group (–CH(OOH)–O–) on the PEO chain. The hydroperoxide must still be on the polymer at the end.

## Starting pool

Submitted SMILES · `[*]CCOCC[*].CC(C)(C)OO.O=O`

Mapped structures in the initial material pool

`*[CH2:1][CH2:2][O:3][CH2:4][CH2:5]*`

`[CH3:6][C:7]([CH3:8])([CH3:9])[O:10][O:11][H:14]`

`[O:12]=[O:13]` · X3Sigma_g-

### Modelling assumptions

The drawn window *CCOCC* is a local segment of a longer linear PEO chain; the continuation beyond each * is unspecified but preserved.

Air is represented only by its O2 component as triplet O=O; other air components are not included.

The stated trace t-BuOOH photoinitiator is included, and no additional water is assumed.

UV illumination is treated as unbounded in dose (photons null), and no bulk solvent phase is specified.

The target alpha-ether carbon is any backbone CH2 adjacent to an ether O in the PEO window; no specific site is preselected.

## Retained pathway

![Retained steps](path.svg)

Each row shows the participating species. The engine checked these edits against the material pool. It did not establish kinetics, chemical preference or agreement with the original question.

1. **Homolysis ↔ recombination** · Break O10–O11 · O10 unpaired e⁻ 0→1 · O11 unpaired e⁻ 0→1

2. **Radical 3-centre relay** · Form O11–H15 · C2 implicit H 2→1 · C2 unpaired e⁻ 0→1 · O11 unpaired e⁻ 1→0

3. **Homolysis ↔ recombination** · Form C2–O12 · O12–O13 2→1 · C2 unpaired e⁻ 1→0 · O13 unpaired e⁻ 0→1 · O12–O13 triplet→∅

4. **Radical 3-centre relay** · Form O13–H16 · C4 implicit H 2→1 · C4 unpaired e⁻ 0→1 · O13 unpaired e⁻ 1→0

5. **Homolysis ↔ recombination** · Form C4–O10 · C4 unpaired e⁻ 1→0 · O10 unpaired e⁻ 1→0

### Declared endpoint

- chain · `[C&H1](-O-[O&H1])(-O-C)-C`

## Computation

no new calculation

## First answer

PAGenT — verified pathway (5 accepted elementary steps, 0 expansions, 0 supplies, 0 withdrawals, 0 rejected checks; path confirmed).

Starting pool: PEO segment atoms 1–5 (`*–C1–C2–O3–C4–C5–*`), trace t-BuOOH (C6–C10, O10–O11–H14), and triplet O2 (O12–O13).

1. **UV photoinitiation / O–O homolysis**\
   One photon was recorded on the homolysis of O10–O11 of t-BuOOH. This breaks the peroxide bond and produces the tert-butoxyl radical O10• and hydroxyl radical O11•(H14).\
   *Engine note:* photon absorption and electronic evolution are not verified by the engine; the radical-pair spin coupling is unassigned.

2. **α-Ether H abstraction by •OH**\
   O11•(H14) abstracts H15 from C2 of the PEO α-carbon. Bonds changed: O11–H15 formed, C2–H15 broken. Products: water (O11 with H14 and H15) and a backbone α-ether radical at C2.

3. **O2 capture by the polymer radical**\
   Triplet O2 adds at C2: C2–O12 is formed, and O12–O13 is reduced from double to single bond. O13 retains the unpaired electron, giving the polymer-bound peroxyl radical `–C2(•O–O•?)` in the engine’s unpaired-electron bookkeeping—more explicitly, C2–O12–O13•.

4. **Intramolecular H transfer to form the hydroperoxide**\
   O13• abstracts H16 from the neighboring backbone α-carbon C4. Bonds changed: O13–H16 formed, C4–H16 broken. This gives the required PEO-bound hydroperoxide at C2 (`C2–O12–O13–H16`) and moves the radical to C4. The engine reported a C4···O13 sampled distance of 3.56/3.84 Å; that is only a geometric clue, not a calculated barrier.

5. **Radical–radical termination**\
   The remaining C4 radical recombines with the tert-butoxyl radical O10•: C4–O10 formed, both unpaired electrons consumed. This closes the radical chain without touching the C2 hydroperoxide.

Confirmed product features:
- The polymer retains its PEO chain and open continuations s1 at C1 and s2 at C5.
- C2 is now `[C&H1]` bonded to the chain, to ether O3, and to the hydroperoxide O12–O13–H16.
- `confirm_path` matched the required chain motif `[C&H1](-O-[O&H1])(-O-C)-C` using atoms 1, 2, 3, 4, 12, 13. Thus the α-ether hydroperoxide remains attached to the polymer.
- Also present: water (O11, H14, H15) and the tert-butoxy group attached at C4 via O10. No unpaired electrons remain.

Uncertainties: the engine verifies atom connectivity, bond changes, electron bookkeeping and the declared endpoint, not kinetic barriers, cage escape, triplet/singlet spin evolution, or whether competing H abstractions dominate. No local DFT was run, and no untested alternative is claimed to be excluded.
