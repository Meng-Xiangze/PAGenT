# 84 · PET ester cleavage by superoxide

[All cases](../README.md)  ·  [Operation record](record.json)  ·  [← 83](../83/README.md)  ·  [85 →](../85/README.md)

**Answered** · declared target matched · 12 requests

## Original question

Poly(ethylene terephthalate) (PET), repeating unit –O–CH2CH2–O–C(=O)–C6H4–C(=O)–, is exposed to superoxide anion (O₂•⁻) in the dark. Superoxide anion is in unlimited supply. Propose a plausible elementary pathway that cleaves a backbone ester linkage and leaves a carboxylate chain end (–C(=O)O⁻). The carboxylate chain end must still be on a PET fragment at the end.

## Retained pathway

![Retained events in sequence](path.svg)

Brackets with ‡ show proposed bond changes. Electronic labels describe the proposed states.

## First answer

A four-step formal pathway was built and verified for the stated PET fragment; it uses one superoxide anion, requires no water or light, and cleaves the acyl–oxygen bond of the ester.

1. **Superoxide radical addition to the ester carbonyl.**\
   The radical terminus O16 of O₂•⁻ adds to carbonyl carbon C5 of the PET ester. The C5=O6 π bond becomes a C5–O6 single bond and the unpaired electron moves to O6; O15 remains anionic. This gives a tetrahedral radical adduct.

2. **β-Scission of the tetrahedral adduct — ester cleavage.**\
   The O6 radical reforms the C5=O6 double bond while the C5–O4 σ bond breaks. O4 becomes an alkoxy radical on the ethylene-oxide part of the chain. This is the verified backbone cleavage: bond **C5–O4** is lost. The aromatic PET fragment now carries C5(=O6)–O16–O15⁻, while O4 remains on the other PET-derived fragment.

3. **Radical displacement at the peroxy O–O bond.**\
   The chain-bound O4 radical attacks O15 of the O15–O16 peroxide bond. O4–O15 forms and O15–O16 breaks, moving the radical to O16. This produces an acyloxy radical, Ar–C5(=O6)–O16•, on the aromatic PET fragment and an –O4–O15⁻ peroxide unit on the ethylene fragment.

4. **Single-electron transfer to give the carboxylate.**\
   O15⁻ transfers one electron to the acyloxy radical O16•. O16 becomes a closed-shell O⁻ attached to C5, giving the required aromatic PET carboxylate end **Ar–C5(=O6)–O16⁻**. O15 becomes a neutral oxygen radical on the other fragment, O4–O15•.

The confirmed product motif is therefore `c-C(-[O⁻])=O` on the aromatic PET fragment, with atoms C5(=O6)–O16⁻ retained and still attached through C5–C7 to the terephthalate ring. The verified cleavage is C5–O4. The other fragment retains O1–CH₂–CH₂–O4–O15• and its open chain site.

Bookkeeping: the overall charge remains −1 and the total radical count remains one. The carboxylate oxygen is O16 from superoxide; the original ester oxygen O4 ends on the other fragment. The path contains 4 accepted elementary steps, with no expansions, added supplies, withdrawals, or rejected step checks. The verification checks connectivity, atom/charge balance and the declared cleavage/product motifs; it does not establish a barrier, kinetic accessibility, radical-pair spin conservation, or behaviour in a particular solvent. The peroxide radical fragment would of course require a subsequent termination or trapping step in a real system.

<details>
<summary>Starting pool, declared endpoint and event ledger</summary>

### Starting pool

Submitted SMILES · `[*:1][O:1][CH2:2][CH2:3][O:4][C:5](=[O:6])[c:7]1[cH:8][cH:9][c:10]([cH:11][cH:12]1)[C:13](=[O:14])[*:2].[O-:15][O:16]`

Mapped structures in the initial material pool

`*[O:1][CH2:2][CH2:3][O:4][C:5](=[O:6])[c:7]1[cH:8][cH:9][c:10]([C:13](*)=[O:14])[cH:11][cH:12]1`

`[O-:15][O:16]`

### Modelling assumptions

The superoxide anion is treated as a reactant in unlimited supply, written [O-]-[O•].

No bulk solvent is specified; no water is added by assumption.

The stated dark condition excludes direct photoexcitation/photochemical pathways.

### Declared endpoint

- cleaved · `[C:1](=[O])[O:2]`
- chain · `c-C(-[O&-])=O`

### Event ledger

1. **Radical 3-centre relay** · C5–O6 2→1 · Form C5–O16 · O6 unpaired e⁻ 0→1 · O16 unpaired e⁻ 1→0
2. **Radical 3-centre relay** · Break O4–C5 · C5–O6 1→2 · O4 unpaired e⁻ 0→1 · O6 unpaired e⁻ 1→0
3. **Radical 3-centre relay** · Form O4–O15 · Break O15–O16 · O4 unpaired e⁻ 1→0 · O16 unpaired e⁻ 0→1
4. **Single-electron transfer** · O15 charge -1→0 · O15 unpaired e⁻ 0→1 · O16 charge 0→-1 · O16 unpaired e⁻ 1→0

</details>
