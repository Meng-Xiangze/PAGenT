# 54 · Oxidative PP scission to a ketone end

[All cases](../README.md)  ·  [Operation record](record.json)  ·  [← 53](../53/README.md)  ·  [55 →](../55/README.md)

**Answered** · declared target matched · 16 requests

## Original question

Consider isotactic polypropylene heated in air, without irradiation. Propose a plausible reaction pathway in which the polymer backbone breaks and forms a ketone end group.

## Retained pathway

![Retained events in sequence](path.svg)

Brackets with ‡ show proposed bond changes. Electronic labels describe the proposed states.

## First answer

## Plausible thermal pathway

A free-radical autoxidation route accounts for both the backbone break and the ketone end group without any photon step.

1. **Slow thermal initiation at a tertiary backbone C–H**
   $$
   \ce{-CH2-C(H)(CH3)- + ^3O2 -> -CH2-C^. (CH3)- + HOO^.}
   $$
   The tertiary hydrogen is the most labile backbone hydrogen. This initiation is slow thermally but becomes more important at elevated temperature; radical impurities or pre-existing hydroperoxides would normally accelerate it.

2. **Rapid trapping of the backbone radical by oxygen**
   $$
   \ce{-C^. (CH3)- + O2 -> -C(OO^.)(CH3)-}
   $$
   This gives the tertiary backbone peroxyl radical.

3. **Six-membered intramolecular hydrogen transfer**
   The terminal peroxyl oxygen abstracts a tertiary hydrogen from the neighbouring repeat unit through an
   $`\ce{O-O-C-C-C-H}`$ six-membered relay, giving a polymer-bound hydroperoxide and moving the radical to the neighbouring backbone carbon.

4. **Thermal O–O homolysis of the hydroperoxide**
   $$
   \ce{-C(OOH)- -> -C(O^.)- + HO^.}
   $$
   This produces the key backbone alkoxy radical.

5. **β-Scission of the alkoxy radical**
   The oxygen radical forms a C=O π bond while the adjacent backbone C–C bond cleaves:
   $$
   \ce{-CH2-C(O^.)(CH3)- -> ^.CH2- + O=C(CH3)-}.
   $$
   In the numbered pool this is the cleavage of atoms **C1–C2**, with **C2–O10** becoming a double bond. The retained carbonyl carbon is bonded to the methyl group C3 and to the continuing chain through C8, so the product contains an $`\ce{R-C(=O)-CH3}`$ ketone end group. The other fragment carries the radical at the former C1 carbon.

Overall, oxidation at a tertiary backbone carbon followed by hydroperoxide homolysis and β-scission converts
$`\ce{-CH2-C(H)(CH3)-}`$ into a ketone-ended fragment $`\ce{O=C(CH3)-}`$, with the C1–C2 backbone bond broken.

## Verification and limitations

- `confirm_path` succeeded: the required **C1–C2 cleavage** was matched at step 5, and the **\*-C(=O)-C ketone motif** was matched on atoms 2, 3, 8 and 10.
- Operations recorded: **5 accepted elementary steps, 1 chain expansion, 1 supplementary O2 supply, 0 withdrawals and 0 rejected step checks**.
- No irradiation was used; the recorded photon limit is zero.
- HOO•, HO•, the C7 backbone radical and the C1 radical fragment remain in the pool. They were not quenched; in a real polymer they would propagate further oxidation or terminate.
- The engine verified bond orders, electron bookkeeping and the declared endpoint, not actual barriers. No DFT barrier calculation was performed. The intramolecular geometry of step 3 could not be inspected because the inspection call failed on a stereochemical-capping limitation; that tool error was not a rejected or withdrawn chemical step.
- Radical-pair spin coupling after the radical steps is left unassigned, and the relative importance of this direct O2 initiation versus initiation from trace hydroperoxides or impurities is not determined here.

<details>
<summary>Starting pool, declared endpoint and event ledger</summary>

### Starting pool

Submitted SMILES · `[*:1]C[C@H](C)[*:2].O=O`

Mapped structures in the initial material pool

`*[CH2:1][C@@H:2](*)[CH3:3]`

`[O:4]=[O:5]` · X3Sigma_g-

### Modelling assumptions

Air is represented by triplet dioxygen O=O; no irradiation is included.

The regular isotactic polypropylene chain is represented by one stereochemically defined repeat [*:1]C[C@H]\(C)[*:2] with a C-C inter-unit junction.

Thermal initiation is assumed to involve abstraction of a tertiary backbone C-H from polypropylene, for example by O2 or a radical impurity.

The requested ketone end group is modeled as a methyl ketone R-C(=O)-CH3 attached to a continuing polymer chain.

Only one representative backbone scission and one ketone chain end are required; further oxidation products are optional.

### Declared endpoint

- cleaved · `[C&H2:1]-[C&H1:2]`
- chain · `*-C(=O)-C`

### Event ledger

1. **Radical 3-centre relay** · O4–O5 2→1 · Form O4–H9 · C2 implicit H 1→0 · C2 unpaired e⁻ 0→1 · O5 unpaired e⁻ 0→1 · O4–O5 triplet→∅
2. **Homolysis ↔ recombination** · Form C2–O10 · O10–O11 2→1 · C2 unpaired e⁻ 1→0 · O11 unpaired e⁻ 0→1 · O10–O11 triplet→∅
3. **Radical 3-centre relay** · Form O11–H12 · C7 implicit H 1→0 · C7 unpaired e⁻ 0→1 · O11 unpaired e⁻ 1→0
4. **Homolysis ↔ recombination** · Break O10–O11 · O10 unpaired e⁻ 0→1 · O11 unpaired e⁻ 0→1
5. **Radical 3-centre relay** · Break C1–C2 · C2–O10 1→2 · C1 unpaired e⁻ 0→1 · O10 unpaired e⁻ 1→0

</details>
