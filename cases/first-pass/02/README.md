# Case 02

[All questions](../README.md) · [Operation record](record.json)

**reported** · declared target matched · 14 requests

## Original question

Consider polypropylene (PP) undergoing thermal degradation in the dark without oxygen. Propose a plausible sequence of elementary reactions that forms a carbon–carbon double bond on the polymer backbone.

## Starting pool

Submitted SMILES · `[*:1]CC([*:2])C`

Mapped structures in the initial material pool

`*[CH2:1][CH:2](*)[CH3:3]`

### Modelling assumptions

The polymer is regular head-to-tail polypropylene, represented by one -CH2-CH(CH3)- repeat.

Thermal degradation is treated as a radical process in the dark and in the absence of oxygen.

Any unspecified byproducts such as alkanes or small radical fragments are not fixed in advance.

## Retained pathway

![Retained steps](path.svg)

Each row shows the participating species. The engine checked these edits against the material pool. It did not establish kinetics, chemical preference or agreement with the original question.

1. **Homolysis ↔ recombination** · C8 implicit H 1→0 · C8 unpaired e⁻ 0→1 · H10 unpaired e⁻ 0→1

2. **Radical 3-centre relay** · Break C2–C9 · C8–C9 1→2 · C2 unpaired e⁻ 0→1 · C8 unpaired e⁻ 1→0

### Declared endpoint

- chain · `C=C`

## Computation

no new calculation

## First answer

The engine verified a two-step radical path that puts a C=C on the polypropylene chain (path confirmed, endpoint `chain: C=C` matched at atoms C8=C9 of chain mol_5).

## Proposed sequence (dark, O₂-free, thermal)

**Representation.** Regular head-to-tail PP: `[*:1]CH2–CH(CH3)–[*:2]`; the written window was extended at both open sites so the two reacting units are explicit (atoms 8 (tertiary CH), 9 (CH2), 2 (tertiary CH)).

**Step 1 — Initiation: C–H homolysis at the tertiary backbone carbon**
- C8–H → C8• + H• (H10). Bond order 1→0; unpaired electrons 0→1 on C8 (and one on released H10).
- Basis: the tertiary C–H is the weakest C–H in PP; this is the standard dark, oxygen-free radical initiation. The engine flagged the C8•/H• spin coupling as unassigned.

**Step 2 — Propagation/chain scission: β-scission of the tertiary macroradical (three-centre radical relay)**
- C8–C9 becomes a double bond (order 1→2) and the C9–C2 backbone bond breaks (order 1→0); the unpaired electron moves from C8 to C2. No charge change; one radical before and after.
- Result: **chain mol_5 = polymer–C(CH3)=CH2** (atoms 7–8=9) — the classic vinylidene end group of PP thermolysis, still attached to the chain through the open site s1 at C8. The complementary fragment mol_4 is a secondary macroradical (`–CH(CH3)•` end, atoms 1–6, open site s1 at C6); H• (mol_3) is left as a bystander.

So the C=C resides on the chain-bearing fragment: one σ C–C bond broken, one π bond formed, chain retention on the alkene end.

## What was withdrawn, and why
- The first branch I tested (Step 1: C–C homolysis of the weak backbone bond C1–C2, then β-scission) was **withdrawn, not rejected**: it is bookkeeping-valid but gives propene (an unattached molecule) plus a radical chain, so the double bond is not on the polymer backbone.

## Unchecked requirements
- Barriers were not calculated; the engine checks connectivity, electron bookkeeping and the declared endpoint only. Thermodynamic plausibility rests on the weak tertiary C–H and the exothermic alkene formation.
- Radical-pair spin coupling (C8•/H•), any H• abstraction or recombination, and the fate of the two macroradicals (mol_4 and mol_5) are not traced here.
- The operation counts: 2 elementary steps, 2 chain expansions, 2 withdrawals, 0 rejected step checks, 0 supplies added.
