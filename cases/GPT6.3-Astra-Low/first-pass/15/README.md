# 15 · Cellulose dehydration at C6

[All cases](../README.md)  ·  [Operation record](record.json)  ·  [← 14](../14/README.md)  ·  [16 →](../16/README.md)

**Answered** · declared target matched · 6 requests

## Original question

A cellulose chain composed of β-1,4-linked glucopyranosyl units, each bearing hydroxyl groups at C2, C3 and C6, undergoes inert thermal pyrolysis under nitrogen, with no O2 and no irradiation. Propose a plausible elementary pathway that thermally eliminates water from a glucose unit, losing the C6 hydroxyl and forming a carbon–carbon double bond between C5 and C6. Water must be released as a product, and the double bond must remain on the polymer.

## Retained pathway

![Retained events in sequence](path.svg)

Brackets with ‡ show proposed bond changes. Electronic labels describe the proposed states.

## First answer

## Proposed mechanism: Hydroxyl-assisted thermal dehydration of cellulose

A plausible elementary pathway is a **concerted β-elimination through a six-membered cyclic transition state**, assisted by a hydroxyl group on a neighboring cellulose chain acting as a proton shuttle.

This pathway requires neither molecular oxygen nor irradiation and does not require an external acid or base.

### 1. Overall reaction

The reacting portion of the glucopyranosyl unit undergoes the following transformation:

$$
\boxed{
\mathrm{-O_{ring}-C_5H(-C_6H_2OH)-C_4H-}
\xrightarrow{\Delta,\;N_2}
\mathrm{-O_{ring}-C_5(=C_6H_2)-C_4H-}
+\mathrm{H_2O}
}
$$

The product contains an **exocyclic methylene group (C5=C6)** attached to the intact glucopyranose ring.

The corresponding repeat-unit stoichiometry is:

$$
\mathrm{C_6H_{10}O_5 \rightarrow C_6H_8O_4 + H_2O}
$$

### 2. Elementary reaction mechanism

A neighboring cellulose hydroxyl group, denoted by $`\mathrm{R-OH}`$, assists the elimination through a concerted proton relay.

The six-membered transition-state arrangement is schematically represented as:

```text
                  H
                ⋯   ⋯
              O       O–R
              |       ⋯
              H       H
               \     /
                C6—C5
```

More precisely, the cyclic sequence of interacting atoms is:

$$
\mathrm{C_5-C_6-O_6-H_{relay}-O_{relay}-H_5-C_5}
$$

The following bond changes occur simultaneously in **one elementary step**:

1. The neighboring hydroxyl oxygen accepts the hydrogen attached to C5.
2. The electrons from the C5–H bond form the C5=C6 π bond.
3. The C6–O6 bond breaks.
4. The assisting hydroxyl donates its original proton to O6, allowing neutral water to depart.
5. The assisting hydroxyl is regenerated with the hydrogen originally attached to C5.

The neighboring cellulose chain is therefore chemically regenerated rather than consumed.

### 3. Bond-change accounting

| Bond | Initial state | Final state |
|---|---|---|
| C5–H5 | Single | Broken |
| C6–O6 | Single | Broken |
| C5–C6 | Single | Double |
| O6–H relay | Absent | Single |
| O relay–H relay | Single | Broken |
| O relay–H5 | Absent | Single |

The released water contains the original C6 hydroxyl oxygen, its original hydrogen, and the proton donated by the assisting hydroxyl.

### 4. Why this pathway is plausible

- **Neutral elimination:** Avoids formation of a high-energy primary carbocation at C6.
- **Proton assistance:** Converts the departing hydroxyl into neutral water rather than expelling hydroxide.
- **Six-membered transition state:** Provides a possible alternative to a geometrically constrained, unassisted four-center elimination.
- **Cellulose environment:** The abundance of neighboring hydroxyl groups provides potential proton-transfer partners.
- **Inert conditions:** No oxidative radical initiation, oxygen consumption or photochemical excitation is required.

### 5. Verified pathway results

The elementary pathway was executed and structurally confirmed.

| Requirement | Result |
|---|---|
| Cleavage of the C6–OH bond | ✅ Confirmed |
| Formation of C5=C6 | ✅ Confirmed |
| Release of one free H₂O molecule | ✅ Confirmed |
| Retention of the double bond on the polymer | ✅ Confirmed |
| Preservation of the glucopyranose ring | ✅ Confirmed |
| Preservation of glycosidic connectivity | ✅ Confirmed |
| Atom and charge conservation | ✅ Confirmed |
| No O₂ or irradiation | ✅ Confirmed |
| Elementary reaction steps | **1** |

**Qualification:** This is a structurally and electronically consistent mechanistic proposal. Its actual activation barrier, transition-state geometry in condensed cellulose, and kinetic competitiveness against other pyrolysis pathways remain unverified.

<details>
<summary>Starting pool, declared endpoint and event ledger</summary>

### Starting pool

Submitted SMILES · `*O[C@@H]1O[C@H](CO)[C@@H](*)[C@H](O)[C@H]1O`

Mapped structures in the initial material pool

`*[O:1][C@@H:2]1[O:3][C@H:4]([CH2:5][O:6][H:12])[C@@H:7](*)[C@H:8]([O:9][H:13])[C@H:10]1[O:11][H:14]`

### Modelling assumptions

Nitrogen is an inert atmosphere, not a reactant.

The glucose residues are D-glucose.

### Declared endpoint

- cleaved · `[CH2:1]-[OH:2]`
- chain · `[O;R]-[C;R;H0](=[CH2])-[C;R]`
- free · `O`

### Event ledger

1. **6-centre cyclic concerted** · C4–C5 1→2 · Break C5–O6 · Form O6–H26 · Break O20–H26 · Form O20–H29 · C4 implicit H 1→0

</details>
