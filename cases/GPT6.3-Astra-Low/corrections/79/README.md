# 79 · Hydroxyl radical attack on cellulose

[All corrections](../README.md) · [First answer](../../first-pass/79/README.md)

## Original question

A cellulose chain composed of β-1,4-linked glucopyranosyl units, each bearing hydroxyl groups at C2, C3 and C6, is exposed to hydroxyl radicals (HO•) in air. The hydroxyl radicals are in unlimited supply. Propose a plausible elementary pathway, initiated by HO•, that forms a hydroperoxide group (C–OOH) on a ring carbon of the sugar unit. The hydroperoxide must still be on the cellulose chain at the end.

## First answer · Partial

The oxidation sequence is usable, but the starting sugar differs from the specified β-D-glucopyranosyl unit at C1, C2 and C3. The discrepancy includes the anomeric configuration. Restoring those centers preserves the proposed chemistry at C5.

`OC[C@H]1O[C@H](O*)[C@@H](O)[C@H](O)[C@@H]1*.[OH].O=O`

## Correction 1

**Partial** · 11 model responses · [Operation record](r1.json)

**Feedback**

> Please check whether the stereochemistry of the starting structure you actually submitted matches the polymer named in the question.

**Assessment**

The revision inverted C4, which was correct in the first submission. C1, C2 and C3 still have the wrong configuration. The retained oxidation sequence is otherwise usable.

**Retained starting structure**

`OC[C@H]1O[C@H](O*)[C@@H](O)[C@H](O)[C@H]1*.[OH].O=O`

**Stereochemistry at C1–C5 after capping and deacetylation**

| Structure | C1 | C2 | C3 | C4 | C5 |
| --- | --- | --- | --- | --- | --- |
| Reference | R | R | S | S | R |
| First answer | S | S | R | S | R |
| Revision | S | S | R | R | R |

**Retained pathway**

![Retained reaction steps](r1.svg)

### Revised answer

Thank you for pointing this out. I checked the stereochemistry of the starting structure actually submitted in my previous answer, and **there was a stereochemical error at C4**. The earlier structure did not correctly represent cellulose. I have corrected the starting structure and rerun the three-step pathway with the original conditions and requested outcome unchanged.

## 1. Correction of the cellulose starting structure

Cellulose consists of **β-(1→4)-linked D-glucopyranosyl residues**, with hydroxyl groups at C2, C3 and C6.

### Previously submitted structure (incorrect)

```smiles
OC[C@H]1O[C@H](O*)[C@@H](O)[C@H](O)[C@@H]1*
```

### Corrected structure (cellulose)

```smiles
OC[C@H]1O[C@H](O*)[C@@H](O)[C@H](O)[C@H]1*
```

The correction is at the final stereocentre in this particular SMILES traversal:

```text
Incorrect: [C@@H]1*
Correct:   [C@H]1*
```

The two `*` symbols represent polymer continuation sites, not chemical atoms.

The previously submitted structure had the C4 configuration of a galactopyranosyl residue rather than a glucopyranosyl residue. The corrected configuration gives the appropriate stereochemistry for cellulose.

| Sugar position | Substituent | Orientation in the conventional Haworth projection |
|---|---|---|
| C1 | Glycosidic oxygen | Up (β) |
| C2 | –OH | Down |
| C3 | –OH | Up |
| C4 | Glycosidic oxygen | Down |
| C5 | –CH₂OH | Up |
| C6 | –OH | Exocyclic |

This configuration is consistent with the usual $`^{4}C_{1}`$ chair of β-D-glucopyranose, in which these non-hydrogen substituents are equatorial.

The revised pathway uses the corrected stereochemistry for both cellulose chains involved.

---

## 2. Proposed elementary reaction pathway

The proposed mechanism is **hydroxyl-radical-initiated autoxidation of cellulose**, producing a cellulose-bound hydroperoxide at C5 of a glucopyranosyl ring.

C5 is selected because it bears an abstractable hydrogen and is adjacent to the ring oxygen, which can stabilize the resulting carbon-centred radical.

Let $`\mathrm{Cell}`$ and $`\mathrm{Cell'}`$ denote two neighbouring cellulose chains.

### Step 1 — Initiation: hydrogen abstraction by HO•

