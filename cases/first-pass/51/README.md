# Case 51

[All questions](../README.md) · [Operation record](record.json)

**reported** · declared target matched · 12 requests

## Original question

Polyamide 6 (PA6, nylon 6), repeating unit –(CH2)5–C(=O)–NH–, undergoes thermo-oxidative aging in air in the dark, with no irradiation. Propose a plausible elementary pathway that forms an N-vicinal backbone hydroperoxide, that is a –CH(OOH)–NH–C(=O)– group on the polyamide chain. The hydroperoxide must still be on the PA6 chain at the end.

## Starting pool

Submitted SMILES · `[*:1]NC(=O)CCCCC[*:2].O=O`

Mapped structures in the initial material pool

`*[N:1]([C:2](=[O:3])[CH2:4][CH2:5][CH2:6][CH2:7][CH2:8]*)[H:11]`

`[O:9]=[O:10]` · X3Sigma_g-

### Modelling assumptions

The material is generic high-MW PA6; the two-port window [*:1]NC(=O)CCCCC[*:2] is one complete –NH–C(=O)–(CH2)5– period with its continuations left open.

Air is modelled as triplet O2 (O=O) plus inert N2; the request states no electronic term, so ordinary 3O2 is used.

Thermo-oxidative aging in the dark is treated as a radical autoxidation without photons; a trace radical source (pre-existing hydroperoxide/impurity decomposition at aging temperature) is assumed to generate the initiating radical, since no initiator is named.

The H-donor that converts the peroxy radical into the hydroperoxide is assumed to be another PA6 N-vicinal CH2 (intermolecular propagation); intramolecular H transfer from the same chain is an equally acceptable variant.

Aging temperature, oxygen pressure and any stabilisers are unspecified and are not assumed to change the elementary steps.

## Retained pathway

![Retained steps](path.svg)

Each row shows the participating species. The engine checked these edits against the material pool. It did not establish kinetics, chemical preference or agreement with the original question.

1. **Radical 3-centre relay** · O9–O10 2→1 · Form O9–H23 · O10 unpaired e⁻ 0→1 · C18 implicit H 2→1 · C18 unpaired e⁻ 0→1 · O9–O10 triplet→∅

2. **Homolysis ↔ recombination** · Form C18–O21 · O21–O22 2→1 · C18 unpaired e⁻ 1→0 · O22 unpaired e⁻ 0→1 · O21–O22 triplet→∅

3. **Radical 3-centre relay** · O9–O10 1→2 · Break O9–H23 · Form O22–H23 · O10 unpaired e⁻ 1→0 · O22 unpaired e⁻ 1→0 · O9–O10 ∅→unknown

### Declared endpoint

- chain · `[C&H1](-[N&H1]-[C&X3]=[O&X1])-[O&X2]-[O&X2&H1]`

## Computation

no new calculation

## First answer

The pathway was verified by the engine and the chain endpoint matched. It uses three accepted elementary steps, one chain expansion, one added O₂ supply, no withdrawals and no rejected step checks; no photon step was used under the recorded dark/gas conditions.

**Verified atom changes**

1. **Initiation by H-atom transfer to O₂.**\
   The N-vicinal backbone carbon C18 initially carries two hydrogens. One hydrogen, tracked as H23, is transferred to O9 of triplet O₂ (O9–O10). This gives a chain α-amino carbon radical at C18 and an HO₂ radical, O9–H23···O10•.

2. **O₂ capture by the chain radical.**\
   The C18 radical combines with one oxygen, O21, of a second O₂ molecule (O21–O22). This forms the chain-bound peroxy radical C18–O21–O22•. The C18–O21 bond is new; O22 retains the unpaired electron.

3. **Hydroperoxide formation and O₂ release.**\
   The chain peroxy radical O22• abstracts H23 from HO₂ (O9–H23). O22–H23 forms and O9–H23 breaks. The remaining O9/O10 oxygens become an O=O molecule in the engine’s product. Thus the same hydrogen initially abstracted from C18 ends up as the hydroperoxide hydrogen.

The final chain fragment is

–C18H(O21–O22–H23)–N1H–C2(=O3)–

so the required –CH(OOH)–NH–C(=O)– unit is present on the PA6 backbone. The matched endpoint atoms were N1, C2, O3, C18, O21 and O22, with the N–H, C18–H and O22–H counts satisfied. The polymer continuations remain open; no backbone bond was cleaved.

**Unresolved points and qualifications**

- Step 1 is the weak point: direct H abstraction from a backbone CH₂ by ground-state O₂ is expected to be slow. In real thermo-oxidative aging, a trace hydroperoxide or impurity radical would more commonly initiate. No such initiator was present in the numbered pool, so the traced path uses direct O₂ attack to realize initiation with actual atoms. If initiation is known experimentally to be hydroperoxide-derived, step 1 would be replaced by abstraction from a trace radical and the present initiation step would not be claimed.
- The hydrogen donor in step 3 is HO₂•, not a second PA6 N-vicinal CH₂. That is an atom-conserving radical-termination variant; the usual intermolecular backbone H-transfer route was not traced and is not excluded.
- The released O₂ is recorded with an **unknown electronic term**. The engine does not verify radical-pair spin coupling or whether the O₂ product is triplet or singlet. No photons were used, but chemical formation of singlet O₂ would be an energetic possibility requiring separate verification.
- No barrier was computed. The engine checked connectivity, bond orders, electron bookkeeping and the declared endpoint; it did not establish kinetics or exclude alternative mechanisms.
