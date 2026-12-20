# Case 32

[All questions](../README.md) · [Operation record](record.json)

**reported** · declared target matched · 10 requests

## Original question

Nylon 6,6 is immersed in aqueous sodium hydroxide. Propose a plausible elementary pathway by which hydroxide cleaves a backbone amide bond and forms a carboxylate chain end and an amine chain end. Both chain ends must be present at the end.

## Starting pool

Submitted SMILES · `*NCCCCCCNC(=O)CCCCC(=O)*.[OH-].[Na+]`

Mapped structures in the initial material pool

`*[N:1]([CH2:2][CH2:3][CH2:4][CH2:5][CH2:6][CH2:7][N:8]([C:9](=[O:10])[CH2:11][CH2:12][CH2:13][CH2:14][C:15](*)=[O:16])[H:20])[H:19]`

`[O-:17][H:21]`

`[Na+:18]`

### Modelling assumptions

Nylon 6,6 is represented by its regular alternating hexamethylenediamine/adipoyl repeat.

Aqueous sodium hydroxide is represented as dissociated hydroxide and sodium spectator ions in water.

The polymer is treated as an open linear chain with unspecified continuations at the two repeat ports.

## Retained pathway

![Retained steps](path.svg)

Each row shows the participating species. The engine checked these edits against the material pool. It did not establish kinetics, chemical preference or agreement with the original question.

1. **Closed-shell 3-centre relay** · C9–O10 2→1 · Form C9–O17 · O10 charge 0→-1 · O17 charge -1→0

2. **6-centre cyclic concerted** · Break N8–C9 · Form N8–H23 · C9–O17 1→2 · Break O17–H21 · Form H21–O22 · Break O22–H23

### Declared endpoint

- cleaved · `[C:1](=[O])-[N:2]`
- chain · `[C&H2]-C(=O)-[O&-]`
- chain · `[C&H2]-[N&H2]`

## Computation

no new calculation

## First answer

**Confirmed pathway: base-catalysed amide cleavage of a Nylon 6,6 backbone linkage (2 accepted steps, path `f1907866471c`, endpoint verified).**

Pool: one repeat window of the copolymer (mol_1, `*NCCCCCCNC(=O)CCCCC(=O)*`), hydroxide O17 (with H21), Na⁺ (mol_3) as spectator in water; I added one explicit solvent water (mol_4 → O22, H23, H24) because the medium is water and a proton acceptor/donor is needed for the collapse. Operations recorded: **2 steps, 1 supply, 0 expansions, 0 withdrawals, 0 rejected checks.**

**Step 1 — nucleophilic addition to the amide carbonyl (closed-shell 3-centre relay)**
Hydroxide oxygen **O17** attacks **C9**, the amide carbonyl carbon of the adipoyl unit. The C9=O10 π pair goes to the carbonyl oxygen:
- O17–C9 formed (order 0 → 1); C9–O10 lowered 2 → 1;
- charge O17 −1 → 0, O10 0 → −1.
Result: the tetrahedral intermediate C9(OH)(O⁻)(NH)(CH₂) with the attacking hydroxy still protonated and the alkoxide on the *original* carbonyl oxygen. Addition was deliberately kept separate from C–N cleavage (A3/H1-type precedent says combining addition with acyl cleavage raises the barrier).

**Step 2 — C–N collapse coupled to a six-membered proton relay through water**
Concerted cyclic six-centre TS [O17–H21–O22–H23–N8–C9]:
- C9–O17 raised 1 → 2 (new C=O), C9–N8 (the backbone amide bond) broken → the chain is severed;
- O17–H21 broken, O22–H21 formed (the acid proton leaves to solvent);
- O22–H23 broken, N8–H23 formed (the nitrogen is protonated by the water).
Amide bond 8–9 is the cleavage the endpoint check located (step 2); the water is handed back a different hydrogen, i.e. it is regenerated, not consumed.

**Final state (all atoms traced):**
- **Carboxylate chain end** mol_7: C9(=O17)–O10⁻ with O10 carrying the −1 charge (matched at atoms 9, 10, 11, 17 as `[C&H2]-C(=O)-[O&-]`), Na⁺ as counter-ion.
- **Amine chain end** mol_6: N8 now bears H20 and H23, bonded only to C7 (matched at 7, 8 as `[C&H2]-[N&H2]`).
- mol_8 is regenerated H₂O, mol_3 is unchanged Na⁺.

Net: amide + OH⁻ → –COO⁻ + –NH₂, with a solvent water shuttling the proton; chain retention and the two open ports (s1 at N1, s1 at C15) are preserved.

**Why this order.** Going straight from hydroxide plus amide to carboxylate plus amide anion, or transferring the O–H proton directly to N8 over a tight four-centre ring, would leave a poorly stabilised amide anion (or force a strained 4-centre transfer). The six-membered relay hands the proton to nitrogen in the same event that forms the C=O and breaks C–N, and dumps the acid proton into bulk water — consistent with the aqueous-relay precedents H1/H2/H3. This is a choice among alternatives, not an engine exclusion: the engine verified bonds, electron bookkeeping, charges and the declared targets only.

**Unresolved / not tested:** no barrier was computed for either step, so I make no claim that this is the lowest-barrier route; the synchronicity of collapse and proton transfer is a topology-level proposal (the engine cannot assess TS geometry or whether step 2 is truly concerted rather than stepwise); the amide N–H deprotonation route and any direct 4-centre pathway remain untested; Na⁺ is treated purely as a spectator with no explicit coordination.
