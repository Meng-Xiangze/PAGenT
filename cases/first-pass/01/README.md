# Case 01

[All questions](../README.md) · [Operation record](record.json)

**reported** · declared target matched · 11 requests

## Original question

Consider polyethylene (PE) undergoing thermal degradation in the dark without oxygen. Propose a plausible sequence of elementary reactions that forms a carbon–carbon double bond on the polymer backbone.

## Starting pool

Submitted SMILES · `[*:1][CH2:1][CH2:2][*:2]`

Mapped structures in the initial material pool

`*[CH2:1][CH2:2]*`

### Modelling assumptions

The polymer is represented as a regular linear polyethylene chain with unspecified continuation at both open chain ends.

No oxygen-containing species are present because the degradation is explicitly without oxygen.

Temperature and any initiator are unspecified, so the sequence begins with a generic thermally accessible C-C homolysis and proceeds through carbon-centered radical intermediates.

Only formation of a backbone C=C bond is required; other degradation products and secondary crosslinking or aromatization are not constrained.

## Retained pathway

![Retained steps](path.svg)

Each row shows the participating species. The engine checked these edits against the material pool. It did not establish kinetics, chemical preference or agreement with the original question.

1. **Homolysis ↔ recombination** · Break C1–C2 · C1 unpaired e⁻ 0→1 · C2 unpaired e⁻ 0→1

2. **Radical 3-centre relay** · Form C1–H7 · C1 unpaired e⁻ 1→0 · C5 implicit H 2→1 · C5 unpaired e⁻ 0→1

3. **Homolysis ↔ recombination** · C2–C5 1→2 · C2 unpaired e⁻ 1→0 · C5 unpaired e⁻ 1→0

### Declared endpoint

- chain · `C=C`

## Computation

no new calculation

## First answer

## Proposed dark, oxygen-free PE degradation sequence

A six-carbon linear PE segment with open chain continuations was used to model the backbone. The engine accepted three elementary steps and confirmed a backbone C=C bond.

1. **Backbone C–C homolysis**\
   The C1–C2 single bond breaks homolytically:
   \[
   \ce{PE-C1-C2-PE -> PE-C1^. + ^.C2-PE}
   \]
   C1 and C2 each gain one unpaired electron. This is the radical initiation step and also produces chain scission.

2. **Intermolecular radical hydrogen relay**\
   Carbon radical C1 abstracts a hydrogen (H7) from backbone carbon C5 on the radical-bearing partner fragment:
   \[
   \ce{C1^. + C5-H -> C1-H + C5^.}
   \]
   C1 is quenched, the C5–H bond is broken, and the radical moves to C5. This places radicals on adjacent carbons C2 and C5 in the same fragment.

3. **Radical recombination to a π bond**\
   The two adjacent carbon radicals C2 and C5 combine their unpaired electrons:
   \[
   \ce{C2^. - C5^. -> C2=C5}
   \]
   The existing C2–C5 single bond becomes a double bond, leaving C5–C6 attached so the double bond is on the PE chain as a vinyl terminus, rather than being free ethylene.

## Verified outcome

- The engine confirmed the target motif **C=C** at atoms **2 and 5**.
- All three accepted steps are linked to the final product.
- No photons were involved, consistent with the stated dark conditions.
- No oxygen or other supplemental reagent was added.
- Operations: **3 steps, 2 chain expansions, 0 supplies, 0 withdrawals, 0 rejected step checks**.
- Carbon and hydrogen counts and formal charges are conserved through each step; the final pool has no remaining unpaired electrons.

## What the engine did and did not establish

The engine verified connectivity, bond-order changes, electron bookkeeping, atom conservation, and the declared endpoint. It did **not** calculate activation barriers, establish radical-pair spin coupling or cage escape, or prove that this pathway outcompetes other thermal routes. In particular, the intermolecular H transfer in step 2 requires the two radical-bearing fragments to encounter or remain in proximity. This sequence is therefore a structurally validated, mechanistically plausible route to a **terminal backbone vinyl C=C**, not a complete kinetic or energetic proof.
