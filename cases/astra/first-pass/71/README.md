# 71 · Singlet oxygen addition to polybutadiene

[All cases](../README.md)  ·  [Operation record](record.json)  ·  [← 70](../70/README.md)  ·  [72 →](../72/README.md)

**Answered** · declared target matched · 5 requests

## Original question

Consider a polybutadiene chain reacting with singlet molecular oxygen (¹O₂). Singlet oxygen is in unlimited supply. Propose a plausible elementary pathway that forms an allylic hydroperoxide on the chain.

## Retained pathway

![Retained events in sequence](path.svg)

Brackets with ‡ show proposed bond changes. Electronic labels describe the proposed states.

## First answer

A plausible elementary pathway is the **singlet-oxygen ene reaction (Schenck ene reaction)**, in which singlet oxygen reacts with a backbone double bond and an adjacent allylic hydrogen to form an allylic hydroperoxide.

### 1. Overall reaction

Assuming a 1,4-polybutadiene chain:

$$
\begin{aligned}
&\mathrm{-CH_2-CH{=}CH-CH_2-}+{}^1\mathrm{O_2}\\
&\qquad\longrightarrow
\mathrm{-CH{=}CH-CH(OOH)-CH_2-}
\end{aligned}
$$

### 2. Elementary mechanism

The reaction can be represented by a single concerted elementary step through a **six-centred cyclic transition-state arrangement**.

Number the reacting atoms as follows:

```text
       H7
       |
  — C1 — C2 ═ C3 — C4 —
       ⋮       ⋮
       O6 ═══ O5
```

The following bond changes occur in a coupled manner:

| Bond | Change |
|---|---|
| C1–H7 | Broken |
| C1–C2 | Single → double |
| C2=C3 | Double → single |
| C3–O5 | Formed |
| O5=O6 | Double → single (formal Lewis representation) |
| O6–H7 | Formed |

The resulting polymer segment is:

```text
  — CH ═ CH — CH — CH₂ —
               |
               O
               |
               OH
```

### 3. Mechanistic characteristics

- **Allylic hydrogen transfer:** One oxygen atom accepts a hydrogen from an allylic methylene group.
- **Double-bond migration:** The original double bond shifts by one carbon position.
- **Hydroperoxide formation:** Both oxygen atoms are incorporated into the pendant –OOH group.
- **Backbone preservation:** No polymer backbone scission occurs.
- **No radical initiation is required:** The proposed pathway directly produces a closed-shell hydroperoxide from singlet oxygen and the alkene.

### 4. Verification

The proposed pathway has been structurally verified in **one elementary step**, conserving all atoms and formal charges and producing the required allylic hydroperoxide motif, $`\mathrm{C=C-C-OOH}`$.

Only one molecule of singlet oxygen is consumed per hydroperoxide formed. The unlimited supply permits analogous reactions at other susceptible sites along the polymer chain.

The concerted ene mechanism is chemically plausible, although the structural verification alone does not establish the activation barrier or distinguish a fully concerted pathway from an asynchronous or stepwise alternative.

<details>
<summary>Starting pool, declared endpoint and event ledger</summary>

### Starting pool

Submitted SMILES · `*CC=CC*.O=O`

Mapped structures in the initial material pool

`*[CH2:1][CH:2]=[CH:3][CH2:4]*`

`[O:5]=[O:6]` · a1Delta_g

### Modelling assumptions

Use a 1,4-polybutadiene segment without specifying cis/trans geometry.

Use the lower singlet oxygen state.

### Declared endpoint

- chain · `C=C-[CX4]-[OH0+0]-[OH1+0]`

### Event ledger

1. **6-centre cyclic concerted** · C1–C2 1→2 · C2–C3 2→1 · Form C3–O5 · O5–O6 2→1 · Form O6–H7 · C1 implicit H 2→1 · O5–O6 a1Delta_g→∅

</details>
