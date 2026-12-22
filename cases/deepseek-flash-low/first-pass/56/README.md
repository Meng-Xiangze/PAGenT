# 56 · Oxidative release of CO₂ from PE

[All cases](../README.md)  ·  [Operation record](record.json)  ·  [← 55](../55/README.md)  ·  [57 →](../57/README.md)

**Answered** · declared target matched · 26 requests

## Original question

Consider polyethylene (PE) in air, without irradiation. Assume a carbon-centered radical is already present at an internal site on the PE backbone. Starting from that radical, propose a plausible reaction pathway that ultimately releases carbon dioxide (CO₂).

## Retained pathway

![Retained events in sequence](path.svg)

Brackets with ‡ show proposed bond changes. Electronic labels describe the proposed states.

## First answer

A plausible non-photochemical route is oxidative backbone scission followed by peracid/acyloxy decarboxylation. In the numbered model the radical-bearing carbon is C2.

1. **O₂ capture:** C2• + O₄=O₅ (triplet O₂) → C2–O₄–O₅• peroxyl radical.
2. **Hydrogen abstraction:** O₅• abstracts H from adjacent backbone C3 → C2–O₄–O₅–H + C3•.
3. **Hydroperoxide homolysis:** O₄–O₅ breaks → C2–O₄• alkoxy radical + •O₅H.
4. **Radical termination:** •O₅H recombines with C3• → C3–O₅H.
5. **Alkoxy β-scission:** C2–O₄ becomes C=O while C1–C2 breaks → aldehydic C2(=O₄)H plus C1•. This is the verified backbone cleavage.
6. **Acyl-radical formation:** C1• abstracts the aldehydic H → closed-shell C1–H plus acyl radical C2(=O₄)•.
7. **Second O₂ capture:** the acyl radical adds O₂ (O₈–O₉) → C2(=O₄)–O₈–O₉• peracyl radical.
8. **Peracid formation:** O₉• abstracts H from C1 → peracid C2(=O₄)–O₈–O₉–H + C1•.
9. **Peracid O–O homolysis:** O₈–O₉ breaks → acyloxy radical C2(=O₄)–O₈• + •O₉H.
10. **Radical termination:** •O₉H recombines with C1• → C1–O₉H; C1 is capped as a hydroxylated chain end.
11. **Decarboxylation:** the O₈ radical electron forms the second C=O π bond while C2–C3 breaks → neutral O=C2=O₄ (CO₂, atoms 2, 4, and 8) plus a C3• chain-end radical.

The verified endpoint is therefore CO₂ as a separate molecule, with C1–C2 broken in step 5 and C2–C3 broken during CO₂ release in step 11. The remaining local polymer fragments are a hydroxylated C1 end and an α-hydroxy C3 chain radical; in air the latter would normally continue oxidizing or terminate.

This required 11 accepted elementary steps, one additional O₂ supply, no photons, no withdrawals, and no rejected step checks. The route is thermodynamically/electronic-bookkeeping consistent, but barriers were not computed: hydroperoxide and peracid O–O homolysis are slow at ordinary temperature and require long aging or local heating; radical cage recombination, spin/crossing details, and competing oxidation or termination channels remain unresolved.

<details>
<summary>Starting pool, declared endpoint and event ledger</summary>

### Starting pool

Submitted SMILES · `[*]C[CH]C[*].O=O`

Mapped structures in the initial material pool

`*[CH2:1][CH:2][CH2:3]*`

`[O:4]=[O:5]` · X3Sigma_g-

### Modelling assumptions

The pre-existing carbon-centred radical is a secondary backbone radical, shown as the central [CH] in a three-carbon window of polyethylene.

Air is represented by triplet dioxygen, O=O; nitrogen and trace species are omitted as spectators.

No irradiation is applied.

The carbon atom ultimately lost as CO2 may be the radical-bearing carbon or an adjacent backbone carbon, so only C-C scission needed to release carbon from the backbone is required at this stage.

### Declared endpoint

- free · `O=C=O`
- cleaved · `[CH2:1]-[CH:2]`

### Event ledger

1. **Homolysis ↔ recombination** · Form C2–O4 · O4–O5 2→1 · C2 unpaired e⁻ 1→0 · O5 unpaired e⁻ 0→1 · O4–O5 triplet→∅
2. **Radical 3-centre relay** · Form O5–H6 · C3 implicit H 2→1 · C3 unpaired e⁻ 0→1 · O5 unpaired e⁻ 1→0
3. **Homolysis ↔ recombination** · Break O4–O5 · O4 unpaired e⁻ 0→1 · O5 unpaired e⁻ 0→1
4. **Homolysis ↔ recombination** · Form C3–O5 · C3 unpaired e⁻ 1→0 · O5 unpaired e⁻ 1→0
5. **Radical 3-centre relay** · Break C1–C2 · C2–O4 1→2 · C1 unpaired e⁻ 0→1 · O4 unpaired e⁻ 1→0
6. **Radical 3-centre relay** · Form C1–H7 · C1 unpaired e⁻ 1→0 · C2 implicit H 1→0 · C2 unpaired e⁻ 0→1
7. **Homolysis ↔ recombination** · Form C2–O8 · O8–O9 2→1 · C2 unpaired e⁻ 1→0 · O9 unpaired e⁻ 0→1 · O8–O9 triplet→∅
8. **Radical 3-centre relay** · Break C1–H7 · Form H7–O9 · C1 unpaired e⁻ 0→1 · O9 unpaired e⁻ 1→0
9. **Homolysis ↔ recombination** · Break O8–O9 · O8 unpaired e⁻ 0→1 · O9 unpaired e⁻ 0→1
10. **Homolysis ↔ recombination** · Form C1–O9 · C1 unpaired e⁻ 1→0 · O9 unpaired e⁻ 1→0
11. **Radical 3-centre relay** · Break C2–C3 · C2–O8 1→2 · C3 unpaired e⁻ 0→1 · O8 unpaired e⁻ 1→0

</details>
