# 12 · Urethane dissociation in HDI-based polyurethane

[All cases](../README.md)  ·  [Operation record](record.json)  ·  [← 11](../11/README.md)  ·  [13 →](../13/README.md)

**Answered** · declared target matched · 6 requests

## Original question

A linear polyurethane made from hexamethylene diisocyanate and 1,4-butanediol is heated in the dark without oxygen. Propose a plausible elementary pathway by which a urethane linkage dissociates into an isocyanate chain end (–N=C=O) and a hydroxyl chain end.

## Retained pathway

![Retained events in sequence](path.svg)

Brackets with ‡ show proposed bond changes. Electronic labels describe the proposed states.

## First answer

### Proposed elementary pathway

The simplest direct dissociation is the **reverse of the alcohol + isocyanate addition**, i.e. a concerted four-centre retro-addition within one urethane linkage:

$$
\text{–CH}_2\text{–NH–C(=O)–O–CH}_2\text{–}
\;\longrightarrow\;
\text{–CH}_2\text{–N=C=O} + \text{HO–CH}_2\text{–}
$$

Using the numbered atoms of the checked repeat unit:

- **N11–C12:** single → double bond\
- **C12–O14:** single → no bond\
- **N11–H21:** single → no bond\
- **O14–H21:** no bond → single bond\
- **C12=O13:** unchanged\

Thus the N–H hydrogen returns to the urethane oxygen while the C12–O14 bond breaks and the N11–C12 bond acquires double-bond character. The products are the isocyanate end fragment `C10–N11=C12=O13` and the hydroxyl end fragment `HO14–C15`, with no net change in charge, radical count or atom count. The process splits one molecule into two; the polymer chain continuations at the open sites remain on their respective fragments.

### What was verified

The engine accepted one elementary step with a monocyclic four-centre transition-state topology, **N11–C12–O14–H21**, and neutral closed-shell electron bookkeeping. Confirmation matched:

- cleavage of **C12–O14**;
- chain motif `[C10 H2]–[N11 H0]=[C12]=[O13]`;
- chain motif `[O14 H1]–[C15 H2]`;
- both products linked to the same accepted step.

Operation counts were: **1 step, 0 chain expansions, 0 added supplies, 0 withdrawals and 0 rejected step checks**. No photochemical step was used, consistent with heating in the dark, and no O₂ or water was introduced. The first checked proposal was accepted and then confirmed; nothing was withdrawn or rejected.

### Limits

This establishes a structurally valid, bookkeeping-consistent pathway, not its rate. The uncatalysed four-centre retro-addition is likely to have a substantial thermal barrier, and no DFT barrier was computed here. Stepwise ionic or other assisted routes were not tested, so the engine has not excluded them; conversely, this route does not establish that dissociation is fast or operative at a particular temperature.

<details>
<summary>Starting pool, declared endpoint and event ledger</summary>

### Starting pool

Submitted SMILES · `[*:1][C:2](=[O:3])[NH:4][CH2:5][CH2:6][CH2:7][CH2:8][CH2:9][CH2:10][NH:11][C:12](=[O:13])[O:14][CH2:15][CH2:16][CH2:17][CH2:18][O:19][*:2]`

Mapped structures in the initial material pool

`*[C:2](=[O:3])[N:4]([CH2:5][CH2:6][CH2:7][CH2:8][CH2:9][CH2:10][N:11]([C:12](=[O:13])[O:14][CH2:15][CH2:16][CH2:17][CH2:18][O:19]*)[H:21])[H:20]`

### Modelling assumptions

One period of the HDI-butane-1,4-diol repeat is written; the urethane linkage -N:11-C:12(=O:13)-O:14-C:15- inside the period is the linkage that dissociates.

The hydrogen transferred to the urethane oxygen is the urethane N-H hydrogen of the same linkage; no external proton source is assumed.

'in the dark without oxygen' means thermal excitation only: no photochemistry and no O2 or water is supplied.

No catalyst or solvent is assumed; the pathway is an uncatalysed thermal retro-addition of the urethane.

The elementary step is taken as the reverse of the concerted isocyanate + alcohol addition, i.e. a four-centre process.

### Declared endpoint

- chain · `[#6&H2]-[#7&H0]=[#6]=[#8]`
- chain · `[#8&H1]-[#6&H2]`
- cleaved · `[N:11]-[C:12](=[O:13])-[O:14]-[C:15]`

### Event ledger

1. **4-centre cyclic concerted** · N11–C12 1→2 · Break N11–H21 · Break C12–O14 · Form O14–H21

</details>
