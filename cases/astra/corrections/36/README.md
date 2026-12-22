# 36 · Cellulose acetate deacetylation promoted by acetic acid

[All corrections](../README.md) · [First answer](../../first-pass/36/README.md)

## Original question

A cellulose acetate film is stored in moist air. Acetic acid has already formed. Propose a plausible elementary pathway by which that acetic acid leads to cleavage of another acetate side group, releasing a free acetic acid molecule and leaving a hydroxyl group on the chain.

## First answer · Partial

The acetic acid relay accounts for water addition and ester cleavage. The submitted cellulose acetate repeat has the mirror configuration of the D-glucose scaffold at all five ring stereocenters. Correcting the scaffold preserves the proposed deacetylation chemistry.

`*O[C@@H]1[C@@H](OC(C)=O)[C@H](OC(C)=O)[C@@H](*)[C@H](COC(C)=O)O1.CC(=O)O.O.O=O`

## Correction 1

**Pass** · 12 model responses · [Operation record](r1.json)

**Feedback**

> Please check whether the stereochemistry of the starting structure you actually submitted matches the polymer named in the question.

**Assessment**

Astra identified the mirror configuration and corrected all five ring stereocenters in the submitted repeat. The retained pathway uses the corrected substrate and two acetic acid proton relays to hydrolyze the C6 acetate, leaving a chain hydroxyl and one additional molecule of acetic acid.

**Retained starting structure**

`*O[C@H]1[C@H](OC(C)=O)[C@@H](OC(C)=O)[C@H](*)[C@@H](COC(C)=O)O1.CC(=O)O.O.O=O`

**Stereochemistry at C1–C5 after capping and deacetylation**

| Structure | C1 | C2 | C3 | C4 | C5 |
| --- | --- | --- | --- | --- | --- |
| Reference | R | R | S | S | R |
| First answer | S | S | R | R | S |
| Revision | R | R | S | S | R |

**Retained pathway**

![Retained reaction steps](r1.svg)

### Revised answer

## Revised mechanism: autocatalytic hydrolysis of cellulose acetate

### 1. Correction of the starting stereochemistry

I checked the actual SMILES submitted in the original calculation, rather than relying on the material name. **The original structure had all five glucopyranose stereocentres inverted.** It represented the enantiomeric configuration rather than the β-D-glucopyranose configuration required for cellulose acetate.

The originally submitted polymer fragment was:

```smiles
*O[C@@H]1[C@@H](OC(C)=O)[C@H](OC(C)=O)[C@@H](*)[C@H](COC(C)=O)O1
```

The corrected polymer fragment used in the revised pathway is:

```smiles
*O[C@H]1[C@H](OC(C)=O)[C@@H](OC(C)=O)[C@H](*)[C@@H](COC(C)=O)O1
```

Here, `*` denotes continuation of the polymer chain.

The corrected structure represents a locally fully acetylated **β-(1→4)-linked D-glucopyranosyl residue**, with the appropriate stereochemistry for cellulose acetate.

| Structural feature | Corrected model |
|---|---|
| Sugar configuration | D-glucopyranose |
| Anomeric configuration | β |
| Glycosidic linkage | (1→4) |
| Acetylation positions | C2, C3 and C6 |
| Selected hydrolysis site | C6 acetate |
| Repeat-unit molecular formula | C₁₂H₁₆O₈ |

A fully acetylated local residue is used as a representative reaction site; the entire film need not be fully acetylated.

I reran the elementary pathway with this corrected starting structure, retaining the original moist-air conditions and pre-existing acetic acid.

---

## 2. Overall reaction

The proposed degradation mechanism is **acetic-acid-catalysed ester hydrolysis**.

Let `Cell` denote the remainder of the correctly configured cellulose residue.

$$
\boxed{
\mathrm{Cell{-}CH_2{-}O{-}C(=O)CH_3 + H_2O
\xrightarrow{CH_3COOH}
Cell{-}CH_2OH + CH_3COOH}
}
$$

The existing acetic acid functions as a proton-transfer catalyst. Water absorbed from the moist atmosphere supplies the nucleophile.

Accounting explicitly for the catalyst:

$$
\begin{aligned}
&\mathrm{Cell{-}CH_2OCOCH_3 + H_2O + CH_3COOH}\\
&\qquad\longrightarrow
\mathrm{Cell{-}CH_2OH + 2CH_3COOH}
\end{aligned}
$$

Thus, one additional free acetic acid molecule is produced.

## 3. Elementary reaction pathway

### Step 1 — Acetic-acid-assisted addition of water

An absorbed water molecule and a pre-existing acetic acid molecule form a hydrogen-bonded arrangement around the acetate ester.

