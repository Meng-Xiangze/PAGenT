# Case 79

[All questions](../README.md) · [Operation record](record.json)

**reported** · declared target matched · 9 requests

## Original question

A cellulose chain composed of β-1,4-linked glucopyranosyl units, each bearing hydroxyl groups at C2, C3 and C6, is exposed to hydroxyl radicals (HO•) in air. The hydroxyl radicals are in unlimited supply. Propose a plausible elementary pathway, initiated by HO•, that forms a hydroperoxide group (C–OOH) on a ring carbon of the sugar unit. The hydroperoxide must still be on the cellulose chain at the end.

## Starting pool

Submitted SMILES · `OC[C@H]1O[C@@H](*)[C@H](O)[C@@H](O)[C@@H]1O*.O=O.[OH]`

Mapped structures in the initial material pool

`*[C@@H:5]1[O:4][C@H:3]([CH2:2][O:1][H:15])[C@@H:10]([O:11]*)[C@H:8]([O:9][H:17])[C@H:6]1[O:7][H:16]`

`[O:12]=[O:13]` · X3Sigma_g-

`[O:14][H:18]`

### Modelling assumptions

Air is modeled as O2 (triplet); no bulk water is assumed.

Hydroxyl radicals HO• are supplied unlimitedly and are represented as [OH].

The cellulose repeat is written as one anhydroglucose residue with C1 and O4 open ports; the hydroperoxide position is unrestricted among sugar ring carbons.

Other radical steps and byproducts are inferred freely and are not locked.

## Retained pathway

![Retained steps](path.svg)

Each row shows the participating species. The engine checked these edits against the material pool. It did not establish kinetics, chemical preference or agreement with the original question.

1. **Radical 3-centre relay** · Form O14–H19 · C3 implicit H 1→0 · C3 unpaired e⁻ 0→1 · O14 unpaired e⁻ 1→0

2. **Homolysis ↔ recombination** · Form C3–O12 · O12–O13 2→1 · C3 unpaired e⁻ 1→0 · O13 unpaired e⁻ 0→1 · O12–O13 triplet→∅

3. **Radical 3-centre relay** · Form O13–H20 · C8 implicit H 1→0 · C8 unpaired e⁻ 0→1 · O13 unpaired e⁻ 1→0

### Declared endpoint

- chain · `[C&R]-[O&X2]-[O&H1]`

## Computation

no new calculation

## First answer

**Confirmed pathway** (`path_id: 0938d11901f4`, endpoint verified). The engine accepted 3 elementary steps, with 0 expansions, 0 pool supplements, 0 withdrawals and 0 rejected step checks.

### Mechanism

Starting pool: one β-1,4-linked anhydroglucose residue (C1 and O4 open ports), triplet O₂, and HO•. The hydroperoxide position was unrestricted, so a ring C–H was chosen as the representative site.

1. **Initiation — H-atom abstraction by HO•**\
   HO• (O14, bearing H18) abstracts H19 from ring carbon C3 through an open three-centre radical relay:
   - O14–H19 formed; C3–H19 broken
   - O14 radical quenched; C3 becomes a carbon-centred radical
   - Product: water (O14H18H19) plus a C3 radical on the intact cellulose ring.

2. **O₂ capture — formation of the chain-bound peroxyl radical**\
   The C3 radical combines with one oxygen of triplet O₂ (O12–O13). In the engine this is the reverse of homolytic cleavage:
   - C3–O12 formed
   - O12–O13 bond order 2 → 1
   - C3 radical quenched; radical moves to terminal O13
   - Product: cellulose–C3–O12–O13•, still attached to the chain.

3. **Hydroperoxide formation — H-atom transfer from a neighbouring C–H**\
   The terminal peroxyl radical O13• abstracts H20 from the neighbouring ring carbon C8:
   - O13–H20 formed; C8–H20 broken
   - O13 radical quenched; C8 becomes a radical
   - Product: cellulose–C3–O12–O13–H20, i.e. a C–OOH hydroperoxide on ring carbon C3.

### Verified endpoint

The final chain motif `[C&R]-[O&X2]-[O&H1]` matched atoms **3 (ring C), 12 (O), 13 (O)**. Atom 3 remains part of the glucopyranose ring and connected through the open ports s1/s2, so the hydroperoxide is still on the cellulose chain. The pool retains the C8 radical on the chain and a separate water molecule; no ring opening or depolymerization was introduced.

### Basis and limits

The pathway uses the chemically standard sequence for aerobic radical oxidation: HO• abstraction → carbon radical → O₂ addition → peroxyl H-atom abstraction. The O₂ capture step follows the general precedent that alkyl radicals add to O₂ without a significant entrance barrier; that precedent comes from gas-phase/small-radical systems, whereas this is a condensed-phase carbohydrate environment. The H donor in step 3 was chosen as an adjacent sugar C–H; other donors or radical–radical quenching routes were not tested and are not excluded. No barriers, spin-crossing probabilities, cage effects, or reaction yields were calculated; the engine verified bond/electron bookkeeping and the declared structural endpoint only. The C8 radical’s later fate is unresolved and not required for the hydroperoxide endpoint.
