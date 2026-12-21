# Case 51

[All questions](../README.md) · [Operation record](record.json)

**reported** · declared target matched · 13 requests

## Original question

Polyamide 6 (PA6, nylon 6), repeating unit –(CH2)5–C(=O)–NH–, undergoes thermo-oxidative aging in air in the dark, with no irradiation. Propose a plausible elementary pathway that forms an N-vicinal backbone hydroperoxide, that is a –CH(OOH)–NH–C(=O)– group on the polyamide chain. The hydroperoxide must still be on the PA6 chain at the end.

## Starting pool

Submitted SMILES · `[*]NCCCCCC(=O)[*].O=O`

Mapped structures in the initial material pool

`*[N:1]([CH2:2][CH2:3][CH2:4][CH2:5][CH2:6][C:7](*)=[O:8])[H:11]`

`[O:9]=[O:10]` · X3Sigma_g-

### Modelling assumptions

The PA6 material is represented by one regular linear repeat unit, -NH-(CH2)5-C(=O)-, with open continuation sites; the full chain is otherwise unspecified.

Air is modeled by triplet molecular oxygen O=O; nitrogen and other air components are not chemically incorporated.

Thermo-oxidative aging in the dark means thermal radical autoxidation without photon excitation.

Only the requested N-vicinal backbone hydroperoxide is a mandatory product; intermediate radicals and inferred byproducts are proposed, not locked.

## Retained pathway

![Retained steps](path.svg)

Each row shows the participating species. The engine checked these edits against the material pool. It did not establish kinetics, chemical preference or agreement with the original question.

1. **Radical 3-centre relay** · O9–O10 2→1 · Form O9–H23 · C2 implicit H 2→1 · C2 unpaired e⁻ 0→1 · O10 unpaired e⁻ 0→1 · O9–O10 triplet→∅

2. **Homolysis ↔ recombination** · Form C2–O21 · O21–O22 2→1 · C2 unpaired e⁻ 1→0 · O22 unpaired e⁻ 0→1 · O21–O22 triplet→∅

3. **Radical 3-centre relay** · O9–O10 1→2 · Break O9–H23 · Form O22–H23 · O10 unpaired e⁻ 1→0 · O22 unpaired e⁻ 1→0 · O9–O10 ∅→unknown

### Declared endpoint

- chain · `[C&H1](-[N&H1]-C=O)-O-[O&H1]`

## Computation

no new calculation

## First answer

A chain-retained N-vicinal hydroperoxide pathway was verified and confirmed (`path_id` 9f00e6a63246; endpoint matched atoms N1–C2–C13(=O12) with C2–O21–O22–H23).

### Elementary pathway

1. **N-vicinal H abstraction by O₂**\
   One oxygen of triplet O₂ (O9–O10) abstracts H23 from the backbone carbon C2 adjacent to amide N1.\
   - Broken: C2–H23\
   - Formed: O9–H23\
   - Radicals left on C2 and O10; the other oxygen is now the hydroperoxyl radical HO₂•.

2. **Peroxyl-radical formation**\
   The C2 radical captures a second O₂ molecule at O21.\
   - Formed: C2–O21\
   - Radical moves to terminal O22, giving the chain-bound peroxyl radical –C2(O21–O22•)–.

3. **Hydroperoxide capping and O₂ regeneration**\
   H23 is transferred from O9 of HO₂• to O22.\
   - Broken: O9–H23\
   - Formed: O22–H23\
   - O9–O10 closes back to O₂.\
   The chain now contains –CH(O21–O22–H23)–NH–C(=O)–, i.e. the requested –CH(OOH)–NH–C(=O)– motif.

Net chemistry: `PA6–CH2–NH–CO– + O2 → PA6–CH(OOH)–NH–CO–`. One supplied O₂ is incorporated into the hydroperoxide; the first O₂ acts as the H-transfer shuttle and is regenerated.

### Verification record

- Three accepted elementary steps; no withdrawals and no rejected step checks.
- One chain expansion exposed the preceding carbonyl across the N–C repeat junction, allowing the required –NH–C(=O)– context to be checked.
- One additional O₂ was supplied.
- Final hydroperoxide remains bonded to the PA6 backbone at C2; neither chain continuation was cleaved.
- Endpoint check matched the six-atom motif C2–N1–C13(=O12) and C2–O21–O22–H23.

### Unresolved points

The engine verifies connectivity, electron bookkeeping and the endpoint, not kinetics. The direct H abstraction by ground-state O₂ in step 1 may have a substantial barrier in real PA6; initiating radicals or pre-existing hydroperoxides could provide a lower-barrier entry. No barrier calculation or local DFT was performed. Step 3 assumes singlet coupling of the two radical centres; the electronic term of the regenerated O₂ remains unknown. The pool conditions were dark (`0` photons) and gas-phase; explicit polymer-matrix stabilization, oxygen diffusion and solid-state cage effects were not modeled. Other initiation routes are not excluded.
