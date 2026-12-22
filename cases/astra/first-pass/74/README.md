# 74 · Ozonolysis of polybutadiene

[All cases](../README.md)  ·  [Operation record](record.json)  ·  [← 73](../73/README.md)  ·  [75 →](../75/README.md)

**Answered** · declared target matched · 7 requests

## Original question

A polybutadiene rubber is exposed, in the dark, to air containing a trace of ozone that is continuously replenished. Propose a plausible elementary pathway by which ozone cuts the chain and leaves an aldehyde chain end.

## Retained pathway

![Retained events in sequence](path.svg)

Brackets with ‡ show proposed bond changes. Electronic labels describe the proposed states.

## First answer

A plausible pathway is **direct ozonolysis of the polybutadiene backbone through the Criegee mechanism**. It requires neither light nor radical initiation.

Consider a 1,4-polybutadiene segment:

$$
\mathrm{-CH_2-CH=CH-CH_2-}
$$

Let $`R`$ and $`R'`$ represent the remaining polymer chains on either side of the double bond.

### Step 1 — Ozone addition (1,3-dipolar cycloaddition)

Ozone adds across the backbone carbon–carbon double bond in a concerted $`[3+2]`$ cycloaddition, forming a five-membered **primary ozonide (molozonide)**.

```text
    R–CH=CH–R′  +  O₃
            ↓
         O───O───O
         │       │
      R–CH──────CH–R′
```

The alkene π bond is consumed, and two new C–O bonds form. The polymer backbone remains connected at this stage.

### Step 2 — Primary ozonide fragmentation

The unstable primary ozonide undergoes concerted cycloreversion, breaking the original backbone C–C bond and one O–O bond.

```text
         O───O───O
         │       │
      R–CH──────CH–R′
            ↓

     R–CH=O  +  ⁻O–O⁺=CH–R′
     Aldehyde    Carbonyl oxide
                 (Criegee intermediate)
```

This is the **chain-scission step**. One polymer fragment acquires an aldehyde end group, while the other acquires a carbonyl oxide end group.

### Overall reaction

$$
\boxed{
\begin{aligned}
&\mathrm{-CH_2-CH=CH-CH_2- + O_3}\\
&\quad\longrightarrow
\mathrm{-CH_2-CHO}
+
\mathrm{^{-}O-O^{+}=CH-CH_2-}
\end{aligned}
}
$$

### Why this pathway fits the exposure conditions

- **Darkness:** Ozone can react thermally with alkene double bonds without photoexcitation.
- **Trace ozone:** Continuous replenishment permits repeated attack on accessible backbone double bonds.
- **Air:** Molecular oxygen is present but need not participate in these two elementary steps.
- **Aldehyde formation:** Each original alkene carbon bears a hydrogen, so carbonyl formation produces an aldehyde rather than a ketone.

The carbonyl oxide may subsequently undergo secondary reactions, including recombination with a carbonyl compound to form a secondary ozonide. Consequently, the persistence of the aldehyde depends on competing reactions in the rubber matrix.

**Verification:** Both elementary steps have been checked for atom, charge and bond consistency. The resulting pathway confirms complete cleavage of the original backbone C–C bond and formation of a polymer-bound aldehyde, with zero photons consumed. This establishes a structurally consistent, plausible mechanism, not a quantitative kinetic prediction.

<details>
<summary>Starting pool, declared endpoint and event ledger</summary>

### Starting pool

Submitted SMILES · `*CC=CC*.O=O.[O-][O+]=O`

Mapped structures in the initial material pool

`*[CH2:1][CH:2]=[CH:3][CH2:4]*`

`[O:5]=[O:6]` · X3Sigma_g-

`[O-:7][O+:8]=[O:9]`

### Modelling assumptions

Use a 1,4-linked segment with unspecified alkene geometry.

### Declared endpoint

- cleaved · `[CH2,CH:1]~[CH2,CH:2]`
- chain · `[C]-[CH;+0]=[O;+0]`

### Event ledger

1. **5-centre dipolar [3+2]** · C2–C3 2→1 · Form C2–O7 · Form C3–O9 · O8–O9 2→1 · O7 charge -1→0 · O8 charge 1→0
2. **5-centre dipolar [3+2]** · Break C2–C3 · C2–O7 1→2 · C3–O9 1→2 · Break O7–O8 · O8 charge 0→-1 · O9 charge 0→1

</details>
