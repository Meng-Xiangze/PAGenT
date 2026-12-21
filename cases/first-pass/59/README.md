# Case 59

[All questions](../README.md) · [Operation record](record.json)

**reported** · declared target matched · 15 requests

## Original question

A polyethylene chain containing one ketone group, –CH2–C(=O)–CH2–, in its backbone is left in sunlight. Propose a plausible elementary pathway by which the chain breaks at that ketone, giving a methyl-ketone chain end on one fragment and a vinyl chain end on the other.

## Starting pool

Submitted SMILES · `[*]CC(=O)CCC[*]`

Mapped structures in the initial material pool

`*[CH2:1][C:2](=[O:3])[CH2:4][CH2:5][CH2:6]*`

### Modelling assumptions

The exact polyethylene chain lengths are unspecified, so the visible window is the minimal local segment that contains the backbone ketone and enough neighboring CH2 groups for gamma-H abstraction on the right-hand side.

Both open sites marked by * are continuations of the same polyethylene backbone and are not capped; the pristine unreacted period is the usual C2H4 ethylene repeat.

No oxygen, water, solvent, or finite photon dose was explicitly supplied; only the stated sunlight illumination is recorded as a photochemical condition.

The right-hand side of the ketone is selected as the side bearing the abstractable gamma-hydrogen because an ordinary polyethylene continuation supplies such hydrogens.

## Retained pathway

![Retained steps](path.svg)

Each row shows the participating species. The engine checked these edits against the material pool. It did not establish kinetics, chemical preference or agreement with the original question.

1. **Homolysis ↔ recombination** · C2–O3 2→1 · C2 unpaired e⁻ 0→1 · O3 unpaired e⁻ 0→1

2. **Radical 3-centre relay** · Form O3–H7 · O3 unpaired e⁻ 1→0 · C6 implicit H 2→1 · C6 unpaired e⁻ 0→1

3. **Radical 3-centre relay** · C2–C4 1→2 · Break C4–C5 · C2 unpaired e⁻ 1→0 · C5 unpaired e⁻ 0→1

4. **Homolysis ↔ recombination** · C5–C6 1→2 · C5 unpaired e⁻ 1→0 · C6 unpaired e⁻ 1→0

5. **Closed-shell 3-centre relay** · C2–O3 1→2 · C2–C4 2→1 · Break O3–H7 · Form C4–H7

### Declared endpoint

- cleaved · `[C:10](=[O:11])(-[C&H2:1]-[C&H2:2])-[#6]`
- chain · `[C&H2]-C(-[C&H3])=O`
- chain · `[C&H2]=[C&H1]-[#6]`

## Computation

no new calculation

## First answer

A plausible route is **Norrish type II photolysis** of the backbone ketone, followed by keto–enol tautomerization.

Using the numbered local chain\
\[
\ce{\cdots-C1H2-C2(=O3)-C4H2-C5H2-C6H2-\cdots}
\]
the verified pathway is:

1. **Carbonyl excitation.** The ketone absorbs a near-UV photon from sunlight. Formally, this is represented by reducing the C2=O3 bond to C2–O3 with radical character on C2 and O3 (the \(n\pi^*\) excited carbonyl model). The engine recorded one photon; it did not verify absorptivity or excited-state evolution.
2. **Intramolecular γ-H abstraction.** O3 abstracts a γ-hydrogen from C6 (H7) through a six-membered-like cyclic geometry. This gives the 1,4-biradical containing a C2–OH ketyl-like radical center and a C6 radical:
   \[
   \ce{C2^{.}(OH)-C4H2-C5H2-C6H^{.}-}
   \]
3. **β-Scission / backbone cleavage.** The C4–C5 bond breaks while C2–C4 becomes a double bond in the enol fragment. Atomically: C2–C4 order \(1\to2\), C4–C5 \(1\to0\), and the radical moves from C2 to C5. This is the actual chain-breaking step.
4. **Vinyl-end formation.** The adjacent C5 and C6 radicals pair to form C5=C6. The right-hand fragment is therefore
   \[
   \ce{CH2=CH-\cdots}
   \]
   a vinyl chain end.
5. **Enol-to-ketone tautomerization.** On the left fragment, transfer of H7 from O3 to C4 is coupled with the π shift C2=C4 → C2–C4 and C2–O3 → C2=O3. This gives
   \[
   \ce{\cdots-CH2-C(=O)-CH3}
   \]
   a methyl-ketone chain end.

`confirm_path` succeeded for this path: it matched cleavage of C4–C5 and both requested chain-end motifs—`[C&H2]-C(-[C&H3])=O` and `[C&H2]=[C&H1]-[#6]`. The record shows 5 accepted steps, 1 chain expansion, 0 supplements, 0 withdrawals, and 0 rejected checks.

Limitations: the engine verified bond changes, electron bookkeeping, and the declared endpoints, but not barriers, kinetics, radical-pair spin, surface crossings, or accessibility of the excited state. The final tautomerization is written as a direct proton-relay/π-shift; in a real polymer, traces of water or acid/base may provide a lower-barrier relay, but no such species was supplied here. No alternative pathway was excluded.
