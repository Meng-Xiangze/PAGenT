# Case 02

[All questions](../README.md) · [Operation record](record.json)

**reported** · declared target matched · 17 requests

## Original question

Consider polypropylene (PP) undergoing thermal degradation in the dark without oxygen. Propose a plausible sequence of elementary reactions that forms a carbon–carbon double bond on the polymer backbone.

## Starting pool

Submitted SMILES · `[*:1]CC(C)[*:2]`

Mapped structures in the initial material pool

`*[CH2:1][CH:2](*)[CH3:3]`

### Modelling assumptions

Tacticity and chain length are unspecified; the regular propylene repeat is modeled without specified stereochemistry.

The polymer is treated as a closed-shell hydrocarbon in the dark with no oxygen and no other stated reagents.

Thermal degradation is allowed to proceed by radical-chain C-H abstraction and beta-scission/disproportionation steps inferred here.

## Retained pathway

![Retained steps](path.svg)

Each row shows the participating species. The engine checked these edits against the material pool. It did not establish kinetics, chemical preference or agreement with the original question.

1. **Homolysis ↔ recombination** · C2 implicit H 1→0 · C2 unpaired e⁻ 0→1 · H10 unpaired e⁻ 0→1

2. **Radical 3-centre relay** · Form H10–H11 · C1 implicit H 2→1 · C1 unpaired e⁻ 0→1 · H10 unpaired e⁻ 1→0

3. **Radical 3-centre relay** · C1–C2 1→2 · Break C2–C3 · C1 unpaired e⁻ 1→0 · C3 unpaired e⁻ 0→1

4. **Homolysis ↔ recombination** · Form C2–C3 · C2 unpaired e⁻ 1→0 · C3 unpaired e⁻ 1→0

### Declared endpoint

- chain · `C-C=C-C`

## Computation

no new calculation

## First answer

One plausible **dark, oxygen-free thermal route** to an internal backbone C=C in polypropylene is a radical dehydrogenation of two adjacent backbone carbons. In the engine model the propylene repeat was expanded to a segment

`C6–C5(CH3 C4)–C1–C2(CH3 C3)–C9–C8–C7`

with C1 originally a backbone CH2 and C2 a backbone CH.

### Elementary sequence

1. **Thermal C–H homolysis at the tertiary backbone carbon C2**\
   C2–H → C2• + H• (the H becomes atom H10).\
   This is the initiation step; it is high-barrier and therefore represents a high-temperature channel, not a low-temperature process.

2. **H• abstraction of an adjacent hydrogen from C1**\
   H10• + H–C1 → H–H (H10–H11) + C1•.\
   This produces H2 and leaves C1• adjacent to C2•: a vicinal backbone diradical.

3. **Three-centre radical relay / β-scission-type unsaturation**\
   C1• couples with the C2–C3 σ bond: C1–C2 becomes a double bond and C2–C3 is temporarily broken, expelling the C3 methyl radical.\
   Formally: C1–C2 1→2, C2–C3 1→0; C1 radical is quenched and C3 becomes a radical, while C2 remains a vinyl radical.

4. **Radical recombination restores C2–C3**\
   C2• + C3• → C2–C3 σ bond.\
   Both unpaired electrons are paired, and the methyl substituent is reattached.

### Net result

The final polymer segment contains the internal backbone double bond

`C5–C1=C2–C9`

as well as the four-carbon motif `C–C=C–C`; H2 is released as a by-product. The backbone path is retained, and the methyl substituent at C2 is restored. No O2 or photons are involved.

### Verification and caveats

- The engine recorded **4 accepted elementary steps**, **2 chain expansions**, **0 supplies**, **2 withdrawals**, and **0 rejected step checks**.
- Both withdrawals discarded uncommitted drafts: an initial C1–H homolysis and an attempted forward C1–C2 homolysis that would have cleaved the bond rather than formed the π bond. They were not chemical steps and did not alter the final path.
- `confirm_path` succeeded and verified the requested `C–C=C–C` motif and the quoted requirement “forms a carbon–carbon double bond on the polymer backbone.”
- This is a plausible high-temperature disproportionation/dehydrogenation-type channel, not a claim that it is the dominant PP degradation pathway. Conventional single-macroradical β-scission more typically gives a terminal alkene. No barrier calculation, spin-coupling treatment, cage-effect estimate, or comparison with other pathways was performed here.
