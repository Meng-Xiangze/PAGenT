# Case 22

[All questions](../README.md) · [Operation record](record.json)

**reported** · declared target matched · 14 requests

## Original question

Consider a polyurethane made from 4,4′-methylene diphenyl diisocyanate (MDI) and 1,4-butanediol undergoing hydrolysis in acidic aqueous solution. Propose a plausible sequence of elementary reactions that cleaves a urethane linkage.

## Starting pool

Submitted SMILES · `[*:1]OCCCCOC(=O)Nc1ccc(Cc2ccc(NC(=O)[*:2])cc2)cc1`

Mapped structures in the initial material pool

`*[O:1][CH2:2][CH2:3][CH2:4][CH2:5][O:6][C:7](=[O:8])[N:9]([c:10]1[cH:11][cH:12][c:13]([CH2:14][c:15]2[cH:16][cH:17][c:18]([N:19]([C:20](*)=[O:21])[H:27])[cH:22][cH:23]2)[cH:24][cH:25]1)[H:26]`

### Modelling assumptions

A representative two-port period of the linear alternating MDI–1,4-butanediol polyurethane is used; the polymer continuation beyond each * is left explicit and unspecified.

Acidic aqueous solution is represented as bulk water; no specific acid, pH, buffer or counterion was stated.

One urethane linkage is treated as the reactive site while the remainder of the polymer is spectator.

The request does not specify which urethane bond is broken or a final hydrolysis product distribution.

## Retained pathway

![Retained steps](path.svg)

Each row shows the participating species. The engine checked these edits against the material pool. It did not establish kinetics, chemical preference or agreement with the original question.

1. **Closed-shell 3-centre relay** · Form O8–H29 · Break O28–H29 · O8 charge 0→1 · O28 charge 1→0

2. **Closed-shell 3-centre relay** · C7–O8 2→1 · Form C7–O28 · O8 charge 1→0 · O28 charge 0→1

3. **Closed-shell 3-centre relay** · Break O28–H30 · Form H30–O32 · O28 charge 1→0 · O32 charge 0→1

4. **6-centre cyclic concerted** · C7–O8 1→2 · Break C7–N9 · Break O8–H29 · Form N9–H36 · Form H29–O35 · Break O35–H36

5. **6-centre cyclic concerted** · Break O6–C7 · Form O6–H37 · C7–O28 1→2 · Break O28–H31 · Form H31–O35 · Break O35–H37

### Declared endpoint

- cleaved · `[C:1](=[O])([N:2])[O:3]`

## Computation

no new calculation

## First answer

**Confirmed path (path_id 3de74e52f2b8, 5 committed steps, endpoint verified: urethane bond C7–N9 fully broken).**

**Starting site.** Urethane linkage O6–C7(=O8)–N9(H26)–Ar inside the MDI–butanediol repeat window `[*:1]OCCCCOC(=O)Nc1ccc(Cc2ccc(NC(=O)[*:2])cc2)cc1`.

**Sequence of elementary steps actually accepted by the engine**

1. **Carbonyl protonation.** Hydronium (mol_2, O28–H29) donates H29 to the urethane carbonyl oxygen O8: O28–H29 breaks, O8–H29 forms; O8 becomes +1, O28 becomes neutral water. `polar_3center_relay`, forward.

2. **Water attack on the activated carbonyl.** That water oxygen O28 (still bearing H30, H31) adds to C7: C7–O28 forms and the C7=O8 π-bond drops to single; O28 becomes +1 (oxonium), O8 returns to neutral. `polar_3center_relay`, forward → tetrahedral (hemiaminal-type) intermediate.

3. **Deprotonation to the neutral tetrahedral intermediate.** O28–H30 breaks; H30 binds a second bulk water O32, giving hydronium again: O28 neutralises, O32 becomes +1. `polar_3center_relay`, forward. Product: C7(OH)(OH)(N9HAr)(O6–chain), all neutral.

4. **Collapse with C–N cleavage (the urethane-cleaving step).** A six-centre water relay, `cyclic_6center` with v1=O8, v2=C7, v3=N9, v4=H36, v5=O35, v6=H29: C7–O8 goes 1→2, **C7–N9 breaks 1→0**, O8–H29 breaks, N9–H36 forms, H29 binds water O35 while O35–H36 breaks (water regenerated). Result: neutral arylamine Ar–NH2 (mol_11, N9 with H26 and H36) plus an alkyl hydrogen carbonate fragment (mol_10, C7(=O8)(O28H) bound to the chain through O6).

5. **Decarboxylation.** A second `cyclic_6center` relay with v1=O28, v2=C7, v3=O6, v4=H37, v5=O35, v6=H31: C7–O28 goes 1→2, **C7–O6 breaks**, O28–H31 breaks, O6–H37 forms, H31 binds O35, O35–H37 breaks. Result: CO2 (mol_14, C7=O8=O28), the chain-bound alcohol C5–O6(H37) (mol_13), and water O35 regenerated (mol_15).

**Net outcome (verified atom changes).** One urethane linkage is consumed: O6–C7(=O8)–N9H–Ar becomes Ar–NH2 (N9 retains N–Ar and gains a relayed proton), the diol-derived chain end becomes the free alcohol O6–H, and the carbonyl carbon leaves as CO2 with oxygens O8 and O28. The hydronium used in step 1 is regenerated in step 3 (mol_9), so overall the chemistry is urethane + H2O → amine + alcohol + CO2. The polymer chain is genuinely severed: after step 4 the repeat window becomes two fragments (mol_13 with the original open site s1 on atom 1; mol_11 carrying the second urethane N19–C20(=O21) and site s2 on atom 20), so this is chain scission, not a side-group change.

**Engine checks.** Endpoint cleaved target `[C:1](=[O])([N:2])[O:3]` matched the broken bond [7,9] (C7–N9); steps 5, supplies 3, expansions 0, withdrawals 0, rejected step checks 0. All steps were closed-shell, charge-neutral in aggregate and radical-free.

**What is not established.** No barrier, rate constant or energetics were computed; the engine checks bond/electron bookkeeping only. The six-centre water relays follow the qualitative precedent H1 (water relay preferred to direct proton transfer in tetrahedral-intermediate breakdown) and H2's order (N protonation precedes C–N cleavage), but that analogy does not give numbers here. Alternatives — direct four-centre proton transfer, C–O cleavage giving carbamic acid, or carbocation-type C–N heterolysis — were not tested, so they are neither ranked nor excluded. The acidic medium was represented as water + hydronium with no specific acid, pH or counterion, and the rest of the polymer was treated as spectator.
