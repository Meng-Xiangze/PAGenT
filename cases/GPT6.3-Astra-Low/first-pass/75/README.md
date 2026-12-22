# 75 · Hydroxyl radical attack on PVC

[All cases](../README.md)  ·  [Operation record](record.json)  ·  [← 74](../74/README.md)  ·  [76 →](../76/README.md)

**Answered** · declared target matched · 13 requests

## Original question

Poly(vinyl chloride) (PVC), repeating unit –CH2–CHCl–, is exposed to hydroxyl radicals (HO•) in air. The hydroxyl radicals are in unlimited supply. Propose a plausible elementary pathway, initiated by HO•, that forms a hydroperoxide group (C–OOH) on the PVC backbone. The hydroperoxide must still be on the polymer chain at the end.

## Retained pathway

![Retained events in sequence](path.svg)

Brackets with ‡ show proposed bond changes. Electronic labels describe the proposed states.

## First answer

A plausible pathway is **hydroxyl-radical-initiated autoxidation of PVC**, involving three elementary radical reactions: hydrogen abstraction, oxygen addition, and a second hydrogen abstraction.

### Step 1 — Initiation: Hydrogen abstraction by HO•

A hydroxyl radical abstracts a hydrogen atom from a methylene group on the PVC backbone, generating a carbon-centered macroradical and water.

$$
\mathrm{-CH_2-CHCl- + HO^\bullet
\longrightarrow
-\overset{\bullet}{CH}-CHCl- + H_2O}
$$

### Step 2 — Oxygen addition

The carbon-centered macroradical reacts with molecular oxygen from air to form a polymer-bound peroxyl radical.

$$
\mathrm{-\overset{\bullet}{CH}-CHCl- + O_2
\longrightarrow
-CH(OO^\bullet)-CHCl-}
$$

### Step 3 — Propagation: Hydroperoxide formation

The peroxyl radical abstracts a hydrogen atom from a neighboring PVC chain, forming the desired hydroperoxide and a new carbon-centered macroradical.

$$
\begin{aligned}
&\mathrm{-CH(OO^\bullet)-CHCl-}\\
&\quad+\mathrm{-CH_2-CHCl-}\\
&\longrightarrow
\mathrm{-CH(OOH)-CHCl-}\\
&\quad+\mathrm{-CH_2-\overset{\bullet}{C}Cl-}
\end{aligned}
$$

The newly generated macroradical can subsequently react with oxygen and propagate the oxidation process.

### Final product

The oxidized PVC chain contains the following structural unit:

$$
\boxed{\mathrm{-CH(OOH)-CHCl-CH_2-CHCl-}}
$$

- **Hydroperoxide group:** –O–O–H.
- **Attachment:** Covalently bonded to a PVC backbone carbon.
- **Oxygen source:** Atmospheric molecular oxygen.
- **Backbone integrity:** Preserved; no C–C bond cleavage is required.
- **Chain propagation:** A new macroradical remains on the neighboring PVC chain.

**Verification:** All three elementary steps passed the structural and electron-bookkeeping checks, and the final polymer-bound C–OOH motif was confirmed. This is a plausible autoxidation pathway, although its kinetic preference over competing PVC degradation reactions has not been established.

<details>
<summary>Starting pool, declared endpoint and event ledger</summary>

### Starting pool

Submitted SMILES · `*CC(Cl)*.[OH].O=O`

Mapped structures in the initial material pool

`*[CH2:1][CH:2](*)[Cl:3]`

`[O:4][H:7]`

`[O:5]=[O:6]` · X3Sigma_g-

### Modelling assumptions

Air supplies molecular oxygen; one representative of the unlimited hydroxyl radical supply is shown.

### Declared endpoint

- chain · `C-[O;H0;+0]-[O;H1;+0]`

### Event ledger

1. **Radical 3-centre relay** · Form O4–H8 · C1 implicit H 2→1 · C1 unpaired e⁻ 0→1 · O4 unpaired e⁻ 1→0
2. **Homolysis ↔ recombination** · Form C1–O5 · O5–O6 2→1 · C1 unpaired e⁻ 1→0 · O6 unpaired e⁻ 0→1 · O5–O6 triplet→∅
3. **Radical 3-centre relay** · Form O6–H15 · O6 unpaired e⁻ 1→0 · C13 implicit H 1→0 · C13 unpaired e⁻ 0→1

</details>
