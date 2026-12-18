# Case 17

[All questions](../README.md) · [Operation record](record.json)

**reported** · declared target matched · 7 requests

## Original question

An aliphatic polydisulfide with the backbone repeat –CH2CH2–S–S– is heated in the dark without oxygen. Propose a plausible elementary pathway in which a backbone S–S bond is cleaved to give sulfur-centered radicals.

## Starting pool

Submitted SMILES · `[*:1]CCSS[*:2]`

Mapped structures in the initial material pool

`*[CH2:1][CH2:2][S:3][S:4]*`

### Modelling assumptions

The material is treated as a regular linear aliphatic polydisulfide with the stated –CH2CH2–S–S– backbone repeat and unspecified open-chain continuations.

Heating in the dark without oxygen is represented as a thermal condition with zero photons and no oxygen supply; no solvent or external gas medium is specified.

The elementary homolysis occurs at a backbone disulfide bond, producing two chain-bound neutral sulfur-centered radicals; the singly connected sulfur motif records the cleaved radical terminus, with charge and H count unchanged.

## Retained pathway

![Retained steps](path.svg)

Each row shows the participating species. The engine checked these edits against the material pool. It did not establish kinetics, chemical preference or agreement with the original question.

1. **Homolysis ↔ recombination** · Break S3–S4 · S3 unpaired e⁻ 0→1 · S4 unpaired e⁻ 0→1

### Declared endpoint

- cleaved · `[C][S:1]-[S:2][C]`
- chain · `[CX4][SX1]`

## Computation

no new calculation

## First answer

**Confirmed pathway (1 accepted step, path_id 7b0105a7d51d; expansions 0, supplies 0, withdrawals 0, rejected checks 0)**

**The step — a single elementary S–S homolysis**

The starting pool was the –CH₂CH₂–S–S– repeat with both ends open (atoms: C1–C2–S3–S4, C1 carries site s1, S4 carries site s2). The one executed step was the reversible homolysis rule applied to the two sulfur atoms of the backbone bond:

- **Bond change:** S3–S4 order 1→0. One sigma bond broken, no pi bond broken or formed.
- **Electron bookkeeping:** unpaired electrons 0 → 2; the count rises by one on each sulfur (S3 0→1, S4 0→1).
- **Charge and composition:** formal charges stay 0 on both sulfurs (sum |charge| 0 → 0); element counts C₂H₄S₂ before and after are identical.
- **Connectivity outcome:** one chain becomes two fragments — C1–C2–S3• (mol_2, retaining open site s1 at C1) and •S4– (mol_3, open site s1 at S4). No ring formed or opened; no other bond touched.
- **Rearrangement:** none required. Homolysis of a sigma bond already produces the correct Lewis state; there is no pi bond to make and no lone-pair migration to write.

This is why the endpoint checks passed: the required "cleaved" pattern [C][S:1]–[S:2][C] matches the broken S3–S4 bond, and the chain motif [CX4][SX1] is present (atoms 2–3), i.e. sulfur-centered radical termini still attached to –CH₂– carbon.

**Chemical reading of the proposal**

Both fragments are neutral, chain-bound thiyl radicals (R–CH₂CH₂–S•). The cleavage is a thermally accessible dark reaction in principle because the weak S–S bond of an aliphatic disulfide is the natural weak link of the backbone; no photon, radical initiator, oxygen or solvent was invoked, consistent with the stated dark anaerobic heating conditions. Because O₂ is absent, the usual follow-up (O₂ trapping of sulfur radicals to give peroxyl chemistry) cannot occur here.

**What the engine did and did not check**

- Verified: atom roles, the bond being changed, electron and charge balance, element conservation, and the declared structural endpoint. The confirmation is scoped to the declared structures only.
- Not verified: any energy, barrier or rate. No calculation was run, so no comparison with the recorded precedents (e.g. the gas-phase RO–OH and alkylperoxyl cards) is made; those are different systems (peroxyls, O–O bonds, gas phase) and are not evidence about this disulfide. Whether homolysis is competitive at a particular temperature, and whether cage recombination back to the S–S bond dominates, remain open.
- The two unpaired electrons are left with **unassigned spin coupling** (independent doublets vs. any singlet-coupled pair); the engine does not assign multiplicity here and no surface-crossing or excited-state question arises.
- Follow-up possibilities such as β-scission of the neighboring C–S bond or intermolecular radical recombination were not explored and are not excluded or confirmed by this single accepted step.
