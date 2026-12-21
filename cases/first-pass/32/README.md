# 32 · Alkaline hydrolysis of nylon 6,6

[All cases](../README.md)  ·  [Operation record](record.json)  ·  [← 31](../31/README.md)  ·  [33 →](../33/README.md)

**Answered** · declared target matched · 9 requests

## Original question

Nylon 6,6 is immersed in aqueous sodium hydroxide. Propose a plausible elementary pathway by which hydroxide cleaves a backbone amide bond and forms a carboxylate chain end and an amine chain end. Both chain ends must be present at the end.

## Retained pathway

![Retained events in sequence](path.svg)

Brackets with ‡ show proposed bond changes. Electronic labels describe the proposed states.

## First answer

A verified two-step aqueous alkaline pathway is:

1. **Hydroxide addition to the amide carbonyl.**\
   Hydroxide O17 attacks backbone amide carbonyl C9. The C9=O10 π bond becomes C9–O10, while C9–O17 forms. This gives a tetrahedral intermediate with O10 bearing the negative charge and O17 retaining its proton H21. The Na⁺ ion is merely the counterion.

2. **C–N cleavage with a water-mediated proton relay.**\
   An explicit water molecule O22 mediates a six-centre relay: H21 moves from O17 to O22, while H23 moves from O22 to the amide nitrogen N8. Simultaneously, C9–N8 breaks and C9–O17 becomes a double bond. The water is regenerated, but with exchanged hydrogen identities.

The resulting products contain both required ends:

- **Carboxylate end:** C9 is bonded to O10⁻ and doubly bonded to O17, i.e. a carboxylate attached to the diacid segment.
- **Amine end:** N8 is now bonded to C7, H20 and H23, i.e. a neutral –CH₂–NH₂ chain end.

Overall this is the usual base-promoted amide hydrolysis stoichiometry:\
**amide + OH⁻ → carboxylate + amine**, with Na⁺ balancing the carboxylate and water acting catalytically as a proton relay rather than being net consumed.

The engine confirmed the path: the C9–N8 amide bond cleavage matched, the carboxylate motif at atoms 9/10/17 matched, the –CH₂–NH₂ motif at atoms 7/8 matched, and both product steps were linked to the observed endpoints. Recorded operations: 2 accepted steps, 1 water supplement, 0 expansions, 0 withdrawals and 0 rejected step checks. No local barrier calculation was performed; the water-relay choice is mechanistically motivated, and a direct four-centre proton transfer was not numerically tested here.

<details>
<summary>Starting pool, declared endpoint and event ledger</summary>

### Starting pool

Submitted SMILES · `[*:1]NCCCCCCNC(=O)CCCCC(=O)[*:2].[OH-].[Na+]`

Mapped structures in the initial material pool

`*[N:1]([CH2:2][CH2:3][CH2:4][CH2:5][CH2:6][CH2:7][N:8]([C:9](=[O:10])[CH2:11][CH2:12][CH2:13][CH2:14][C:15](*)=[O:16])[H:20])[H:19]`

`[O-:17][H:21]`

`[Na+:18]`

### Modelling assumptions

The polymer is represented by one complete nylon-6,6 period with open continuation sites at its two chain ports.

Hydroxide is the reactive base; sodium ion is a spectator.

Bulk water is supplied by the stated aqueous medium.

### Declared endpoint

- cleaved · `[C:1](=[O])[N:2]`
- chain · `C(=O)-[O&-]`
- chain · `[C&H2]-[N&H2]`

### Event ledger

1. **Closed-shell 3-centre relay** · C9–O10 2→1 · Form C9–O17 · O10 charge 0→-1 · O17 charge -1→0
2. **6-centre cyclic concerted** · Break N8–C9 · Form N8–H23 · C9–O17 1→2 · Break O17–H21 · Form H21–O22 · Break O22–H23

</details>
