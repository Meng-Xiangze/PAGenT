# 30 · Phenoxide end formation in bisphenol A polycarbonate

[All cases](../README.md)  ·  [Operation record](record.json)  ·  [← 29](../29/README.md)  ·  [31 →](../31/README.md)

**Answered** · declared target matched · 9 requests

## Original question

Consider bisphenol-A polycarbonate undergoing hydrolysis in alkaline aqueous solution. Propose a plausible sequence of elementary reactions that cleaves a carbonate linkage and gives a polymer fragment bearing a phenoxide terminus.

## Retained pathway

![Retained events in sequence](path.svg)

Brackets with ‡ show proposed bond changes. Electronic labels describe the proposed states.

## First answer

A plausible alkaline-hydrolysis sequence is a two-step acyl-oxygen cleavage at the carbonate carbon. The verified steps are:

1. **Hydroxide attack on the carbonate carbonyl**
   - Hydroxide O20 attacks carbonate carbon C18.
   - The C18=O19 π bond is reduced to a C18–O19 single bond.
   - A new C18–O20 bond forms.
   - Charge moves from O20 (−1 → 0) to O19 (0 → −1), giving the tetrahedral intermediate.

2. **Collapse to a phenoxide terminus**
   - The O19 lone pair reforms C18=O19.
   - The C18–O17 bond breaks, expelling the aryl oxygen as phenoxide.
   - Charge moves from O19 (−1 → 0) to O17 (0 → −1).
   - The polymer fragment terminating at O17 therefore bears the phenoxide group.

The carbonate-containing coproduct has C18=O19, C18–OH20—the proton retained from the attacking hydroxide—and C18–O41 continuing into the adjacent repeat unit. The original water molecule remains a spectator in this particular verified sequence.

The path confirmation matched the required broken carbonate bond as atoms **[17,18]** in step 2 and matched the phenoxide-terminated chain through atoms **1–17**. The recorded counts were two accepted steps, one chain expansion, no supplements and no withdrawals. One preliminary check was rejected only because the direction of the reversible rule was ambiguous; resubmitting the same step with direction “forward” succeeded. It was not a chemical rejection. The engine verified connectivity, charge/electron bookkeeping and the declared endpoint; it did not establish a barrier or exclude other mechanisms.

<details>
<summary>Starting pool, declared endpoint and event ledger</summary>

### Starting pool

Submitted SMILES · `[*:1]Oc1ccc(cc1)C(C)(C)c1ccc(cc1)OC(=O)[*:2].[OH-].O`

Mapped structures in the initial material pool

`*[O:1][c:2]1[cH:3][cH:4][c:5]([C:8]([CH3:9])([CH3:10])[c:11]2[cH:12][cH:13][c:14]([O:17][C:18](*)=[O:19])[cH:15][cH:16]2)[cH:6][cH:7]1`

`[O-:20][H:22]`

`[O:21]([H:23])[H:24]`

### Modelling assumptions

The polymer is a regular linear bisphenol-A polycarbonate chain, and only one representative carbonate linkage is considered.

Alkaline aqueous solution is represented explicitly by hydroxide ion and water; the countercation is omitted.

The phenoxide-terminated polymer fragment is tracked at the chain end, while the fate of the small-molecule carbonate coproduct is left open.

### Declared endpoint

- cleaved · `[C:1](=O)(O)[O:2]c1ccccc1`
- chain · `[O-]c1ccc(cc1)C(C)(C)c1ccc(cc1)O`

### Event ledger

1. **Closed-shell 3-centre relay** · C18–O19 2→1 · Form C18–O20 · O19 charge 0→-1 · O20 charge -1→0
2. **Closed-shell 3-centre relay** · Break O17–C18 · C18–O19 1→2 · O17 charge 0→-1 · O19 charge -1→0

</details>
