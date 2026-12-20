# Case 78

[All questions](../README.md) · [Operation record](record.json)

**reported** · declared target matched · 10 requests

## Original question

Poly(ethylene oxide) (PEO), repeating unit –CH2CH2–O–, is exposed to hydroxyl radicals (HO•) in air. The hydroxyl radicals are in unlimited supply. Propose a plausible elementary pathway, initiated by HO•, that forms a backbone α-ether hydroperoxide (–CH(OOH)–O–) on the PEO chain. The hydroperoxide must still be on the polymer at the end.

## Starting pool

Submitted SMILES · `[*:1]CCO[*:2].O=O.[OH]`

Mapped structures in the initial material pool

`*[CH2:1][CH2:2][O:3]*`

`[O:4]=[O:5]` · X3Sigma_g-

`[O:6][H:7]`

### Modelling assumptions

PEO is represented as a regular linear chain with one –CH2CH2–O– period and open continuations at both ends.

Air is modeled as a supply of triplet O2; no liquid water medium is assumed.

Hydroxyl radical is represented as neutral [OH] and is treated as an unlimited radical supply, so additional equivalents may be introduced if needed.

The backbone site of hydroperoxide formation is not fixed; one representative α-ether carbon is considered.

The hydrogen needed to convert the backbone peroxyl radical into the hydroperoxide is taken from another PEO backbone C–H position, intramolecularly or intermolecularly, with the resulting polymer carbon radical left to propagate or terminate.

## Retained pathway

![Retained steps](path.svg)

Each row shows the participating species. The engine checked these edits against the material pool. It did not establish kinetics, chemical preference or agreement with the original question.

1. **Radical 3-centre relay** · Form O6–H8 · C2 implicit H 2→1 · C2 unpaired e⁻ 0→1 · O6 unpaired e⁻ 1→0

2. **Homolysis ↔ recombination** · Form C2–O4 · O4–O5 2→1 · C2 unpaired e⁻ 1→0 · O5 unpaired e⁻ 0→1 · O4–O5 triplet→∅

3. **Radical 3-centre relay** · Form O5–H12 · O5 unpaired e⁻ 1→0 · C10 implicit H 2→1 · C10 unpaired e⁻ 0→1

### Declared endpoint

- chain · `[C&H1](-O)-O-[O&H1]`

## Computation

no new calculation

## First answer

## Proposed elementary pathway

The engine confirmed a three-step radical pathway on the PEO model, ending with a backbone α-ether hydroperoxide.

1. **Initiation by H-atom abstraction.**\
   A hydroxyl radical O6 abstracts an α-ether backbone hydrogen from C2 of the PEO segment. This breaks the C2–H bond and forms O6–H, giving water (O6–H7/H8) and a carbon-centred radical at C2.\
   - Verified: C2–H bond order \(1\to0\); O6–H formed; C2 gains the unpaired electron; O6 loses it.

2. **O₂ capture.**\
   The α-ether carbon radical C2 adds to triplet O₂ at O4, forming the backbone C2–O4 bond. The resulting chain-bound species is an alkylperoxyl radical with the unpaired electron on the terminal oxygen O5:\
   \[
   \ce{-C^{.}H-O- + O=O -> -CH(O-O^{.})-O-}
   \]
   - Verified: C2–O4 formed; C2–O4 radical pairing; unpaired electron transferred to O5. In the engine’s triplet representation the O–O bond order is lowered to a single bond, and the final peroxide linkage O4–O5 is single.

3. **Hydroperoxide formation by H-atom transfer.**\
   The chain-bound peroxyl radical O5 abstracts an α-ether hydrogen H12 from C10 of a second PEO chain. This breaks C10–H and forms O5–H12, producing the hydroperoxide on the original chain while leaving a carbon radical at C10 on the donor chain.\
   - Verified: C10–H broken; O5–H formed; radical relocated from O5 to C10.

## Final product

The original PEO chain remains intact and now contains C2 bearing one H, the ether oxygen O3, and the hydroperoxide group O4–O5–H12:

\[
\ce{-CH2-CH(OOH)-O-}
\]

The engine’s endpoint check matched atoms **[2, 3, 4, 5]** to the required motif `[C&H1](-O)-O-[O&H1]`; the hydroperoxide is therefore still attached to the polymer backbone, not on a detached fragment.

## Verification and qualifications

- `confirm_path` succeeded for path **3ea89318380b**.
- Operations: **3 elementary steps, 1 supply addition, 0 expansions, 0 withdrawals, 0 rejected step checks**.
- The supply addition was a second PEO chain to serve as the hydrogen donor; the resulting radical remains on that donor chain.
- The confirmed result checks connectivity, atom identities, formal bookkeeping and the declared structural endpoint. It does **not** establish kinetic accessibility, a barrier height, spin-crossing probability, cage escape, or whether an intramolecular H-transfer or a different donor would be faster. Those remain unverified.
- Air was treated as triplet O₂ in a gas-phase model, and no bulk water medium or surface reaction was included.
