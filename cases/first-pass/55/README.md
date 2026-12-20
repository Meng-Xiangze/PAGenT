# Case 55

[All questions](../README.md) · [Operation record](record.json)

**reported** · declared target matched · 13 requests

## Original question

Consider a polyethylene chain carrying one secondary hydroperoxide group, –CH2–CH(OOH)–CH2–, heated in humid air in the dark. Propose a plausible elementary pathway that forms a carboxylic acid group on the chain.

## Starting pool

Submitted SMILES · `[*:1][CH2:1][CH:2]([O:4][OH:5])[CH2:3][*:2].O=O.O`

Mapped structures in the initial material pool

`*[CH2:1][CH:2]([O:3][O:4][H:9])[CH2:5]*`

`[O:6]=[O:7]` · X3Sigma_g-

`[O:8]([H:10])[H:11]`

### Modelling assumptions

The polymer is represented by a local –CH2–CH(OOH)–CH2– window with open continuation marks at both ends; the two open marks denote continuation of the same polyethylene chain.

Air is treated as supplying molecular oxygen, and humid air as also supplying water molecules.

The dark condition means no photochemical excitation is supplied; heating is thermal only.

The reactant polyethylene is locally regular; the hydroperoxide is the single specified defect.

## Retained pathway

![Retained steps](path.svg)

Each row shows the participating species. The engine checked these edits against the material pool. It did not establish kinetics, chemical preference or agreement with the original question.

1. **Homolysis ↔ recombination** · Break O3–O4 · O3 unpaired e⁻ 0→1 · O4 unpaired e⁻ 0→1

2. **Radical 3-centre relay** · Break C1–C2 · C2–O3 1→2 · C1 unpaired e⁻ 0→1 · O3 unpaired e⁻ 1→0

3. **Homolysis ↔ recombination** · Form C1–O6 · O6–O7 2→1 · C1 unpaired e⁻ 1→0 · O7 unpaired e⁻ 0→1 · O6–O7 triplet→∅

4. **Radical 3-centre relay** · Form O7–H12 · C2 implicit H 1→0 · C2 unpaired e⁻ 0→1 · O7 unpaired e⁻ 1→0

5. **Homolysis ↔ recombination** · Form C2–O4 · C2 unpaired e⁻ 1→0 · O4 unpaired e⁻ 1→0

### Declared endpoint

- chain · `[CX3](=[OX1])[OX2H]`

## Computation

no new calculation

## First answer

**Confirmed path** (`path_id d61de9031989`): 5 accepted elementary steps, endpoint motif `[CX3](=[OX1])[OX2H]` matched on atoms 2–3–4 of the chain fragment mol_11. Operations: 5 steps, 0 chain expansions, 0 pool supplements, 0 withdrawals, 0 rejected checks — the pool was used exactly as recorded (one –CH₂–CH(OOH)–CH₂– window, one ³O₂, one H₂O; dark, 0 photons).

## The proposed pathway (thermal, dark, humid air)

Starting pool: C1(H₂)–C2(H)(O3–O4(H9))–C5(H₂) with chain continuation marks; O6–O7 (triplet O₂); O8H10H11 (water).

1. **O–O homolysis** (O3–O4 1→0). Thermal hydroperoxide decomposition (precedent R1, a different starting system from the crystal case A1). Products: chain alkoxy radical O3• (mol_4) and hydroxyl radical O4–H9 (mol_5). No light involved.
2. **β-Scission of the alkoxy radical** (C2–O3 1→2, C1–C2 1→0; radical O3→C1). This is the chain-scission step. Physically it is unavoidable: a carbon bearing a –C(=O)OH group can have only one carbon neighbour, so the acid carbon must become a chain terminus. Products: an aldehyde-terminated chain fragment O3=C2(H)–C5 (mol_7) and a primary chain-end radical C1• (mol_6).
3. **O₂ trapping of the chain-end radical** (C1–O6 0→1, O6–O7 2→1 of the triplet; radical ends on O7). Barrierless alkyl + O₂ capture (precedent A4); gives the peroxyl radical chain–C1H₂–O6–O7• (mol_8). This is addition of O₂, not free superoxide release (cf. A6).
4. **Aldehydic H abstraction by the peroxyl** (O7–H12 0→1, C2–H 1→0; radical moves to C2). The weak aldehydic C–H (~88 kcal/mol) is transferred to O7: the peroxyl fragment becomes a hydroperoxide chain end chain–CH₂–OOH (mol_9), and C2 becomes the **acyl radical** O3=C2•–C5 (mol_10).
5. **Acyl radical + •OH recombination** (C2–O4 0→1, one unpaired electron removed from each). Closes the acid: C2 is now bonded to =O3 (order 2), –O4–H9, and –C5 of the chain.

Final verified structures: **mol_11** = chain–C5H₂–**C2(=O3)(O4–H9)**, i.e. a carboxylic acid end group on the polymer fragment (open site at C5, boundary 1:s2); **mol_9** = chain–C1H₂–O6–O7–H12, a hydroperoxide end group on the other fragment; water (mol_3) and O₂ are untouched spectators/by-products as written.

## What the engine verified, and what remains unverified

- Verified (engine): bond orders, atom/charge and radical bookkeeping of each step, triplet O₂ consumed as O₂(³Σ), the acid motif on a chain atom, and that the acid atoms 2, 3, 4 are the very atoms edited in steps 1–5 (product_steps [1,2,3,4,5], no unlinked cleavages, no photon steps).
- Net stoichiometry: ROOH + O₂ → R′–COOH + R″–OOH, with all three oxygens accounted for (original hydroperoxide O3 = carbonyl O, original OH oxygen O4 = acid OH, O₂ = new hydroperoxide + one H).
- Not verified: absolute or relative barriers (no local DFT was run — a barrier comparison such as A2 or the barrierless-estimate caveat of A4 is precedent only, not a result for this system); radical-pair spin/cage dynamics; whether •OH survives long enough for the in-cage recombination of step 5 instead of being scavenged by chain C–H or aldehyde (a plausible competing fate, not tested here). The coupling of steps 4 and 5 is the deliberate choice in this route: the more reactive •OH is held back as the acid-forming partner while the peroxyl does the aldehydic H abstraction on the *other* fragment; an alternative ordering (•OH abstracting the aldehydic H to water, then acid via peracid) would need an oxidant/H-donor cascade (cf. A6, H1, H2 as analogies only) and was not run, so no claim is made that the engine excluded it.
- Humid air's water plays no stoichiometric role in this route; it is retained as available.

No step was withdrawn or rejected, and no unresolved transcription error remains.
