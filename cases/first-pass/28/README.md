# 28 · Lactate release from PLA in base

[All cases](../README.md)  ·  [Operation record](record.json)  ·  [← 27](../27/README.md)  ·  [29 →](../29/README.md)

**Answered** · declared target matched · 18 requests

## Original question

Consider poly(lactic acid) (PLA) undergoing hydrolysis in alkaline aqueous solution. Propose a plausible sequence of elementary reactions that releases free lactate.

## Retained pathway

![Retained events in sequence](path.svg)

Brackets with ‡ show proposed bond changes. Electronic labels describe the proposed states.

## First answer

## Plausible alkaline-hydrolysis sequence

In alkaline water, PLA hydrolysis can occur by sequential base-promoted acyl substitutions at the ester carbonyls: hydroxide adds to a carbonyl carbon to give a tetrahedral alkoxide, which collapses to cleave the acyl–O bond; a proton transfer then converts the alkoxide to an alcohol and the carboxylic acid to carboxylate. Repeating this for the two ester bonds flanking one lactic-acid repeat unit releases lactate.

For the repeat unit `–O1–C2H(CH3)–C4(=O5)–O13–`, I verified the following six elementary steps on the numbered pool (water medium; two **OH⁻** equivalents, the second added as an allowed supply of the already-present reagent):

1. **Hydroxide attack on C19=O20**\
   O7⁻ adds to carbonyl C19; C19–O20 changes from double to single. O7 becomes neutral and O20 becomes the tetrahedral alkoxide.\
   Step 1: `O7–C19` formed; `C19–O20` 2→1.

2. **Collapse and cleavage of C19–O1**\
   O20 reforms C19=O20 and the chain alkoxide O1 is expelled, breaking the ester bond C19–O1.\
   Step 2: `C19–O20` 1→2; `O1–C19` broken; O1 becomes anionic.

3. **Proton transfer to O1⁻**\
   The carboxylic acid O7–H10 transfers H10 to the expelled alkoxide O1, giving a carboxylate on the left fragment and a neutral alcohol at O1 on the lactate-containing fragment.\
   Step 3: `O1–H10` formed; `O7–H10` broken.

4. **Second hydroxide attack on C4=O5**\
   A second OH⁻ (O21) adds to carbonyl C4; C4–O5 becomes single, giving the second tetrahedral alkoxide.\
   Step 4: `O21–C4` formed; `C4–O5` 2→1.

5. **Collapse and cleavage of C4–O13**\
   C4=O5 reforms and O13⁻ is expelled, breaking the remaining ester bond C4–O13. This detaches the middle lactic-acid unit from the polymer.\
   Step 5: `C4–O5` 1→2; `C4–O13` broken.

6. **Proton transfer to O13⁻**\
   The carboxylic acid O21–H22 transfers H22 to O13⁻, producing the lactate carboxylate O21⁻ and a neutral alcohol terminus on the remaining chain.\
   Step 6: `O13–H22` formed; `O21–H22` broken.

## Verified outcome and scope

- Confirmed endpoint: **free lactate**, `CC(O)C(=O)[O−]`, matched as newly present once, from atoms 1,2,3,4,5,21.
- Required ester cleavage matched at the C19–O1 bond in step 2; the second ester cleavage C4–O13 occurs in step 5.
- All six steps feed the product path; no unlinked cleavages or photon steps were reported.
- Operation counts: 6 accepted chemical steps, 2 chain expansions, 1 supply addition, **0 withdrawals**, **0 rejected step checks**.
- The check establishes atom connectivity, charge/electron bookkeeping, and the declared product motif. It does **not** establish activation barriers or prove that this is the unique mechanism. Alternative orderings, water-assisted proton relays, or general-base pathways were not excluded by the engine.

<details>
<summary>Starting pool, declared endpoint and event ledger</summary>

### Starting pool

Submitted SMILES · `[*:1][O:1][CH:2]([CH3:3])[C:4](=[O:5])[*:2].O.[OH-]`

Mapped structures in the initial material pool

`*[O:1][CH:2]([CH3:3])[C:4](*)=[O:5]`

`[O:6]([H:8])[H:9]`

`[O-:7][H:10]`

### Modelling assumptions

PLA is represented as a regular linear polyester repeat [-O-CH(CH3)-C(=O)-] with unspecified tacticity/stereochemistry.

Alkalinity is represented by hydroxide anion in water; the spectator cation is omitted.

Water is included as the aqueous medium.

Free lactate is taken as the deprotonated lactate anion because the medium is alkaline.

The proposed elementary steps are mechanistic proposals, not a claim about a unique pathway.

### Declared endpoint

- cleaved · `[C:1](=[O])-[O:2]`
- free · `CC(O)C(=O)[O-]`

### Event ledger

1. **Closed-shell 3-centre relay** · Form O7–C19 · C19–O20 2→1 · O7 charge -1→0 · O20 charge 0→-1
2. **Closed-shell 3-centre relay** · Break O1–C19 · C19–O20 1→2 · O1 charge 0→-1 · O20 charge -1→0
3. **Closed-shell 3-centre relay** · Form O1–H10 · Break O7–H10 · O1 charge -1→0 · O7 charge 0→-1
4. **Closed-shell 3-centre relay** · C4–O5 2→1 · Form C4–O21 · O5 charge 0→-1 · O21 charge -1→0
5. **Closed-shell 3-centre relay** · C4–O5 1→2 · Break C4–O13 · O5 charge -1→0 · O13 charge 0→-1
6. **Closed-shell 3-centre relay** · Form O13–H22 · Break O21–H22 · O13 charge -1→0 · O21 charge 0→-1

</details>
