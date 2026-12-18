# Case 21

[All questions](../README.md) · [Operation record](record.json)

**reported** · declared target matched · 13 requests

## Original question

Consider nylon 6 (PA6) undergoing hydrolysis in acidic aqueous solution. Propose a plausible sequence of elementary reactions that cleaves a backbone amide bond.

## Starting pool

Submitted SMILES · `[*:1]N([H])CCCCC(=O)[*:2].O.[OH3+]`

Mapped structures in the initial material pool

`*[N:1]([H:2])[CH2:3][CH2:4][CH2:5][CH2:6][C:7](*)=[O:8]`

`[O:9]([H:11])[H:12]`

`[O+:10]([H:13])([H:14])[H:15]`

### Modelling assumptions

The nylon 6 chain is represented by its regular two-port repeat ...NH-(CH2)5-C(=O)... with an amide junction between repeats.

The unspecified acid is represented by hydronium in bulk water; the medium is aqueous.

Only backbone amide cleavage is locked as the required endpoint; proton-transfer details and exact protonation states of the ends are left to the elementary sequence.

## Retained pathway

![Retained steps](path.svg)

Each row shows the participating species. The engine checked these edits against the material pool. It did not establish kinetics, chemical preference or agreement with the original question.

1. **Closed-shell 3-centre relay** · Form O8–H15 · Break O10–H15 · O8 charge 0→1 · O10 charge 1→0

2. **Closed-shell 3-centre relay** · C7–O8 2→1 · Form C7–O9 · O8 charge 1→0 · O9 charge 0→1

3. **Closed-shell 3-centre relay** · Break O9–H11 · Form H11–O24 · O9 charge 1→0 · O24 charge 0→1

4. **6-centre cyclic concerted** · C7–O8 1→2 · Break C7–N22 · Break O8–H15 · Form H15–O27 · Form N22–H28 · Break O27–H28

### Declared endpoint

- cleaved · `[CX3:1](=[OX1])[NX3H1:2]`

## Computation

no new calculation

## First answer

**Confirmed path** (path_id `498a476a184c`, 4 elementary steps, 1 chain expansion, 2 added solvent waters, 0 withdrawals, 0 rejected checks; endpoint check: the amide bond C7–N22 is gone).

**Starting pool.** The repeat `O=C(CCCCN[*:1])[*:2]` with the N–C junction, expanded at the carbonyl port s2 to give the inter-unit amide –C6–C7(=O8)–N22(H23)–C21– (expansion exposed atoms 16–23; the neighbour's own carbonyl C17=O16 is the next amide, left untouched). Bulk water molecules (O9, O24, O27) and one hydronium (O10, +1) represent the acidic aqueous medium.

**Sequence actually verified by the engine**

1. **Carbonyl activation — proton transfer hydronium → amide O.** O8 lone pair takes H15 from O10: O10–H15 1→0, O8–H15 0→1; O10⁺→O10 (neutral water), O8→+1 (C7=O8⁺H). (3-centre closed-shell relay.)
2. **Water addition to the activated carbonyl.** O9 of a water molecule attacks C7: C7–O9 0→1, C7–O8 2→1; O9→+1 oxonium, O8 becomes neutral –O–H. Tetrahedral intermediate –C7(O8H)(O9H₂⁺)(N22)– formed.
3. **Deprotonation of the oxonium by solvent water.** O24 takes H11 from O9: O9–H11 1→0, O24–H11 0→1; O9 +1→0, O24 0→+1. Neutral tetrahedral intermediate –C7(OH)(OH)(N22)– plus a regenerated hydronium.
4. **Collapse coupled to N-protonation through a water relay (6-centre).** Ring H15–O27–H28–N22–C7–O8: C7–O8 1→2, C7–N22 1→0 (cleaved), O8–H15 1→0, H15–O27 0→1, O27–H28 1→0, N22–H28 0→1. The relayed proton ends on nitrogen while the carbonyl reforms, so the leaving amine is never a bare anion, and the relay water O27 is returned unchanged.

**Product state in the pool.** Two fragments of the one chain: mol_11 = –N1(H2)–(CH₂)₅–C7(=O8)–O9–H12 (carboxylic acid end, C7–O8 double restored) and mol_13 = O16=C17–(CH₂)₅–N22(H23)(H28) (free amino end, now NH₂). Net stoichiometry: one backbone amide + one water → –COOH + –NH₂, with hydronium regenerated catalytically (water O9 consumed, charge balance maintained: |charge| sums stay conserved at every step, unpaired electrons 0 throughout).

**How this relates to precedent cards (analogies, not numbers for PA6).** H2 (aqueous acid hydrolysis of N‑methylacetamide: water attacks, proton goes to solvent, N‑protonation precedes C–N cleavage) matches the ordering here. H1 (water-relay breakdown of a tetrahedral intermediate lower than direct proton transfer) supports choosing the six-centre water relay in step 4 instead of a tight four-centre O–H···N transfer; those are calculations on small models in water, differing from a PA6 chain in a bulk phase. The amidic nitrogen is a poor leaving group, which is why steps 1–4 protonate the carbonyl first and deliver the proton to N only at the cleavage step. A distinct, untested alternative order (N-protonation by hydronium before water attack, then separate C–N heterolysis) was not explored and the engine has not excluded it; no barrier was computed for any step here, so nothing is claimed about which step is rate-limiting.

**Not verified.** Bond/electron bookkeeping, charge, connectivity and the declared endpoint are engine-checked; transition-state energies, acid speciation of the final COOH/NH₂ ends (further fast proton transfers to give –COO⁻/–NH₃⁺ in strong acid), solvation, chain-crystal environment, and any competing aminolysis/transamidation are outside what was tested.
