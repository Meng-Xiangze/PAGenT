# Case 67

[All questions](../README.md) · [Operation record](record.json)

**reported** · declared target matched · 16 requests

## Original question

Poly(ethylene oxide) (PEO, repeating unit *CCO*) undergoes photo-oxidation under UV light in air. Assume a discrete trace of tert-butyl hydroperoxide (t-BuOOH, CC(C)(C)OO) is already present as a peroxide photoinitiator. Propose a plausible elementary pathway that forms a backbone α-ether hydroperoxide group (–CH(OOH)–O–) on the PEO chain. The hydroperoxide must still be on the polymer at the end.

## Starting pool

Submitted SMILES · `[*:1]CC[O:2][*:2].CC(C)(C)OO.O=O`

Mapped structures in the initial material pool

`*[CH2:1][CH2:2][O:3]*`

`[CH3:4][C:5]([CH3:6])([CH3:7])[O:8][O:9][H:12]`

`[O:10]=[O:11]` · X3Sigma_g-

### Modelling assumptions

PEO is represented as its regular linear repeat *CCO* with unspecified continuations and no modeled chain ends.

A trace of tert-butyl hydroperoxide is present as stated, and air is represented by O2; N2 and other inert air components are omitted.

Hydroperoxide introduction is not restricted to a particular backbone position beyond being on the PEO chain.

The transformation is interpreted as a radical photo-oxidation; unspecified radical byproducts and tert-butanol-derived species are permitted.

## Retained pathway

![Retained steps](path.svg)

Each row shows the participating species. The engine checked these edits against the material pool. It did not establish kinetics, chemical preference or agreement with the original question.

1. **Homolysis ↔ recombination** · Break O8–O9 · O8 unpaired e⁻ 0→1 · O9 unpaired e⁻ 0→1

2. **Radical 3-centre relay** · Form O9–H16 · C2 implicit H 2→1 · C2 unpaired e⁻ 0→1 · O9 unpaired e⁻ 1→0

3. **Homolysis ↔ recombination** · Form C2–O10 · O10–O11 2→1 · C2 unpaired e⁻ 1→0 · O11 unpaired e⁻ 0→1 · O10–O11 triplet→∅

4. **Radical 3-centre relay** · Form O11–H17 · O11 unpaired e⁻ 1→0 · C13 implicit H 2→1 · C13 unpaired e⁻ 0→1

### Declared endpoint

- chain · `[C&H1](-[O&X2]-[O&H1])(-[O&X2]-[C&H2])-[C&H2]`

## Computation

no new calculation

## First answer

A verified four-step radical photo-oxidation pathway forms a polymer-bound backbone α-ether hydroperoxide on PEO. The endpoint was confirmed for the local motif\
\[
\mathrm{-CH(OOH)-O-CH_2-}
\]
with the hydroperoxide still covalently attached to the PEO chain.

### Elementary pathway

1. **Photoinitiation — t-BuOOH O–O homolysis**\
   Under UV light, the O8–O9 bond of tert-butyl hydroperoxide is cleaved, giving tert-butoxy radical O8• and hydroxyl radical O9–H•. One photon is recorded as an absorbed-photon hypothesis; the engine does not verify the excited-state route.

2. **Hydrogen abstraction from an α-ether carbon of PEO**\
   The hydroxyl radical O9• abstracts H16 from C2 of PEO. This forms water O9H12H16 and leaves a carbon radical at C2. C2 is the α-ether backbone carbon bonded to ether oxygen O3.

3. **O₂ addition to the polymer radical**\
   Triplet O2 adds to C2•, forming the C2–O10 bond and leaving a polymer-bound peroxyl radical at terminal O11:\
   \[
   \mathrm{PEO{-}C(O3)(H){-}O10{-}O11^\bullet}
   \]
   The O10–O11 bond becomes single in the pool.

4. **Hydrogen transfer to the polymer peroxyl radical**\
   O11• abstracts H17 from C13, an α-ether carbon on the next PEO repeat. This forms O11–H17, converting the peroxyl group at C2 into –OOH, and relays the radical to C13. The donor C14 remains CH₂, so the adjacent backbone fragment remains \(\mathrm{O3-CH_2-}\).

### Final polymer structure and bookkeeping

The hydroperoxide-bearing carbon C2 is bonded to C1(H₂), ether O3, O10–O11–H17, and one H. Thus the verified subunit is:

\[
\mathrm{-C1H_2-C2H(O10-O11H)-O3-C14H_2-}
\]

which matches the required –CH(OOH)–O– motif. The hydroperoxide is not released: O10 and O11 remain attached through C2–O10. The final pool also contains a radical at C13, tert-butoxy radical O8•, and water; these are consistent with an ongoing radical-chain photo-oxidation rather than a terminated system.

### Verification record

- Accepted elementary steps: 4
- Chain expansion: 1
- Supplements: 0
- Withdrawals: 1
- Rejected step checks: 0
- Photon count recorded: 1, with no finite cap; absorption and electronic evolution were not verified
- Confirmed endpoint: yes, through atoms 1, 2, 3, 10, 11, and 14

The withdrawn proposal was an earlier hydrogen transfer from C14 to O11; it was withdrawn, not rejected as an invalid elementary step, because removing an H from C14 made C14 a CH radical and failed the required \(\mathrm{O-CH_2}\) local motif. Transfer from C13 preserved that motif and allowed the endpoint to confirm.

The engine verified bond and electron bookkeeping and the declared structural target. It did not establish barriers, spin coupling, cage escape, or excited-state accessibility, and this route is one plausible radical-chain mechanism rather than a uniquely proven one.
