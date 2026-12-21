# Case 78

[All questions](../README.md) · [Operation record](record.json)

**reported** · declared target matched · 11 requests

## Original question

Poly(ethylene oxide) (PEO), repeating unit –CH2CH2–O–, is exposed to hydroxyl radicals (HO•) in air. The hydroxyl radicals are in unlimited supply. Propose a plausible elementary pathway, initiated by HO•, that forms a backbone α-ether hydroperoxide (–CH(OOH)–O–) on the PEO chain. The hydroperoxide must still be on the polymer at the end.

## Starting pool

Submitted SMILES · `[*:1]CCO[*:2].O=O`

Mapped structures in the initial material pool

`*[CH2:1][CH2:2][O:3]*`

`[O:4]=[O:5]` · X3Sigma_g-

### Modelling assumptions

PEO is a regular linear chain of –CH2CH2O– units with unknown end groups and continuation; one repeat period is drawn.

Air supplies molecular oxygen, written as O=O in its default triplet ground state, in excess over the polymer.

Hydroxyl radicals are supplied indefinitely by the stated unlimited supply; no counterion or pH is specified.

No light condition was stated; radical steps are treated as thermally accessible.

The hydrogen atom needed to convert a polymer peroxyl radical into a hydroperoxide is assumed to be transferred from another polymer C–H bond, regenerating a carbon radical; no external H-donor was specified.

Any reactions occur on the polymer backbone at α-ether carbons; chain end groups are not considered.

## Retained pathway

![Retained steps](path.svg)

Each row shows the participating species. The engine checked these edits against the material pool. It did not establish kinetics, chemical preference or agreement with the original question.

1. **Radical 3-centre relay** · Form O6–H11 · C2 implicit H 2→1 · C2 unpaired e⁻ 0→1 · O6 unpaired e⁻ 1→0

2. **Homolysis ↔ recombination** · Form C2–O4 · O4–O5 2→1 · C2 unpaired e⁻ 1→0 · O5 unpaired e⁻ 0→1 · O4–O5 triplet→∅

3. **Radical 3-centre relay** · Form O5–H12 · O5 unpaired e⁻ 1→0 · C9 implicit H 2→1 · C9 unpaired e⁻ 0→1

### Declared endpoint

- chain · `[C&H1](-[O&H0])-[O&H0]-[O&H1]`

## Computation

no new calculation

## First answer

**Pathway confirmed by the engine** (path `320b079b35f4`, 3 committed elementary steps, endpoint verified: the hydroperoxide motif is on the polymer chain, atoms 2–3–4–5 of `mol_8`).

**Proposed elementary pathway**

1. **Initiation – H abstraction by HO•.** A hydroxyl radical (O6, radical) abstracts one α-ether hydrogen from C2 of the PEO repeat (C2–H11 breaks; O6–H11 forms). Product: water (O6, H7, H11) plus the polymer α-ether carbon radical on C2. This is a 3-centre open-chain radical relay with balanced electron bookkeeping.
2. **O₂ capture.** The carbon radical C2 combines with triplet O₂ (O4=O5). C2–O4 forms and O4–O5 drops from double to single, leaving one unpaired electron on terminal O5: the polymer α-ether peroxyl radical –CH(OO•)–O–. This is the reverse of O–O homolysis, i.e. radical recombination, and the engine preserved the triplet input state.
3. **Hydroperoxide formation – H transfer.** The peroxyl radical O5 abstracts an α-ether C–H (C9–H12) from a second PEO chain. O5–H12 forms and C9–H12 breaks, giving –CH(OOH)–O– on the first polymer (C2–O4–O5–H12; C2 now bears one H and two oxygens: ether O3 and peroxide O4) and a carbon radical on the donor chain (C9).

**Verified endpoint match:** the chain pattern `[C&H1](-[O&H0])-[O&H0]-[O&H1]` matched atoms 2, 3, 4, 5 — C2(H)–O3(ether)–O4–O5(H), so the hydroperoxide remains attached to the polymer backbone. Net result of the three steps: polymer–CH(OOH)–O– + H₂O + a polymer carbon radical (from the H-donor chain); stoichiometry is conserved in every step according to the receipts.

**Caveats and unchecked requirements**
- The engine verifies connectivity, bond and electron bookkeeping, declared targets and triplet handling; it does **not** establish barriers or kinetics. No DFT was run here. The steps follow precedent: barrierless R• + O₂ (A4), activated C–H abstraction trends (A2), though those gas-phase trends are analogies, not computed values for PEO.
- No medium (gas/aqueous) or light condition was specified; steps were treated as thermally accessible radical chemistry. Radical-pair spin dynamics/cage effects and competitive side reactions (e.g., β-scission of the α-ether radical, further peroxyl chemistry) were not evaluated.
- The H donor is assumed to be another PEO chain (as recorded in the setup assumptions); no external donor was specified. Whether the resulting donor-chain radical propagates further is outside the requested endpoint.
- No alternative route (e.g., direct HO• addition or intrachain H transfer) was excluded by the engine; it only verifies the chosen path.
