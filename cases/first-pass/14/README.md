# Case 14

[All questions](../README.md) · [Operation record](record.json)

**reported** · declared target matched · 16 requests

## Original question

Poly(vinyl alcohol) is heated in the dark without oxygen. Propose a plausible elementary pathway that eliminates a water molecule from the backbone and leaves a carbon–carbon double bond in the main chain. Free water must be present at the end.

## Starting pool

Submitted SMILES · `[*:1][CH2:1][CH:2]([OH:3])[*:2]`

Mapped structures in the initial material pool

`*[CH2:1][CH:2](*)[O:3][H:4]`

### Modelling assumptions

The polymer is an ideal linear poly(vinyl alcohol) chain represented by its -CH2-CH(OH)- repeat with open continuations.

No catalyst, base, acid, solvent, initial water or oxygen is stated, so none is added except the oxygen-free, dark thermal conditions.

A single adjacent backbone pair is sufficient to test the requested dehydration and alkene formation; the rest of the chain is retained by the continuation marks.

## Retained pathway

![Retained steps](path.svg)

Each row shows the participating species. The engine checked these edits against the material pool. It did not establish kinetics, chemical preference or agreement with the original question.

1. **6-centre cyclic concerted** · C1–C2 1→2 · Break C2–O3 · Form O3–H12 · Break O9–H12 · Form O9–H13 · C1 implicit H 2→1

### Declared endpoint

- cleaved · `[CH:1][OH:2]`
- chain · `[C&H1]=[C&H1]`
- free · `O`

## Computation

no new calculation

## First answer

A plausible route is a single neutral six-centre dehydration assisted by a neighboring backbone hydroxyl.

### Verified elementary step

Using the numbered chain section, the reacting centre was

- C1–C2: backbone –CH₂–CH(OH)– pair
- O3–H4: hydroxyl being eliminated
- O9–H12: hydroxyl on the next backbone residue acting as proton shuttle

The six-centre cyclic step exchanges two protons:

1. C1–C2 single bond becomes a double bond: **C1=C2**
2. C1–H13 is broken.
3. C2–O3 is broken.
4. H12 transfers from O9 to O3, forming **O3–H12**.
5. O9–H12 is broken.
6. H13 transfers to O9, regenerating the neighboring hydroxyl as **O9–H13**.

Net result:

- The polymer retains its main chain and now contains **–CH=CH–** at the reacted backbone pair.
- O3 keeps H4 and gains H12, so the released molecule is free **H₂O** (O3H4H12).
- The neighboring O9 is regenerated, so it acts as a relay rather than being consumed.
- Charge remains 0 and no unpaired electrons remain.

### Confirmation and bookkeeping

The recorded path was confirmed against all three requested features:

- **Cleaved:** the C2–O3 bond, matching loss of the backbone C–OH connection.
- **Chain:** C1=C2, with each carbon retaining one hydrogen, matching a main-chain double bond.
- **Free product:** one net water molecule.

Operation record: **1 committed elementary step**, **2 chain expansions** to expose both neighbor environments, **0 added supplies**, **2 withdrawals of uncommitted proposals**, and **0 rejected step checks**. The two withdrawals were choices between proposed routes; they were not engine rejections and do not show that those alternatives are impossible.

### Unresolved points

This is a structurally checked concerted route, not a proven low-barrier mechanism. The entering geometry sampling put the relay oxygens as close as about 2.70 Å in a sampled conformer, but the six-centre TS is flagged as bridged by the polymer tether (“bicyclo[2.2.2]-like”). No DFT barrier, conformational population, or kinetic selectivity was calculated. In a real PVA melt or solid, local hydrogen bonding and chain conformation could favor or disfavor such a relay; direct four-centre elimination or a different neighbor geometry cannot be excluded by this structural check alone.