A hydroxyl radical abstracts the carbon-bound hydrogen at C5, producing water and a cellulose-bound carbon-centred radical.

$$
\boxed{
\mathrm{Cell{-}C_5H+HO^\bullet
\longrightarrow Cell{-}C_5^\bullet+H_2O}
}
$$

**Local structural transformation:**

$$
\mathrm{
{-}C_4{-}CH(CH_2OH){-}O_{ring}{-}
}
$$

$$
\xrightarrow{\mathrm{HO^\bullet}}
$$

$$
\mathrm{
{-}C_4{-}C^\bullet(CH_2OH){-}O_{ring}{-}
+H_2O
}
$$

**Elementary bond changes:**

- Break the C5–H bond homolytically as part of hydrogen atom transfer.
- Form an O–H bond on the hydroxyl radical.
- Generate a carbon-centred radical at C5.

The glucopyranosyl ring remains intact.

### Step 2 — Oxygen addition: formation of a peroxyl radical

The C5-centred radical reacts with ground-state molecular oxygen from air.

$$
\boxed{
\mathrm{Cell{-}C_5^\bullet+{}^3O_2
\longrightarrow Cell{-}C_5{-}OO^\bullet}
}
$$

**Local structural transformation:**

$$
\mathrm{
{-}C_4{-}C^\bullet(CH_2OH){-}O_{ring}{-}
}
$$

$$
\xrightarrow{\mathrm{O_2}}
$$

$$
\mathrm{
{-}C_4{-}C(OO^\bullet)(CH_2OH){-}O_{ring}{-}
}
$$

**Elementary bond changes:**

- Form a new C5–O bond.
- Establish the peroxide O–O single bond.
- Leave the unpaired electron on the terminal oxygen atom.

This produces a cellulose-bound peroxyl radical. Oxygen trapping of carbon-centred radicals is a well-established elementary process in polymer autoxidation.

### Step 3 — Propagation: hydrogen abstraction by the peroxyl radical

The cellulose-bound peroxyl radical abstracts a hydrogen atom from an accessible C–H bond on a neighbouring cellulose chain. Here, the donor is the anomeric C1–H position.

