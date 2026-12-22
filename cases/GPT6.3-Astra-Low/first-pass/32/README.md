# 32 · Alkaline hydrolysis of nylon 6,6

[All cases](../README.md)  ·  [Operation record](record.json)  ·  [← 31](../31/README.md)  ·  [33 →](../33/README.md)

**Answered** · declared target matched · 7 requests

## Original question

Nylon 6,6 is immersed in aqueous sodium hydroxide. Propose a plausible elementary pathway by which hydroxide cleaves a backbone amide bond and forms a carboxylate chain end and an amine chain end. Both chain ends must be present at the end.

## Retained pathway

![Retained events in sequence](path.svg)

Brackets with ‡ show proposed bond changes. Electronic labels describe the proposed states.

## First answer

Nylon 6,6 can undergo **alkaline hydrolysis through a nucleophilic acyl substitution mechanism**, resulting in backbone chain scission. A plausible pathway involves two elementary steps, with water assisting proton transfer during cleavage.

## Overall reaction

$$
\boxed{
\mathrm{R{-}C(=O){-}NH{-}R' + OH^-
\longrightarrow
R{-}COO^- + H_2N{-}R'}
}
$$

Here, $`R`$ and $`R'`$ represent the remaining portions of the nylon 6,6 backbone.

## Step 1 — Nucleophilic addition of hydroxide

Hydroxide attacks the electrophilic carbonyl carbon of a backbone amide bond. The carbonyl π electrons move onto the oxygen, producing a tetrahedral oxyanion intermediate.

$$
\mathrm{
R{-}C(=O){-}NH{-}R' + OH^-
\longrightarrow
R{-}C(O^-)(OH){-}NH{-}R'
}
$$

**Electron movement:**
- A lone pair on hydroxide oxygen attacks the carbonyl carbon.
- The C=O π bond shifts onto the original carbonyl oxygen.

The resulting negatively charged intermediate is stabilized by aqueous solvation.

## Step 2 — Water-assisted proton transfer and C–N cleavage

A water molecule acts as a proton shuttle during collapse of the tetrahedral intermediate.

$$
\mathrm{
R{-}C(O^-)(OH){-}NH{-}R' + H_2O
\longrightarrow
R{-}COO^- + H_2N{-}R' + H_2O
}
$$

In the proposed concerted six-centre transition state:

- Water accepts a proton from the intermediate's hydroxyl group.
- Water simultaneously donates a proton to the amide nitrogen.
- The carbonyl double bond reforms.
- The backbone C–N bond breaks, with its bonding electron pair moving onto nitrogen.

This proton relay allows the nitrogen-containing fragment to depart as a **neutral amine**, avoiding the formation of a strongly basic amine anion.

## Final nylon 6,6 chain fragments

The original backbone segment is:

$$
\mathrm{
{\cdots}{-}NH{-}(CH_2)_6{-}NH{-}C(=O){-}(CH_2)_4{-}C(=O){-}{\cdots}
}
$$

After hydrolysis, the two fragments are:

**Amine-terminated chain:**

$$
\boxed{\mathrm{{\cdots}{-}NH{-}(CH_2)_6{-}NH_2}}
$$

**Carboxylate-terminated chain:**

$$
\boxed{\mathrm{^-OOC{-}(CH_2)_4{-}C(=O){-}{\cdots}}}
$$

Sodium remains a counterion to the carboxylate.

## Mechanism verification

The proposed pathway was structurally verified in two elementary steps.

| Requirement | Result |
|---|---|
| Hydroxide addition to amide carbonyl | Verified |
| Backbone amide C–N bond cleavage | Verified |
| Carboxylate chain end (–COO⁻) | Verified |
| Neutral amine chain end (–NH₂) | Verified |
| Both chain ends simultaneously present | Verified |
| Atom and charge conservation | Verified |
| Water regenerated | Verified |

**Net result:** One hydroxide ion is consumed per backbone amide bond cleaved, producing two shorter polymer chains and reducing the polymer's number-average molecular weight.

The structural verification establishes consistent bond changes and electron bookkeeping. The precise activation barrier and concerted nature of the water-assisted cleavage remain mechanistic hypotheses rather than kinetically established results.

<details>
<summary>Starting pool, declared endpoint and event ledger</summary>

### Starting pool

Submitted SMILES · `*NCCCCCCNC(=O)CCCCC(=O)*.[Na+].[OH-].O`

Mapped structures in the initial material pool

`*[N:1]([CH2:2][CH2:3][CH2:4][CH2:5][CH2:6][CH2:7][N:8]([C:9](=[O:10])[CH2:11][CH2:12][CH2:13][CH2:14][C:15](*)=[O:16])[H:21])[H:20]`

`[Na+:17]`

`[O-:18][H:22]`

`[O:19]([H:23])[H:24]`

### Modelling assumptions

One water represents the solvent and sodium is a spectator ion.

### Declared endpoint

- cleaved · `[C:1](=O)-[NH:2]`
- chain · `[CH2]C(=O)[O-]`
- chain · `[CH2][NH2+0]`

### Event ledger

1. **Closed-shell 3-centre relay** · C9–O10 2→1 · Form C9–O18 · O10 charge 0→-1 · O18 charge -1→0
2. **6-centre cyclic concerted** · Break N8–C9 · Form N8–H23 · C9–O18 1→2 · Break O18–H22 · Form O19–H22 · Break O19–H23

</details>