Four coupled changes occur:

1. The water oxygen attacks the electrophilic acetate carbonyl carbon.
2. The carbonyl π bond opens.
3. Acetic acid transfers its hydroxyl proton to the carbonyl oxygen.
4. The acid simultaneously accepts a proton from the attacking water.

The proposed six-centred proton relay produces a neutral tetrahedral intermediate.

$$
\mathrm{
Cell{-}CH_2{-}O{-}C(=O)CH_3
+ H_2O
\xrightarrow{CH_3COOH}
Cell{-}CH_2{-}O{-}C(OH)_2CH_3
}
$$

**Tetrahedral intermediate:**

```text
                     OH
                      |
Cell–CH₂–O────────────C–CH₃
                      |
                     OH
```

This mechanism avoids requiring the weak acetic acid to generate a persistent, fully protonated ester and a separated acetate anion within the polymer film.

**Verified atom-level changes:**

| Bond | Change |
|---|---|
| C17=O19 | Double → single |
| C17–O25 | Formed |
| O19–H28 | Formed |
| O24–H28 | Broken |
| O24–H29 | Formed |
| O25–H29 | Broken |

O25 originates from water, while O24 is the hydroxyl oxygen of the pre-existing acetic acid.

### Step 2 — Collapse of the tetrahedral intermediate and ester cleavage

Following hydrogen-bond reorientation, the acetic acid molecule facilitates a second proton relay.

1. Acetic acid donates a proton to the cellulose-bound ester oxygen.
2. The original carbonyl oxygen transfers its proton back to the catalyst.
3. The carbonyl double bond reforms.
4. The acyl–oxygen bond breaks, releasing a new acetic acid molecule and restoring the cellulose hydroxyl group.

$$
\mathrm{
Cell{-}CH_2{-}O{-}C(OH)_2CH_3
\xrightarrow{CH_3COOH}
Cell{-}CH_2OH + CH_3COOH
}
$$

**Verified atom-level changes:**

| Bond | Change |
|---|---|
| O16–C17 | Broken |
| O16–H29 | Formed |
| C17–O19 | Single → double |
| O19–H28 | Broken |
| O24–H28 | Formed |
| O24–H29 | Broken |

The proton relay allows the cellulose fragment to depart as a neutral alcohol rather than as an unfavorable free alkoxide.

The original acetic acid molecule is regenerated, including its original hydroxyl proton.

---

## 4. Corrected polymer product

The resulting locally deacetylated cellulose fragment is:

```smiles
*O[C@H]1[C@H](OC(C)=O)[C@@H](OC(C)=O)[C@H](*)[C@@H](CO)O1
```

The structural transformation is specifically:

$$
\boxed{
\mathrm{-CH_2-O-C(=O)CH_3
\longrightarrow
-CH_2-OH}
}
$$

The C2 and C3 acetate groups remain intact. All five glucopyranose stereocentres retain their corrected configurations, and the β-(1→4) glycosidic backbone is preserved.

## 5. Pathway verification

The revised pathway was executed and its structural endpoint confirmed using the corrected starting structure.

| Requirement | Result |
|---|---|
| Corrected β-D-glucopyranosyl starting configuration | Used |
| Pre-existing acetic acid participates in catalysis | Confirmed |
| Acetate side-group cleavage | Confirmed |
| Acyl–oxygen bond O16–C17 broken | Confirmed |
| New chain hydroxyl group C15–O16–H29 | Confirmed |
| Free acetic acid molecules | 1 → 2 |
| Net acetic acid production | +1 molecule |
| Original acetic acid regenerated | Confirmed |
| Water consumed | 1 molecule |
| Molecular oxygen | Unchanged |
| Polymer stereocentres | Preserved |
| Atom and charge balance | Confirmed |
| Accepted elementary steps | 2 |

Both elementary steps are connected to the requested products.

## 6. Autocatalytic degradation and vinegar syndrome

The significance of this mechanism is that acetic acid is both a catalyst and a net product of cellulose acetate hydrolysis.

$$
\boxed{
\begin{gathered}
\text{Accumulation of acetic acid}\\
\downarrow\\
\text{Increased acid-catalysed deacetylation}\\
\downarrow\\
\text{Release of additional acetic acid}\\
\downarrow\\
\text{Further acceleration of degradation}
\end{gathered}
}
$$

This positive feedback contributes to **vinegar syndrome**, particularly in humid storage environments where released acetic acid accumulates within or around the film.

The corrected pathway is structurally and stoichiometrically consistent with the requested transformation. The two six-centred proton relays constitute a plausible elementary mechanism, although their activation barriers, accessibility within the solid film and kinetic preference over alternative solvent-assisted pathways have not been established.