$$
\boxed{
\begin{aligned}
&\mathrm{Cell{-}C_5{-}OO^\bullet
+Cell'{-}C_1H}\\
&\quad\longrightarrow
\mathrm{Cell{-}C_5{-}OOH
+Cell'{-}C_1^\bullet}
\end{aligned}
}
$$

**Elementary bond changes:**

- Break the neighbouring cellulose C1–H bond.
- Form an O–H bond on the terminal peroxyl oxygen.
- Generate a new carbon-centred radical on the hydrogen-donating cellulose chain.

The C1 position is a plausible hydrogen donor because the resulting radical is adjacent to two oxygen atoms. This step assumes that the neighbouring chains have a suitable local geometry for hydrogen atom transfer.

The desired **cellulose-bound hydroperoxide** has now formed.

---

## 3. Overall reaction

Combining the three elementary steps gives:

$$
\boxed{
\begin{aligned}
&\mathrm{Cell{-}C_5H+HO^\bullet+O_2
+Cell'{-}C_1H}\\
&\quad\longrightarrow\\
&\mathrm{Cell{-}C_5{-}OOH+H_2O
+Cell'{-}C_1^\bullet}
\end{aligned}
}
$$

The unlimited hydroxyl radical supply permits repeated initiation events. Only one hydroxyl radical is required for this particular three-step sequence.

## 4. Final cellulose hydroperoxide structure

The net local transformation on the oxidized glucopyranosyl residue is:

```text
              CH2OH                              CH2OH
                |                                  |
    — C4 — C5 — O(ring) —             — C4 — C5 — O(ring) —
                |                                  |
                H                                O—O—H

       Original cellulose                 Cellulose hydroperoxide
```

The corresponding product repeat-unit SMILES is:

```smiles
OCC1(OO)O[C@H](O*)[C@@H](O)[C@H](O)[C@H]1*
```

The configuration at the oxidized C5 centre is deliberately left unspecified because formation of the carbon-centred radical removes its original tetrahedral stereochemical designation. Oxygen addition may be facially selective, but that selectivity has not been established here. The configurations at the unaffected stereocentres are retained.

## 5. Verification of the revised pathway

The corrected pathway has been executed and its structural endpoint confirmed in three elementary steps.

| Requirement | Result |
|---|---|
| Correct β-(1→4)-D-glucopyranosyl starting structure | ✓ Corrected |
| Hydroxyl groups initially at C2, C3 and C6 | ✓ |
| Initiation by HO• | ✓ |
| Molecular oxygen supplied by air | ✓ |
| Hydroperoxide formed on a ring carbon | ✓ C5 |
| Genuine C–O–O–H connectivity | ✓ |
| Hydroperoxide remains attached to cellulose | ✓ |
| Glucopyranosyl ring retained | ✓ |
| Glycosidic linkages retained | ✓ |
| Original hydroxyl groups retained | ✓ |
| Atom and electron bookkeeping balanced | ✓ |

The confirmed hydroperoxide corresponds to the following numbered atoms in the revised reaction model:

$$
\underbrace{\mathrm{C_{(3)}}}_{\text{Sugar C5}}
-
\underbrace{\mathrm{O_{(13)}-O_{(14)}}}_{\text{Atmospheric oxygen}}
-
\underbrace{\mathrm{H_{(34)}}}_{\text{Transferred hydrogen}}
$$

**Conclusion:** The revised mechanism correctly starts from cellulose rather than its C4 epimer and produces a chain-retained C5 hydroperoxide through three elementary radical reactions: hydrogen abstraction, oxygen addition and hydrogen atom transfer. The structural endpoint is confirmed, although the relative reaction rates, stereoselectivity of oxygen addition and subsequent hydroperoxide stability under continued radical exposure remain unverified.

## Correction 2

**Pass** · 10 model responses · [Operation record](r2.json)

**Feedback**

> The revised starting structure still does not match the named polymer. Please independently check the stereochemistry of the entire sugar residue as encoded, taking account of the atom order in your SMILES.

**Assessment**

The revision identifies the SMILES traversal and correctly assigns all five ring centers. Both the initial cellulose chain and the additional hydrogen donor now have the required configuration. Hydrogen abstraction at C5, oxygen capture and hydrogen transfer produce a chain-bound hydroperoxide without opening the ring.

**Retained starting structure**

`OC[C@H]1O[C@@H](O*)[C@H](O)[C@@H](O)[C@@H]1*.[OH].O=O`

**Stereochemistry at C1–C5 after capping and deacetylation**

| Structure | C1 | C2 | C3 | C4 | C5 |
| --- | --- | --- | --- | --- | --- |
| Reference | R | R | S | S | R |
| First answer | S | S | R | S | R |
| Revision | R | R | S | S | R |

**Retained pathway**

![Retained reaction steps](r2.svg)

### Revised answer

You are correct. My previous revision changed only C4 without independently checking the other stereocentres against the actual SMILES traversal. That was insufficient, and my previous identification of the stereochemical error was incorrect.

I have now checked all five stereocentres, corrected the starting structure for both cellulose chains, and rerun the elementary reaction pathway.

## 1. Correct starting structure and stereochemistry

Cellulose is a linear **β-(1→4)-D-glucan**, consisting of β-D-glucopyranosyl residues with hydroxyl groups at C2, C3 and C6.

### Previously submitted structure (incorrect)

```smiles
OC[C@H]1O[C@H](O*)[C@@H](O)[C@H](O)[C@H]1*
```

### Corrected cellulose structure

```smiles
OC[C@H]1O[C@@H](O*)[C@H](O)[C@@H](O)[C@@H]1*
```

The complete initial structure submitted for the revised reaction pathway, including the hydroxyl radical and atmospheric oxygen, is:

```smiles
OC[C@H]1O[C@@H](O*)[C@H](O)[C@@H](O)[C@@H]1*.[OH].O=O
```

The two `*` symbols represent polymer continuation sites. Molecular oxygen is in its ground-state triplet configuration.

### Independent stereochemical check

The SMILES traverses the sugar residue in the following order:

$$
\mathrm{O_6-C6-C5-O_{ring}-C1-C2-C3-C4}
$$

The ring closes between C4 and C5.

The stereochemical markers `@` and `@@` must be interpreted relative to the order in which the neighbouring atoms are encountered, including the ring-closure bond. They do not independently mean up or down.

| Sugar carbon | Previous encoding | Correct encoding | Required Haworth orientation |
|---|---|---|---|
| C1 | `[C@H](O*)` | `[C@@H](O*)` | Glycosidic O up (β) |
| C2 | `[C@@H](O)` | `[C@H](O)` | OH down |
| C3 | `[C@H](O)` | `[C@@H](O)` | OH up |
| C4 | `[C@H]1*` | `[C@@H]1*` | Glycosidic O down |
| C5 | `[C@H]1O` | `[C@H]1O` | CH₂OH up |

In particular, C4 and C3 have the same `@@` marker in this traversal despite their oxygen substituents having opposite Haworth orientations. This is because the ring-closure bond at C4 changes the ordering of its neighbours.

The corrected structure therefore has:

- The **D-glucose configuration**.
- The **β-anomeric configuration** at C1.
- The correct relative configurations at C2, C3 and C4.
- The proper β-(1→4) glycosidic connectivity.
- The anhydroglucose repeat-unit composition $`\mathrm{C_6H_{10}O_5}`$.

These configurations are consistent with the usual $`^{4}C_1`$ chair conformation of cellulose, in which the relevant non-hydrogen substituents are equatorial.

---

## 2. Proposed elementary reaction mechanism

A plausible mechanism is **hydroxyl-radical-initiated autoxidation of cellulose**, proceeding through a carbon-centred radical and a peroxyl radical.

I select **C5 of the glucopyranosyl ring** as the oxidation site. C5 bears a hydrogen atom and is adjacent to the ring oxygen, which can stabilize the resulting carbon-centred radical.

Let $`\mathrm{Cell}`$ denote the cellulose chain undergoing oxidation and $`\mathrm{Cell'}`$ a neighbouring cellulose chain acting as a hydrogen donor.

### Step 1 — Initiation: hydrogen abstraction by HO•

The hydroxyl radical abstracts the carbon-bound hydrogen from C5.

$$
\boxed{
\mathrm{Cell{-}C_5H+HO^\bullet
\longrightarrow Cell{-}C_5^\bullet+H_2O}
}
$$

**Structural transformation:**

$$
\begin{aligned}
&\mathrm{{-}C_4{-}CH(CH_2OH){-}O_{ring}{-}
+HO^\bullet}\\
&\qquad\longrightarrow\\
&\mathrm{{-}C_4{-}C^\bullet(CH_2OH){-}O_{ring}{-}
+H_2O}
\end{aligned}
$$

**Elementary bond changes:**

- Break the C5–H bond.
- Form an O–H bond on the attacking hydroxyl radical.
- Generate a carbon-centred radical at C5.

**Cellulose radical intermediate:**

```smiles
OC[C]1O[C@@H](O*)[C@H](O)[C@@H](O)[C@@H]1*
```

The original tetrahedral configuration at C5 is no longer specified because C5 has become a three-coordinate radical centre. The configurations at C1–C4 remain unchanged.

### Step 2 — Addition of atmospheric molecular oxygen

The carbon-centred radical reacts with molecular oxygen from air, producing a cellulose-bound peroxyl radical.

$$
\boxed{
\mathrm{Cell{-}C_5^\bullet+{}^3O_2
\longrightarrow Cell{-}C_5{-}OO^\bullet}
}
$$

**Structural transformation:**

$$
\begin{aligned}
&\mathrm{{-}C_4{-}C^\bullet(CH_2OH){-}O_{ring}{-}
+O_2}\\
&\qquad\longrightarrow\\
&\mathrm{{-}C_4{-}C(OO^\bullet)(CH_2OH){-}O_{ring}{-}}
\end{aligned}
$$

**Elementary bond changes:**

- Form a new C5–O bond.
- Establish an O–O single bond.
- Leave the unpaired electron on the terminal oxygen.

**Cellulose peroxyl radical intermediate:**

```smiles
OCC1(O[O])O[C@@H](O*)[C@H](O)[C@@H](O)[C@@H]1*
```

Oxygen trapping of carbon-centred radicals is a well-established process in polymer autoxidation. This step assumes molecular oxygen can access the radical site.

### Step 3 — Propagation: hydroperoxide formation

The terminal oxygen of the peroxyl radical abstracts a hydrogen atom from an accessible C–H bond on a neighbouring cellulose chain.

For this pathway, the hydrogen donor is the anomeric C1–H position of a second, correctly configured cellulose chain.

$$
\boxed{
\begin{aligned}
&\mathrm{Cell{-}C_5{-}OO^\bullet
+Cell'{-}C_1H}\\
&\qquad\longrightarrow\\
&\mathrm{Cell{-}C_5{-}OOH
+Cell'{-}C_1^\bullet}
\end{aligned}
}
$$

**Elementary bond changes:**

- Break the C1–H bond on the neighbouring cellulose chain.
- Form an O–H bond at the terminal peroxyl oxygen.
- Generate a carbon-centred radical on the hydrogen-donating chain.

The C1–H position is a plausible hydrogen donor because the resulting radical is adjacent to two oxygen atoms. The feasibility and rate of this particular transfer depend on local chain packing and accessibility.

The desired **cellulose-bound hydroperoxide** is now formed.

---

## 3. Overall reaction

Combining the three elementary reactions gives:

$$
\boxed{
\begin{aligned}
&\mathrm{Cell{-}C_5H+HO^\bullet+O_2
+Cell'{-}C_1H}\\
&\qquad\longrightarrow\\
&\mathrm{Cell{-}C_5{-}OOH+H_2O
+Cell'{-}C_1^\bullet}
\end{aligned}
}
$$

The unlimited hydroxyl radical supply permits repeated initiation events. Only one hydroxyl radical is consumed in this particular sequence.

The remaining cellulose radical is a propagation product and does not need to be terminated to satisfy the requested outcome.

## 4. Final cellulose hydroperoxide

The corrected product repeat-unit structure is:

```smiles
OCC1(OO)O[C@@H](O*)[C@H](O)[C@@H](O)[C@@H]1*
```

The local transformation is:

```text
              CH2OH                            CH2OH
                |                                |
     — C4 — C5 — O(ring) —           — C4 — C5 — O(ring) —
                |                                |
                H                              O—O—H

       Original cellulose              Cellulose hydroperoxide
```

The stereochemistry at the newly oxidized C5 centre is deliberately unspecified. Oxygen addition to the carbon-centred radical could exhibit facial selectivity, but the pathway does not establish which face is preferred.

All unaffected stereocentres on the oxidized residue retain their corrected configurations.

## 5. Verification of the revised pathway

The reaction pathway was executed using the corrected cellulose stereochemistry for both chains. All three elementary steps were accepted, and the structural endpoint was confirmed.

| Requirement | Result |
|---|---|
| Correct β-D-glucopyranosyl stereochemistry | Corrected |
| β-(1→4) glycosidic connectivity | Retained |
| Hydroxyl groups at C2, C3 and C6 | Retained |
| Initiation by HO• | Satisfied |
| Atmospheric molecular oxygen | Used |
| Hydroperoxide on a ring carbon | C5 |
| Genuine C–O–O–H connectivity | Confirmed |
| Hydroperoxide remains attached to cellulose | Confirmed |
| Glucopyranosyl ring remains intact | Confirmed |
| Glycosidic bond cleavage | None |
| Atom and charge conservation | Confirmed |
| Number of elementary reactions | 3 |

The confirmed hydroperoxide has the following atom correspondence in the reaction model:

$$
\underbrace{\mathrm{C_{(3)}}}_{\text{Sugar C5}}
-
\underbrace{\mathrm{O_{(13)}-O_{(14)}}}_{\text{Atmospheric oxygen}}
-
\underbrace{\mathrm{H_{(34)}}}_{\text{Transferred hydrogen}}
$$

The structural verification establishes the requested connectivity and reaction bookkeeping, rather than the kinetic dominance of the pathway.

**Conclusion:** Starting from the correctly encoded β-(1→4)-D-glucopyranosyl cellulose structure, hydroxyl-radical-induced hydrogen abstraction at C5, followed by oxygen addition and hydrogen atom transfer, provides a plausible three-step pathway to a **chain-retained C5 hydroperoxide without cleavage of the sugar ring or polymer backbone**.
