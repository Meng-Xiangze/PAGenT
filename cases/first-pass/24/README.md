# Case 24

[All questions](../README.md) · [Operation record](record.json)

**reported** · declared target matched · 12 requests

## Original question

A cellulose chain composed of β-1,4-linked glucopyranosyl units, each bearing hydroxyl groups at C2, C3 and C6, is in contact with aqueous acid. Propose a plausible elementary pathway by which a backbone β-1,4-glycosidic bond is cleaved and forms a new hemiacetal (reducing) chain end and a new hydroxyl chain end.

## Starting pool

Submitted SMILES · `OC[C@H]1O[C@@H](*)[C@H](O)[C@@H](O)[C@@H]1O*`

Mapped structures in the initial material pool

`*[C@@H:5]1[O:4][C@H:3]([CH2:2][O:1][H:12])[C@@H:10]([O:11]*)[C@H:8]([O:9][H:14])[C@H:6]1[O:7][H:13]`

### Modelling assumptions

The glucopyranosyl residues are taken as beta-D-glucopyranosyl units; the question states beta-1,4-linked glucopyranosyl units but does not separately name D configuration.

Aqueous acid is represented by water as the medium with an unspecified acid/hydronium catalyst; no specific acid counterion or catalyst amount was stated.

The cellulose is treated as a regular linear chain and the displayed period is one anhydroglucose residue with open sites at C1 and O4 for the inter-residue beta-1,4 linkage.

## Retained pathway

![Retained steps](path.svg)

Each row shows the participating species. The engine checked these edits against the material pool. It did not establish kinetics, chemical preference or agreement with the original question.

1. **Closed-shell 3-centre relay** · Form O11–H30 · Break O29–H30 · O11 charge 0→1 · O29 charge 1→0

2. **Closed-shell 3-centre relay** · Break O11–C19 · Form C19–O33 · O11 charge 1→0 · O33 charge 0→1

3. **Closed-shell 3-centre relay** · Form O29–H34 · Break O33–H34 · O29 charge 0→1 · O33 charge 1→0

### Declared endpoint

- cleaved · `[CH:1](O)-[O:2]-[CH](CO)`
- chain · `[CH]([OH])O`
- chain · `[CH](O)-[CH](CO)`

## Computation

no new calculation

## First answer

**Mechanism proposed and verified in the engine (3 elementary steps, 1 chain expansion, 2 water/hydronium supplies; endpoint confirmed, path e9bcc7e3eeb0, no withdrawn or rejected steps).**

**Starting point.** The pool holds a two-residue β-1,4 window: residue 1 (atoms 1–14) with ring O4 (atom 4), C1 (atom 5, open site s1) and C4–O4 (atoms 10–11), plus residue 2 (atoms 15–28) whose anomeric carbon C1′ is atom 19, bonded through the glycosidic oxygen O11 (β-1,4 linkage C19–O11). Hydronium (O29) and one water (O33) were added as the acid/medium supply in water.

**Step 1 – Protonation of the glycosidic oxygen.** Hydronium O29 donated H30 to the glycosidic O11 (polar 3-centre relay: O11–H30 formed, O29–H30 broken). Charges: O11 0→+1, O29 +1→0. This converts the incipient alkoxide into a neutral water-like OH leaving group, the standard activation step in acid hydrolysis of glycosides.

**Step 2 – Water attack and C1′–O4 cleavage.** Water O33 attacked the anomeric carbon C19 while the C19–O11 bond broke (polar 3-centre relay: C19–O33 formed, C11–C19 bond lost, i.e. O11–C19 1→0). Charges: O11 +1→0, O33 0→+1. The glycans separate: residue 1 (now with a free C4–OH, O11–H30) is the new hydroxyl chain end, and residue 2 carries a protonated hemiacetal at C19 (C19 bonded to ring O18 and to O33H₂⁺). The automated cleavage check matched the broken bond [11, 19] at this step.

**Step 3 – Deprotonation / catalyst regeneration.** The water O29 (from step 1) accepted H34 from the oxonium O33 (O29–H34 formed, O33–H34 broken; O29 0→+1, O33 +1→0), yielding the neutral cyclic hemiacetal at C19 (C19–O18 ring oxygen, C19–O33–H35, C5′–C6′O15–H26) — the new reducing chain end — and regenerating hydronium. Both chain motifs ([CH]\([OH])O and [CH]\(O)–[CH](CO)) and the cleaved glycosidic motif were matched at atoms 18/19/33 and 19/20/22/23/33; each residue keeps its six-membered ring and C6 hydroxymethyl, and net H/O count is balanced (C₁₂H₂₃O₁₁ throughout).

**Unchecked / uncertain requirements (not verified by the engine).** No barriers or energies were calculated, so whether this concerted A2-type displacement or a stepwise oxocarbenium (A1) route dominates is undetermined; a discrete oxocarbenium ion was not modeled. The proton transfers were written as separate 3-centre steps rather than a water relay; in bulk water the relay/ion-pair balance was not evaluated. The acid counterion, acid strength and temperature are unspecified; the engine verified bond/charge bookkeeping and the declared structural targets only.
