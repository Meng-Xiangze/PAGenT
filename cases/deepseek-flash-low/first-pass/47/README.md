# 47 · Allylic oxidation of natural rubber

[All cases](../README.md)  ·  [Operation record](record.json)  ·  [← 46](../46/README.md)  ·  [48 →](../48/README.md)

**Answered** · declared target matched · 11 requests

## Original question

Natural rubber, that is polyisoprene, with the repeating unit –CH2–C(CH3)=CH–CH2–, undergoes thermo-oxidative aging in air, in the dark. Propose a plausible elementary pathway that forms an allylic hydroperoxide group (C–OOH) on an allylic carbon of a backbone methylene. The hydroperoxide must still be on the polyisoprene chain at the end.

## Retained pathway

![Retained events in sequence](path.svg)

Brackets with ‡ show proposed bond changes. Electronic labels describe the proposed states.

## First answer

## Result: the hydroperoxide on the chain is verified

The path `b5e52d582fc0` is confirmed (`endpoint_verified: true`). Three committed elementary steps on the numbered pool gave:

| step | rule | actual atom changes |
|---|---|---|
| 1 | radical_3center_relay | C1–H15 broke; O6–H15 formed; O6=O7 (triplet O₂) dropped to O6–O7; radical left on C1, radical left on O7 → allylic chain radical + HOO• |
| 2 | homolysis_recombination (reverse) | C1–O13 formed; O13=O14 dropped to O13–O14 single with the unpaired electron on O14 → allylic peroxyl radical C1–O13–O14• |
| 3 | radical_3center_relay | O14–H15 formed; O6–H15 broke; O6–O7 went back to order 2 → C1–O13–O14–H on the chain + O₂ released |

Atom 13/14/15 are the hydroperoxide; atom 1 is the former allylic methylene, which lost one hydrogen. The final pool is `mol_7` (chain, atoms 1–5, 8–12, 13–15) plus `mol_8` (O6=O7, electronic term unknown). The endpoint chain was matched through atoms **[1, 2, 4, 11, 13, 14]** — i.e. the tertiary carbon C2 and alkene carbon C4 of the repeat unit, the neighbouring backbone CH₂ C11 on the far side of the junction (from the one `expand_chain` at s1, which was needed to give the allylic carbon a real CH₂ neighbour), and the two hydroperoxide oxygens. Chain retention is therefore verified, not assumed.

## Mechanism

Dark thermo-oxidative initiation, no photons (max_photons 0, none used): ground-state O₂ slowly abstracts an allylic methylene hydrogen of the repeat unit. The step is only mildly uphill because a weak allylic C–H is traded for a hydroperoxyl O–H, and it produces two radicals at once — the allylic chain radical and HOO•. The allylic radical is then captured by a second O₂ molecule (a `supplement_pool` of air-fed O₂), which costs essentially nothing: consistent with the barrierless R• + O₂ → ROO• precedent A4, though an analogy is not a barrier for this chain. The peroxyl is quenched by H transfer from the HOO• of step 1, which is the familiar self-reaction of peroxyl radicals (ROO• + HOO• → ROOH + O₂). All three steps share atoms 1, 6, 14, 15 as edited centres, so the product is traced back through the edits, not just through a shared molecule.

## What is not established

- **Initiation rate.** Step 1 was verified for bonds and electron bookkeeping only. No barrier or ΔH was computed here, so I have not shown that uncatalysed O₂ abstraction keeps up with the aging timescale; in real rubber, hydroperoxide homolysis (precedent R1 is a different system) and trace radicals usually dominate once peroxide has built up. A control calculation on the C1–H/O₂ abstraction and comparison with hydroperoxide O–O homolysis is what would change this choice.
- **Identity of the H donor.** In a bulk polymer the propagating H abstractor is normally another ROO• on a neighbouring chain, not HOO• (HOO• largely disproportionates). Using HOO• here is a chemically valid elementary step with the supplies actually present, but it is a choice of convenience: another chain's peroxyl would need a second polymer chain, which air does not supply.
- **Spin.** Step 3 pairs the two unpaired electrons. Two doublets can couple as a singlet (giving ¹O₂, spin-allowed but ~22 kcal/mol above ground state) or as a triplet (giving ³O₂, spin-allowed on the triplet surface, as in the triplet channel of A5). The engine does not assign spin coupling or surface crossings, and I declined to redraw the released O₂'s radical count to force a term, so `mol_8` is recorded with unknown term. The hydroperoxide itself is a closed-shell singlet either way.
- **Nothing was rejected or withdrawn.** 3 committed steps, 1 chain expansion, 1 added O₂, 0 withdrawals, 0 failed step checks. The only alternative considered and dropped without a tool call was a concerted O₂ addition/H transfer, which would have merged O₂ capture with the O–H bond-forming step.

<details>
<summary>Starting pool, declared endpoint and event ledger</summary>

### Starting pool

Submitted SMILES · `[*:1][CH2:1][C:2]([CH3:3])=[CH:4][CH2:5][*:2].[O:6]=[O:7]`

Mapped structures in the initial material pool

`*[CH2:1][C:2]([CH3:3])=[CH:4][CH2:5]*`

`[O:6]=[O:7]` · X3Sigma_g-

### Modelling assumptions

Natural rubber is represented as the regular cis-1,4-polyisoprene repeat -CH2-C(CH3)=CH-CH2-.

Air is represented as ground-state O2 (O=O); other air components are not explicit reactants.

Dark thermo-oxidative aging excludes photochemical initiation; the elementary pathway is to be inferred.

The hydroperoxide may be placed on either allylic backbone methylene of the repeat unit; the locked motif allows either allylic methylene adjacent to the C=C.

Other oxidation products and elementary steps are inferred and are not locked as required endpoints.

### Declared endpoint

- chain · `[C&H1](-C=C)(-O-[O&H1])-[C&H2]`

### Event ledger

1. **Radical 3-centre relay** · O6–O7 2→1 · Form O6–H15 · C1 implicit H 2→1 · C1 unpaired e⁻ 0→1 · O7 unpaired e⁻ 0→1 · O6–O7 triplet→∅
2. **Homolysis ↔ recombination** · Form C1–O13 · O13–O14 2→1 · C1 unpaired e⁻ 1→0 · O14 unpaired e⁻ 0→1 · O13–O14 triplet→∅
3. **Radical 3-centre relay** · O6–O7 1→2 · Break O6–H15 · Form O14–H15 · O7 unpaired e⁻ 1→0 · O14 unpaired e⁻ 1→0 · O6–O7 ∅→unknown

</details>
