# Case 59

[All questions](../README.md) · [Operation record](record.json)

**reported** · declared target matched · 14 requests

## Original question

A polyethylene chain containing one ketone group, –CH2–C(=O)–CH2–, in its backbone is left in sunlight. Propose a plausible elementary pathway by which the chain breaks at that ketone, giving a methyl-ketone chain end on one fragment and a vinyl chain end on the other.

## Starting pool

Submitted SMILES · `[*:1]CCCC(=O)CCCC[*:2]`

Mapped structures in the initial material pool

`*[CH2:1][CH2:2][CH2:3][C:4](=[O:5])[CH2:6][CH2:7][CH2:8][CH2:9]*`

### Modelling assumptions

A UV component of sunlight electronically excites the backbone ketone; no oxygen or photosensitizer is required for this elementary Norrish type II step.

The ketone is an isolated defect in an otherwise ordinary linear polyethylene chain; the drawn window is representative, with continuations at both ends.

The methyl-ketone end is taken to be -CH2-C(=O)-CH3 and the vinyl end to be polymer-CH=CH2, corresponding to cleavage on one alpha-beta side and hydrogen transfer from a gamma CH2 group.

## Retained pathway

![Retained steps](path.svg)

Each row shows the participating species. The engine checked these edits against the material pool. It did not establish kinetics, chemical preference or agreement with the original question.

1. **Homolysis ↔ recombination** · C4–O5 2→1 · C4 unpaired e⁻ 0→1 · O5 unpaired e⁻ 0→1

2. **Radical 3-centre relay** · Form O5–H10 · O5 unpaired e⁻ 1→0 · C8 implicit H 2→1 · C8 unpaired e⁻ 0→1

3. **Radical 3-centre relay** · Break C6–C7 · C7–C8 1→2 · C6 unpaired e⁻ 0→1 · C8 unpaired e⁻ 1→0

4. **Radical 3-centre relay** · Break O5–H10 · Form C6–H10 · O5 unpaired e⁻ 0→1 · C6 unpaired e⁻ 1→0

5. **Homolysis ↔ recombination** · C4–O5 1→2 · C4 unpaired e⁻ 1→0 · O5 unpaired e⁻ 1→0

### Declared endpoint

- cleaved · `[CH2:1]([CX3:3](=[O:4]))[CH2:2]`
- chain · `[C&H3]-[C&X3](=[O&X1])-[C&H2]`
- chain · `[C&H2]=[C&H1]-[#6]`

## Computation

no new calculation

## First answer

The pathway is confirmed (`confirm_path` status confirmed, `endpoint_verified: true`, n = 6). Five accepted elementary steps, no expansions, no supplies, no withdrawals, no rejected checks; one photon recorded at absorption.

## What is in the pool at the end

| fragment | atoms | connectivity | role |
|---|---|---|---|
| mol\_7 | C1–C2–C3–C4(=O5)–C6, plus H10 on C6 | C1H2–C2H2–C3H2–C4(=O5)–C6H3 | methyl‑ketone chain end |
| mol\_5 | C7–C8–C9 | C7H2=C8H–C9H2–(chain) | vinyl chain end |

Element counts are conserved (C8H14O overall; C5H9O + C3H5). Both fragments retain a polymer continuation at their open site (s1 on C1, s1 on C9), so the chain is cut, not depolymerised.

## The five steps (atoms as numbered in the pool)

1. **Light absorption (1 photon recorded).** C4=O5 order 2→1; one unpaired electron on C4 and one on O5. This is the diradical bookkeeping form of the n→π* excited backbone ketone.
2. **Intramolecular γ‑H abstraction.** The O5 radical takes the γ‑hydrogen H@C8 (γ to C4: C4–C6(α)–C7(β)–C8(γ)): O5–H10 formed 0→1, C8–H broken 1→0; the radical moves to C8. This is the classical 1,4‑biradical (ketyl C4–OH plus alkyl C8•). Sampled geometry: O5···C8 minimum 3.46 Å, consistent with a six‑membered ring TS.
3. **β‑Scission — the actual chain break.** The C8 radical closes C7=C8 (order 1→2) while the C6–C7 σ bond breaks (1→0); the radical lands on C6. The molecule splits into two: the cleavage is **C6(α)–C7(β)**, one carbon removed from the carbonyl, not a bond of the ketone itself. `confirm_path` matches the required cleaved unit `[CH2:1]([CX3:3](=[O:4]))[CH2:2]` with broken bond **[6, 7] at step 3**.
4. **H‑atom transfer O→C.** H10 goes from O5 to the C6 radical: O5–H10 broken, C6–H10 formed; C6 becomes CH3 and the radical returns to O5. Sampled O5···C6 minimum 2.37 Å. This is the keto–enol‑type finishing shift, done as a radical relay, so no ionic relay donor was needed and no charge is ever produced.
5. **Geminate recombination.** C4 radical and O5 radical pair: C4–O5 1→2, restoring the closed‑shell C=O.

Verified endpoint matches: methyl ketone `[C&H3]-[C&X3](=[O&X1])-[C&H2]` on atoms 3,4,5,6; vinyl `[C&H2]=[C&H1]-[#6]` on atoms 7,8,9. Throughout: sum of formal charges 0, unpaired electrons 0→2→2→2→2→0.

## What is checked and what is not

- The engine checked bond orders, electron/atom/charge bookkeeping and the declared structural targets; it does not establish a barrier or prove feasibility.
- Photon count is recorded (1), but `absorption_verified` and `electronic_evolution_verified` are **false**; the spin coupling of the C4/O5 diradical (singlet vs triplet, possible ISC) is unassigned, and surface crossings are not treated.
- I ran **no local DFT**; the only geometry evidence is a force‑field conformer sampling of donor···acceptor distances, not transition states.
- I did not test a concerted enol→keto 1,3‑H shift or a water/proton‑relay tautomerisation alternative, so I cannot claim the engine excluded them; step 4 is a plausible stepwise H‑atom route only.
- Other photochemical fates (Norrish type I α‑cleavage; quenching of the triplet ketone by O2, which is not in the pool since the assumption was an oxygen‑free elementary step) are competing channels that this exploration did not examine.
