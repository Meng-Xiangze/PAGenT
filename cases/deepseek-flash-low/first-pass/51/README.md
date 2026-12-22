# 51 · Oxidation next to nitrogen in nylon 6

[All cases](../README.md)  ·  [Operation record](record.json)  ·  [← 50](../50/README.md)  ·  [52 →](../52/README.md)

**Answered** · declared target matched · 11 requests

## Original question

Polyamide 6 (PA6, nylon 6), repeating unit –(CH2)5–C(=O)–NH–, undergoes thermo-oxidative aging in air in the dark, with no irradiation. Propose a plausible elementary pathway that forms an N-vicinal backbone hydroperoxide, that is a –CH(OOH)–NH–C(=O)– group on the polyamide chain. The hydroperoxide must still be on the PA6 chain at the end.

## Retained pathway

![Retained events in sequence](path.svg)

Brackets with ‡ show proposed bond changes. Electronic labels describe the proposed states.

## First answer

A plausible dark thermo-oxidative route was verified through three accepted elementary steps.

### Mechanism
1. **Initiation by N-vicinal C–H abstraction.** Triplet O₂ abstracts a hydrogen from C2, the methylene carbon directly bonded to the amide N. This gives the chain-centred radical at C2 and an HO₂• radical. The O–O bond order is lowered in the engine’s radical bookkeeping.
2. **O₂ addition to the chain radical.** The C2 radical adds to a second O₂ molecule at O21, forming the C2–O21 bond and leaving the terminal O22 as a peroxyl radical: chain–CH(O–O•)–NH–.
3. **Hydroperoxide formation by H transfer.** The HO₂• radical transfers its O–H hydrogen to O22, forming O22–H and regenerating O₂. The resulting group is chain–CH(O–OH)–NH–. The carbon still has one hydrogen and remains bonded to N.

Expanding the chain once at the amide N port supplied the adjacent carbonyl carbon C13(=O12) of the preceding repeat. Thus the confirmed final motif is C2(H)(OOH)–N1(H)–C13(=O12), i.e. the requested –CH(OOH)–NH–C(=O)– unit, still covalently within the PA6 chain. The hydroperoxide is therefore not detached or converted to a free peroxide.

### Verification record
- Confirmed path: `14c9bbac9d16`
- Matched target atoms: 1, 2, 12, 13, 21, 22
- Operations: 3 accepted steps, 1 chain expansion, 1 supplementary O₂, 0 withdrawals, 0 rejected step checks
- No photons: the recorded maximum is 0, consistent with dark aging.

### Qualifications
The engine verifies connectivity and electron bookkeeping, not kinetics or activation barriers. Direct H abstraction from a polymer C–H bond by triplet O₂ is a high-barrier initiation step; this pathway shows a chemically consistent route, not proof that it is the dominant thermal channel. Radical-pair spin coupling was not enforced. The final O₂ molecule was left with an unknown electronic term; the attempted formal open-shell O₂ edit at the last commit was not applied by the engine, so I do not claim a verified singlet/triplet assignment for released O₂. Alternative propagation routes are not excluded.

<details>
<summary>Starting pool, declared endpoint and event ledger</summary>

### Starting pool

Submitted SMILES · `[*:1][NH]CCCCCC(=O)[*:2].O=O`

Mapped structures in the initial material pool

`*[N:1]([CH2:2][CH2:3][CH2:4][CH2:5][CH2:6][C:7](*)=[O:8])[H:11]`

`[O:9]=[O:10]` · X3Sigma_g-

### Modelling assumptions

Air is modeled as supplying triplet O2 (written as O=O); no water, ozone, peroxide initiator, or other oxidant is added.

The PA6 chain is represented as the regular linear repeat -NH-(CH2)5-C(=O)- with open continuation ports; chain-end chemistry is neglected.

Dark thermo-oxidative aging is treated as radical autoxidation without photochemical initiation or excited-state oxygen.

The N-vicinal backbone carbon is the methylene carbon directly attached to the amide NH; the requested hydroperoxide is the -O-O-H group on that carbon.

Only the final chain-bound hydroperoxide motif is mandatory; radical intermediates and other inferred products are not locked.

### Declared endpoint

- chain · `[C&H1](-O-[O&H1])-[N&H1]-[C&H0]=O`

### Event ledger

1. **Radical 3-centre relay** · O9–O10 2→1 · Form O9–H23 · C2 implicit H 2→1 · C2 unpaired e⁻ 0→1 · O10 unpaired e⁻ 0→1 · O9–O10 triplet→∅
2. **Homolysis ↔ recombination** · Form C2–O21 · O21–O22 2→1 · C2 unpaired e⁻ 1→0 · O22 unpaired e⁻ 0→1 · O21–O22 triplet→∅
3. **Radical 3-centre relay** · O9–O10 1→2 · Break O9–H23 · Form O22–H23 · O10 unpaired e⁻ 1→0 · O22 unpaired e⁻ 1→0 · O9–O10 ∅→unknown

</details>
