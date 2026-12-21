# Case 54

[All questions](../README.md) · [Operation record](record.json)

**reported** · declared target matched · 15 requests

## Original question

Consider isotactic polypropylene heated in air, without irradiation. Propose a plausible reaction pathway in which the polymer backbone breaks and forms a ketone end group.

## Starting pool

Submitted SMILES · `[*:1]C[C@@H](C)[*:2].O=O`

Mapped structures in the initial material pool

`*[CH2:1][C@H:2](*)[CH3:3]`

`[O:4]=[O:5]` · X3Sigma_g-

### Modelling assumptions

Isotactic polypropylene is represented as a regular linear chain with one stereocenter per propylene repeat and the same configuration in each repeat.

Air is modeled by its reactive oxidant component as triplet dioxygen O=O, with the nitrogen buffer omitted.

Heating supplies thermal energy for radical autoxidation; no photoinitiation is included.

Trace hydroperoxides or thermal radical generation are assumed to initiate the radical chain because no separate initiator was specified.

The ketone end group is taken as a terminal methyl ketone, R-C(=O)-CH3, formed at the oxidized tertiary backbone carbon.

The carbon-centered radical produced on the other backbone fragment may continue to react; only the requested scission and ketone end group are locked here.

## Retained pathway

![Retained steps](path.svg)

Each row shows the participating species. The engine checked these edits against the material pool. It did not establish kinetics, chemical preference or agreement with the original question.

1. **Radical 3-centre relay** · O4–O5 2→1 · Form O4–H11 · C2 implicit H 1→0 · C2 unpaired e⁻ 0→1 · O5 unpaired e⁻ 0→1 · O4–O5 triplet→∅

2. **Homolysis ↔ recombination** · Form C2–O9 · O9–O10 2→1 · C2 unpaired e⁻ 1→0 · O10 unpaired e⁻ 0→1 · O9–O10 triplet→∅

3. **Radical 3-centre relay** · Form O10–H12 · C7 implicit H 1→0 · C7 unpaired e⁻ 0→1 · O10 unpaired e⁻ 1→0

4. **Homolysis ↔ recombination** · Break O9–O10 · O9 unpaired e⁻ 0→1 · O10 unpaired e⁻ 0→1

5. **Radical 3-centre relay** · Break C1–C2 · C2–O9 1→2 · C1 unpaired e⁻ 0→1 · O9 unpaired e⁻ 1→0

### Declared endpoint

- cleaved · `[CH2:1]-[CH:2](C)`
- chain · `[C&H3]-C(=O)-[C&H2]`

## Computation

no new calculation

## First answer

**Pathway confirmed** (path_id ff4348568f78; 5 steps, 1 chain expansion, 1 O₂ supply, 0 withdrawals, 0 rejected checks). Both locked endpoint checks passed:

- **cleaved**: "[CH₂]-[CH]\(C)" — bond **C1–C2** is gone (broken at step 5; bonds 1–2 non-bonded in the final pool)
- **chain**: "[C&H3]-C(=O)-[C&H2]" — matched on atoms **3–2(=O9)–8**, i.e. CH₃–C(=O)–CH₂– on the ketone fragment mol_11

## Mechanism (thermal autoxidation, dark; isotactic PP + triplet O₂)

1. **Initiation by H abstraction at the tertiary backbone C–H.** Triplet O₂ (O4–O5) removes the H on C2 (the backbone CH bearing CH₃). O4–O5 drops 2→1, O4–H forms, C2 becomes a radical, O5 keeps the unpaired electron → **HOO· + tertiary macroradical** at C2.
2. **O₂ capture.** A second O₂ (O9–O10) adds to the C2 radical: C2–O9 forms, O9–O10 2→1, spin lands on the terminal O10 → backbone **tertiary peroxyl radical –C(CH₃)(OO·)–**. (Entrance-barrier-free, A4.)
3. **Propagation (H transfer).** O10 abstracts the tertiary H on the next repeat unit's CH (atom 7, A2: tertiary C–H weakest), giving the **chain hydroperoxide –C(CH₃)(OOH)–** at C2 (O9–O10–H12) and relocating the radical to C7.
4. **O–O homolysis.** Under heating the weak peroxide bond O9–O10 breaks (R1 precedent, here tertiary) → **tertiary alkoxyl radical C2–O9·** + HO· (O10–H12).
5. **β-Scission (backbone break).** O9 radical pairs with the C2–O9 bond to make **C2=O9 (1→2)**, and the adjacent **C1–C2 σ bond breaks**, expelling the radical onto C1. Result: mol_11 = **CH₃–C(=O)–CH₂–** (terminal methyl ketone end group; atoms 3–2(=O9)–8, continuing through C7), and mol_10 = **·CH₂–** chain fragment (C1, radical, H₂).

Net: a tertiary C–H plus O₂ becomes a backbone scission with a terminal methyl ketone and a primary carbon radical on the severed chain — the classic hydroperoxide → alkoxyl → β-scission sequence of PP autoxidation. Dark conditions are respected (no photon steps used; photolysis is not needed once the alkoxyl radical is present).

## Qualifications (engine-verified bookkeeping, not kinetics)

- The engine checked bonds, unpaired-electron and elemental balance, and the declared targets only. It does not supply barriers, so nothing here ranks this route against alternatives.
- Step 1 is the weak point physically: direct O₂ attack on an alkane C–H has a high barrier; real PP initiation is usually trace-hydroperoxide homolysis (the stated assumption). Both radicals from step 1 (HOO·, atom 5–4–11 in mol_5) and HO· (mol_9) remain in the pool and could re-abstract H.
- Spin coupling on the two surviving radicals (C1 and C7) is unassigned by the engine; whether they terminate, disproportionate or propagate further is untested. In particular, the C7 radical on the ketone fragment and ·CH₂–C1 could couple or abstract H into an aldehyde/other products.
- Chain-end choice: the scission was taken at the C2–C1 side so that C2 stays bonded to the next unit's CH₂ (atom 8); cleaving the other β-bond (C2–C8) would give the same methyl ketone with the radical on the other side. Both are equivalent chemically; the chosen one is the verified match.
- No DFT was run; timing/competition versus alternative decay channels remains open.
