# 24 · Glycosidic bond hydrolysis in cellulose

[All cases](../README.md)  ·  [Operation record](record.json)  ·  [← 23](../23/README.md)  ·  [25 →](../25/README.md)

**Answered** · declared target matched · 12 requests

## Original question

A cellulose chain composed of β-1,4-linked glucopyranosyl units, each bearing hydroxyl groups at C2, C3 and C6, is in contact with aqueous acid. Propose a plausible elementary pathway by which a backbone β-1,4-glycosidic bond is cleaved and forms a new hemiacetal (reducing) chain end and a new hydroxyl chain end.

## Retained pathway

![Retained events in sequence](path.svg)

Brackets with ‡ show proposed bond changes. Electronic labels describe the proposed states.

## First answer

A plausible pathway is **acid-catalyzed hydrolysis of the β-1,4-glycosidic linkage through an oxocarbenium-like intermediate**. This causes cellulose backbone scission while preserving the glucopyranose rings.

## 1. Overall reaction

Let $`A`$ and $`B`$ represent the two cellulose chain segments on either side of the glycosidic linkage.

$$
\underbrace{\mathrm{A{-}C1{-}O{-}C4{-}B}}_{\text{β-1,4-glycosidic linkage}}
+\mathrm{H_2O}
\xrightarrow{\mathrm{H^+}}
\underbrace{\mathrm{A{-}C1{-}OH}}_{\text{Reducing end}}
+
\underbrace{\mathrm{HO{-}C4{-}B}}_{\text{Non-reducing end}}
$$

Here, C1 is the anomeric carbon of one glucopyranosyl residue, and C4 belongs to the adjacent residue. The ring oxygens are omitted from this simplified notation.

## 2. Elementary reaction mechanism

### Step 1 — Protonation of the glycosidic oxygen

The bridging glycosidic oxygen accepts a proton from hydronium.

$$
\mathrm{A{-}C1{-}O{-}C4{-}B+H_3O^+}
\rightleftharpoons
\mathrm{A{-}C1{-}O^{+}(H){-}C4{-}B+H_2O}
$$

Protonation converts the glycosidic oxygen into a better leaving group and facilitates heterolytic cleavage of the anomeric C1–O bond.

### Step 2 — Glycosidic bond cleavage and oxocarbenium formation

The bond between the anomeric C1 and the protonated glycosidic oxygen breaks heterolytically. Its bonding electron pair moves onto the departing oxygen.

Simultaneously, a lone pair on the neighboring pyranose ring oxygen stabilizes the developing positive charge at C1.

$$
\mathrm{A{-}C1{-}O^{+}(H){-}C4{-}B}
\longrightarrow
\mathrm{[A{-}C1]^+ + HO{-}C4{-}B}
$$

The glycosyl oxocarbenium ion is resonance-stabilized:

$$
\mathrm{O_{ring}{-}C1^+
\;\leftrightarrow\;
O_{ring}^{+}{=}C1}
$$

**This is the backbone chain-scission step.** It produces:

- A glycosyl oxocarbenium-like chain end.
- A neutral **C4–OH chain end** on the departing cellulose fragment.

### Step 3 — Nucleophilic attack by water

A water molecule attacks the electrophilic anomeric carbon of the oxocarbenium species.

$$
\mathrm{[A{-}C1]^+ + H_2O}
\longrightarrow
\mathrm{A{-}C1{-}OH_2^+}
$$

The ring oxygen returns to its neutral, single-bonded state, and a protonated cyclic hemiacetal is formed.

### Step 4 — Deprotonation and acid regeneration

Another water molecule accepts a proton from the newly attached $`\mathrm{-OH_2^+}`$ group.

$$
\mathrm{A{-}C1{-}OH_2^+ + H_2O}
\longrightarrow
\mathrm{A{-}C1{-}OH + H_3O^+}
$$

This produces the neutral **hemiacetal reducing end** and regenerates the acid catalyst.

## 3. Resulting chain ends

| Feature | Reducing chain end | Non-reducing chain end |
|---|---|---|
| Position | C1 | C4 |
| New functionality | Cyclic hemiacetal | Secondary alcohol |
| Hydroxyl oxygen origin | Attacking water | Original glycosidic oxygen |
| Reducing character | Yes | No |

The newly formed hemiacetal can subsequently undergo ring–chain equilibration to an open-chain aldehyde and mutarotation between α and β anomers.

The original hydroxyl groups at C2, C3 and C6 remain unchanged in this pathway.

## 4. Mechanism verification

The four elementary steps were structurally verified using two adjacent cellulose repeat units in aqueous acid.

| Elementary step | Verified principal atom changes |
|---|---|
| Protonation | Form O1–H17; break O12–H17 |
| Chain scission | Break O1–C2; increase C2–O3 bond order from 1 to 2 |
| Water addition | Form C2–O13; decrease C2–O3 bond order from 2 to 1 |
| Deprotonation | Break O13–H20; form O12–H20 |

*These are atom-map identifiers, not carbohydrate positional numbers. In particular, mapped atom C2 corresponds to the carbohydrate anomeric C1.*

All three requested structural outcomes were confirmed:

- ✓ Cleavage of the backbone glycosidic bond.
- ✓ Formation of a new hemiacetal reducing chain end.
- ✓ Formation of a new hydroxyl chain end.

The pathway conserves atoms and charge, consumes one water molecule overall, and regenerates hydronium. Its structural verification does not establish activation barriers or whether the oxocarbenium persists as a discrete intermediate rather than a short-lived configuration during water-assisted cleavage.

**Net consequence:** Each hydrolytic cleavage converts one cellulose chain into two shorter chains, increasing the number of reducing ends and decreasing the degree of polymerization.

<details>
<summary>Starting pool, declared endpoint and event ledger</summary>

### Starting pool

Submitted SMILES · `*O[C@@H]1O[C@H](CO)[C@@H](*)[C@H](O)[C@H]1O.[OH3+].O`

Mapped structures in the initial material pool

`*[O:1][C@@H:2]1[O:3][C@H:4]([CH2:5][O:6][H:14])[C@@H:7](*)[C@H:8]([O:9][H:15])[C@H:10]1[O:11][H:16]`

`[O+:12]([H:17])([H:18])[H:19]`

`[O:13]([H:20])[H:21]`

### Modelling assumptions

Use D-glucose residues and represent aqueous acid by hydronium and water, omitting spectator counterions.

### Declared endpoint

- cleaved · `[O;R]-[CH:1]-[O:2]-[CH;R]`
- chain · `[O;R]-[CH;R]-[OH;+0]`
- chain · `[O;R]-[CH;R](-[CH2]-O)-[CH;R]-[OH;+0]`

### Event ledger

1. **Closed-shell 3-centre relay** · Form O1–H17 · Break O12–H17 · O1 charge 0→1 · O12 charge 1→0
2. **Closed-shell 3-centre relay** · Break O1–C2 · C2–O3 1→2 · O1 charge 1→0 · O3 charge 0→1
3. **Closed-shell 3-centre relay** · C2–O3 2→1 · Form C2–O13 · O3 charge 1→0 · O13 charge 0→1
4. **Closed-shell 3-centre relay** · Form O12–H20 · Break O13–H20 · O12 charge 0→1 · O13 charge 1→0

</details>
