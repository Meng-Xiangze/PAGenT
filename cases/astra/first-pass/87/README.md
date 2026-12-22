# 87 · Hydroperoxide reduction by triphenyl phosphite

[All cases](../README.md)  ·  [Operation record](record.json)  ·  [← 86](../86/README.md)  ·  [88 →](../88/README.md)

**Answered** · declared target matched · 7 requests

## Original question

A polyethylene chain bears a secondary hydroperoxide group, –CH2–CH(OOH)–CH2–, and triphenyl phosphite is present in unlimited supply, in the dark, without oxygen. Propose a plausible elementary pathway by which the chain hydroperoxide is converted to an alcohol group, –CH2–CH(OH)–CH2–, and triphenyl phosphite is converted to triphenyl phosphate.

## Retained pathway

![Retained events in sequence](path.svg)

Brackets with ‡ show proposed bond changes. Electronic labels describe the proposed states.

## First answer

A plausible pathway is **non-radical, two-electron reduction of the hydroperoxide by triphenyl phosphite**, involving oxygen-atom transfer from the hydroperoxide to phosphorus.

## Overall reaction

$$
\begin{aligned}
&\mathrm{-CH_2-CH(OOH)-CH_2-}
+\mathrm{P(OPh)_3}\\
&\qquad\longrightarrow
\mathrm{-CH_2-CH(OH)-CH_2-}
+\mathrm{O=P(OPh)_3}
\end{aligned}
$$

where $`\mathrm{Ph=C_6H_5}`$.

## Proposed elementary mechanism

For simplicity, denote the polymer-bound hydroperoxide as $`\mathrm{R-O_a-O_b-H}`$, where $`O_a`$ is directly attached to the polyethylene backbone and $`O_b`$ is the terminal oxygen.

### Step 1 — Nucleophilic attack and heterolytic O–O cleavage

The phosphorus(III) lone pair attacks the terminal hydroperoxide oxygen $`O_b`$, accompanied by heterolytic cleavage of the peroxide bond.

$$
\mathrm{R-O_a-O_b-H + P(OPh)_3}
\longrightarrow
\mathrm{R-O_a^- + [HO_b-P^+(OPh)_3]}
$$

**Electron movement:**
- The phosphorus lone pair forms a bond with $`O_b`$.
- The $`O_a-O_b`$ bonding electron pair moves onto $`O_a`$.

This produces a polymer-bound alkoxide and a hydroxyphosphonium ion, plausibly as a tight contact ion pair in the nonpolar polyethylene environment.

### Step 2 — Proton transfer and phosphate formation

The polymer-bound alkoxide abstracts the proton from the hydroxyphosphonium ion.

$$
\mathrm{R-O_a^- + [HO_b-P^+(OPh)_3]}
\longrightarrow
\mathrm{R-O_a-H + O_b=P(OPh)_3}
$$

The resulting phosphate is represented in its conventional neutral $`\mathrm{P=O}`$ Lewis structure.

## Atom tracking

| Atom | Initial location | Final location |
|---|---|---|
| $`O_a`$ (O3) | Backbone-bound peroxide oxygen | Alcohol oxygen |
| $`O_b`$ (O4) | Terminal peroxide oxygen | Phosphate phosphoryl oxygen |
| H (H28) | Hydroperoxide hydrogen | Alcohol hydrogen |
| P (P6) | Triphenyl phosphite, P(III) | Triphenyl phosphate, P(V) |

## Why this pathway is plausible

- Formation of a strong phosphorus–oxygen bond provides a thermodynamic driving force.
- The weak peroxide O–O bond is cleaved **heterolytically**, avoiding the generation of alkoxyl and hydroxyl radicals.
- No light, molecular oxygen, or external hydrogen donor is required.
- The polyethylene carbon backbone remains intact.
- One molecule of triphenyl phosphite is consumed per hydroperoxide group reduced.

This is the basis of the action of phosphites as **secondary antioxidants (hydroperoxide decomposers)** in polymer stabilization.

**Verification:** Both elementary steps passed the structural and electron-bookkeeping checks, and both requested products were confirmed. The existence of a distinct contact-ion-pair intermediate has not been established energetically; oxygen transfer and proton transfer could be strongly coupled in the nonpolar polymer matrix.

<details>
<summary>Starting pool, declared endpoint and event ledger</summary>

### Starting pool

Submitted SMILES · `*CC(OO)C*.P(Oc1ccccc1)(Oc1ccccc1)Oc1ccccc1`

Mapped structures in the initial material pool

`*[CH2:1][CH:2]([O:3][O:4][H:28])[CH2:5]*`

`[P:6]([O:7][c:8]1[cH:9][cH:10][cH:11][cH:12][cH:13]1)([O:14][c:15]1[cH:16][cH:17][cH:18][cH:19][cH:20]1)[O:21][c:22]1[cH:23][cH:24][cH:25][cH:26][cH:27]1`

### Modelling assumptions

The hydroperoxide is an isolated modification.

Triphenyl phosphite is unlimited; conditions are dark and oxygen-free.

### Declared endpoint

- chain · `[CH2][CH]([OH])[CH2]`
- free · `O=P(Oc1ccccc1)(Oc1ccccc1)Oc1ccccc1`

### Event ledger

1. **Closed-shell 3-centre relay** · Break O3–O4 · Form O4–P6 · O3 charge 0→-1 · P6 charge 0→1
2. **Closed-shell 3-centre relay** · Form O3–H28 · O4–P6 1→2 · Break O4–H28 · O3 charge -1→0 · P6 charge 1→0

</details>
