# Case 54

[All questions](../README.md) · [Operation record](record.json)

**reported** · declared target matched · 15 requests

## Original question

Consider isotactic polypropylene heated in air, without irradiation. Propose a plausible reaction pathway in which the polymer backbone breaks and forms a ketone end group.

## Starting pool

Submitted SMILES · `[*:1]C[C@H](C)[*:2].O=O`

Mapped structures in the initial material pool

`*[CH2:1][C@@H:2](*)[CH3:3]`

`[O:4]=[O:5]` · X3Sigma_g-

### Modelling assumptions

The isotactic polymer is represented by one all-same-configuration propylene repeat, -CH2-CH(CH3)-, with open continuation sites.

Air is represented by triplet molecular oxygen; no water, peroxide initiator, or catalyst is added as a starting material.

Heating supplies thermal activation but no stated temperature, pressure, or finite light dose.

## Retained pathway

![Retained steps](path.svg)

Each row shows the participating species. The engine checked these edits against the material pool. It did not establish kinetics, chemical preference or agreement with the original question.

1. **Radical 3-centre relay** · O4–O5 2→1 · Form O4–H11 · C2 implicit H 1→0 · C2 unpaired e⁻ 0→1 · O5 unpaired e⁻ 0→1 · O4–O5 triplet→∅

2. **Homolysis ↔ recombination** · Form C2–O9 · O9–O10 2→1 · C2 unpaired e⁻ 1→0 · O10 unpaired e⁻ 0→1 · O9–O10 triplet→∅

3. **Radical 3-centre relay** · Form O10–H12 · C7 implicit H 1→0 · C7 unpaired e⁻ 0→1 · O10 unpaired e⁻ 1→0

4. **Homolysis ↔ recombination** · Break O9–O10 · O9 unpaired e⁻ 0→1 · O10 unpaired e⁻ 0→1

5. **Radical 3-centre relay** · Break C1–C2 · C2–O9 1→2 · C1 unpaired e⁻ 0→1 · O9 unpaired e⁻ 1→0

### Declared endpoint

- cleaved · `[CH2:1][CH:2](C)`
- chain · `[C&H3]-C(=O)-C`

## Computation

no new calculation

## First answer

A plausible dark, thermal route is a polypropylene autoxidation followed by hydroperoxide decomposition and β-scission. The engine confirmed this five-step structural path from the numbered pool.

| Step | Actual atom changes | Intermediate/result |
|---|---|---|
| 1. Initiation | Triplet O2 O4–O5 abstracts H11 from tertiary backbone C2; O4–H11 forms, C2–H11 breaks, and C2 becomes a radical | Tertiary macroradical at C2 plus HO2• |
| 2. O2 capture | C2 radical adds to a second O2 at O9; C2–O9 forms and O9–O10 becomes single | Tertiary peroxyl radical C2–O9–O10• |
| 3. Intramolecular H transfer | O10• abstracts H12 from neighboring tertiary C7 through the six-membered arrangement O10–O9–C2–C8–C7–H; O10–H12 forms and C7–H12 breaks | Hydroperoxide C2–O9–O10–H plus C7 radical |
| 4. Hydroperoxide homolysis | O9–O10 breaks | Alkoxy radical C2–O9• plus HO• |
| 5. β-Scission | C2–O9 becomes a C=O double bond, C1–C2 backbone bond breaks, and the unpaired electron moves to C1 | Ketone fragment containing CH3–C(=O)–CH2– and a separate C1 radical fragment |

The key backbone cleavage is therefore bond **[1,2]**, between the original CH2 carbon C1 and the substituted backbone carbon C2. The ketone motif is formed at C2: C2 remains bonded to methyl C3 and to retained-chain C8 while C2=O9 forms. Thus a methyl-ketone end group, CH3–C(=O)–CH2–, is produced at the broken end, while C1 becomes a radical chain end.

The path was confirmed structurally:

- Cleavage target `[CH2:1][CH:2](C)` matched the broken C1–C2 bond in step 5.
- Ketone target `[C&H3]-C(=O)-C` matched atoms including C3–C2(=O9)–C8.
- Operations: **5 accepted steps, 1 chain expansion, 1 supplemental O2 molecule, 0 withdrawals, 0 rejected step checks**.
- No photon steps were used; the recorded conditions are dark/gas.

Chemically, this is consistent with radical O2 capture and thermal ROOH O–O homolysis followed by alkoxy β-scission, but the engine checked structural and electron bookkeeping, not rates. The initiation by triplet O2 is a slow thermal hypothesis; the radical-pair spin coupling is unassigned, and no barrier was computed for this tertiary polypropylene system. The intramolecular H-transfer geometry is also only a plausibility argument—analogous secondary-alkylperoxyl or isolated-hydroperoxide data differ from a gas-phase tertiary polymer segment. Other initiation or H-transfer routes are not excluded.
