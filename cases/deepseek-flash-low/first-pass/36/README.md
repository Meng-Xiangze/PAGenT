# 36 · Cellulose acetate deacetylation promoted by acetic acid

[All cases](../README.md)  ·  [Operation record](record.json)  ·  [← 35](../35/README.md)  ·  [37 →](../37/README.md)

**Answered** · declared target matched · 13 requests

## Original question

A cellulose acetate film is stored in moist air. Acetic acid has already formed. Propose a plausible elementary pathway by which that acetic acid leads to cleavage of another acetate side group, releasing a free acetic acid molecule and leaving a hydroxyl group on the chain.

## Retained pathway

![Retained events in sequence](path.svg)

Brackets with ‡ show proposed bond changes. Electronic labels describe the proposed states.

## First answer

A plausible acid-catalyzed hydrolysis pathway is verified in the pool. It uses the preformed acetic acid as a proton shuttle, consumes one water molecule, cleaves the acetate side group, and regenerates/liberates acetic acid while leaving a hydroxyl on the cellulose chain.

### Elementary steps

Using the pool numbering: the ester side group is\
$$
\mathrm{C3{-}O4{-}C5(=O6){-}C7}
$$
with C5–O4 as the scissile acyl–oxygen bond. The preformed acetic acid is C17–C18(=O19)–O20–H26, and water is O21.

1. **Proton transfer to water.**\
   Acetic acid O20–H26 transfers H26 to water O21, giving acetate O20⁻ and hydronium O21–H26⁺.\
   *Verified change:* O20–H26 breaks, O21–H26 forms; O20 becomes −1 and O21 becomes +1.

2. **Carbonyl activation.**\
   Hydronium transfers H26 to the ester carbonyl oxygen O6. This gives a protonated carbonyl at O6 and regenerates water O21.\
   *Verified change:* O21–H26 breaks, O6–H26 forms; O6 becomes +1.

3. **Water attack on the activated carbonyl.**\
   Water O21 attacks acyl carbon C5. The C5=O6 π bond is reduced to a C5–O6 single bond, and a new C5–O21 bond is formed. This gives a tetrahedral oxonium intermediate.\
   *Verified change:* C5–O6 2→1, C5–O21 0→1; O21 becomes +1 and O6 becomes neutral.

4. **Neutralization of the tetrahedral intermediate.**\
   Acetate O20⁻ removes a proton from O21. This gives the neutral tetrahedral intermediate and regenerates acetic acid.\
   *Verified change:* O21–H27 breaks, O20–H27 forms; O20 returns to neutral and O21 returns to neutral.

5. **Collapse and leaving-group protonation.**\
   The tetrahedral intermediate collapses in a concerted four-centre step: O6–H26 protonates the leaving ester oxygen O4 while C5–O4 breaks and C5=O6 reforms.\
   *Verified change:* C5–O4 1→0; O4–H26 0→1; C5–O6 1→2; O6–H26 1→0.\
   This leaves O4–H on the polymer and releases C5(=O6)–O21H–C7, i.e. a free acetic acid molecule.

### Endpoint verification

`confirm_path` succeeded with path ID `f7f2a64f9289`:

- **Cleavage:** `[CH3:7][C:5](=[O:6])[O:4]` matched, with bond O4–C5 broken in step 5.
- **Chain hydroxyl:** `[O&H1]-C` matched at atoms O4–C3.
- **Free acetic acid:** `CC(=O)O` matched; the pool contains two acetic acid molecules after the pathway, one being the regenerated catalyst and one being the hydrolysis product.
- The triplet O₂ molecule remains an unchanged spectator.

The operation record is: **5 accepted elementary steps, 0 chain expansions, 0 supplements, 0 withdrawals, and 0 rejected step checks**.

### Scope and caveats

The engine verified connectivity, atom and charge balance, electron bookkeeping, and that the breaking bond and new hydroxyl feed the requested products. It does **not** establish a reaction barrier or prove kinetic feasibility. In particular, the final four-centre proton-transfer/collapse step is a tight cyclic transition state; in a moist film, a water- or acetic-acid-assisted six-centre relay could plausibly lower the barrier, but that alternative was not executed here. No DFT barrier calculation or saddle-point optimization was run, and the possible intervention of triplet O₂ in other steps is not addressed by this pathway.

<details>
<summary>Starting pool, declared endpoint and event ledger</summary>

### Starting pool

Submitted SMILES · `[*:1][CH:2]1[CH:3]([O:4][C:5](=[O:6])[CH3:7])[CH:8]([OH:9])[CH:10]([O:11][*:12])[CH:13]([CH2:14][OH:15])[O:16]1.[CH3:17][C:18](=[O:19])[OH:20].[OH2:21].[O:22]=[O:23]`

Mapped structures in the initial material pool

`*[CH:2]1[CH:3]([O:4][C:5](=[O:6])[CH3:7])[CH:8]([O:9][H:24])[CH:10]([O:11]*)[CH:13]([CH2:14][O:15][H:25])[O:16]1`

`[CH3:17][C:18](=[O:19])[O:20][H:26]`

`[O:21]([H:27])[H:28]`

`[O:22]=[O:23]` · X3Sigma_g-

### Modelling assumptions

Cellulose acetate is represented by a single β-D-glucopyranose residue window containing one acetate at C2, unaffected hydroxyls, and open sites at C1 and O4 for the β-1,4 backbone.

Moist air supplies water and dioxygen; dioxygen is a spectator under the proposed acid-catalyzed hydrolysis.

The preformed acetic acid is treated as the acid catalyst and is regenerated after the hydrolysis step.

The acetate ester acyl–O(chain) bond is the bond required to cleave; the ester oxygen remains on the polymer as a hydroxyl group.

### Declared endpoint

- cleaved · `[CH3:7][C:5](=[O:6])[O:4]`
- chain · `[O&H1]-C`
- free · `CC(=O)O`

### Event ledger

1. **Closed-shell 3-centre relay** · Break O20–H26 · Form O21–H26 · O20 charge 0→-1 · O21 charge 0→1
2. **Closed-shell 3-centre relay** · Form O6–H26 · Break O21–H26 · O6 charge 0→1 · O21 charge 1→0
3. **Closed-shell 3-centre relay** · C5–O6 2→1 · Form C5–O21 · O6 charge 1→0 · O21 charge 0→1
4. **Closed-shell 3-centre relay** · Form O20–H27 · Break O21–H27 · O20 charge -1→0 · O21 charge 1→0
5. **4-centre cyclic concerted** · Break O4–C5 · Form O4–H26 · C5–O6 1→2 · Break O6–H26

</details>
