# 77 · Hydroxyl radical attack on nylon 6

[All cases](../README.md)  ·  [Operation record](record.json)  ·  [← 76](../76/README.md)  ·  [78 →](../78/README.md)

**Answered** · declared target matched · 12 requests

## Original question

Polyamide 6 (PA6, nylon 6), repeating unit –(CH2)5–C(=O)–NH–, is exposed to hydroxyl radicals (HO•) in air. The hydroxyl radicals are in unlimited supply. Propose a plausible elementary pathway, initiated by HO•, that forms an N-vicinal backbone hydroperoxide, that is a –CH(OOH)–NH–C(=O)– group on the polyamide chain. The hydroperoxide must still be on the PA6 chain at the end.

## Retained pathway

![Retained events in sequence](path.svg)

Brackets with ‡ show proposed bond changes. Electronic labels describe the proposed states.

## First answer

A plausible pathway is **hydroxyl-radical-initiated autoxidation of PA6**, consisting of three elementary steps: hydrogen abstraction, oxygen addition, and intermolecular hydrogen abstraction.

The oxidation occurs at the methylene carbon directly adjacent to the amide nitrogen (the N-vicinal or α-to-N position).

### Step 1 — Initiation: hydrogen abstraction by HO•

$$
\begin{aligned}
&\mathrm{-CH_2-NH-C(=O)- + HO^\bullet}\\
&\quad\longrightarrow
\mathrm{-CH^\bullet-NH-C(=O)- + H_2O}
\end{aligned}
$$

The hydroxyl radical abstracts a hydrogen atom from the N-vicinal methylene group, producing water and a carbon-centered PA6 macroradical.

### Step 2 — Oxygen addition: peroxyl radical formation

$$
\begin{aligned}
&\mathrm{-CH^\bullet-NH-C(=O)- + O_2}\\
&\quad\longrightarrow
\mathrm{-CH(OO^\bullet)-NH-C(=O)-}
\end{aligned}
$$

The carbon-centered radical reacts with molecular oxygen from air, forming a polymer-bound peroxyl radical.

### Step 3 — Propagation: hydroperoxide formation

The peroxyl radical abstracts a hydrogen atom from an N-vicinal methylene group on a neighboring PA6 chain.

$$
\begin{aligned}
&\mathrm{-CH(OO^\bullet)-NH-C(=O)- + P'H}\\
&\quad\longrightarrow
\mathrm{-CH(OOH)-NH-C(=O)- + P'^\bullet}
\end{aligned}
$$

Here, $`\mathrm{P'H}`$ represents a neighboring PA6 chain acting as a hydrogen donor, and $`\mathrm{P'^\bullet}`$ is the resulting carbon-centered macroradical, which can continue the oxidation chain reaction.

### Final product

$$
\boxed{
\mathrm{-(CH_2)_4-CH(OOH)-NH-C(=O)-}
}
$$

The resulting **N-vicinal backbone hydroperoxide** satisfies the requested structural requirements:

- The hydroperoxide is attached to the carbon directly adjacent to the amide nitrogen.
- Both hydroperoxide oxygen atoms originate from atmospheric O₂.
- The hydroperoxide hydrogen originates from a neighboring PA6 chain.
- The amide linkage and polymer backbone remain intact.
- No hydroperoxide decomposition or chain scission occurs in the proposed pathway.

**Verification:** All three elementary steps and the final polymer-bound hydroperoxide structure were confirmed for atom balance, bond connectivity, and radical bookkeeping. The pathway is chemically plausible, although its kinetic dominance and the accessibility of the intermolecular hydrogen-transfer geometry have not been established.

<details>
<summary>Starting pool, declared endpoint and event ledger</summary>

### Starting pool

Submitted SMILES · `*CCCCCC(=O)N*.[OH].O=O`

Mapped structures in the initial material pool

`*[CH2:1][CH2:2][CH2:3][CH2:4][CH2:5][C:6](=[O:7])[N:8](*)[H:12]`

`[O:9][H:13]`

`[O:10]=[O:11]` · X3Sigma_g-

### Modelling assumptions

Air supplies molecular oxygen; no bulk water is assumed.

### Declared endpoint

- chain · `[CH]([O;H0;+0][OH;+0])[NH]C(=O)`

### Event ledger

1. **Radical 3-centre relay** · Form O9–H23 · C1 implicit H 2→1 · C1 unpaired e⁻ 0→1 · O9 unpaired e⁻ 1→0
2. **Homolysis ↔ recombination** · Form C1–O10 · O10–O11 2→1 · C1 unpaired e⁻ 1→0 · O11 unpaired e⁻ 0→1 · O10–O11 triplet→∅
3. **Radical 3-centre relay** · Form O11–H42 · O11 unpaired e⁻ 1→0 · C24 implicit H 2→1 · C24 unpaired e⁻ 0→1

</details>
