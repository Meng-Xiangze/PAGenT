# 55 · Carboxylic acid formation from a PE hydroperoxide

[All cases](../README.md)  ·  [Operation record](record.json)  ·  [← 54](../54/README.md)  ·  [56 →](../56/README.md)

**Answered** · declared target matched · 11 requests

## Original question

Consider a polyethylene chain carrying one secondary hydroperoxide group, –CH2–CH(OOH)–CH2–, heated in humid air in the dark. Propose a plausible elementary pathway that forms a carboxylic acid group on the chain.

## Retained pathway

![Retained events in sequence](path.svg)

Brackets with ‡ show proposed bond changes. Electronic labels describe the proposed states.

## First answer

## What the engine verified

Four committed elementary steps (no withdrawals, no rejected checks, no photons), ending in a pool that contains the chain-bound carboxylic acid.

**Initial site (from the pool):** C1(–CH₂–*)–C2(H)(O3–O4–H9)–C5(–CH₂–*), with triplet O₂ (O6–O7) and H₂O (O8, H10, H11) as supplies. Dark, gas phase, no photons.

| Step | Rule | Actual atom change |
|---|---|---|
| 1 | O–O homolysis | O3–O4 1→0; O3 and O4 each gain one unpaired electron → chain alkoxy radical C2–O3• and •O4–H9 |
| 2 | 3-centre radical relay (β-scission) | C1–C2 1→0, C2–O3 1→2; unpaired electron moves O3 → C1 → chain-end aldehyde C2(=O3)H plus chain radical C1• |
| 3 | 3-centre radical relay | C1–H12 formed (H12 is the aldehydic hydrogen of C2), C2–H lost; C1 becomes –CH₃ and C2 becomes the acyl radical –C(=O3)• |
| 4 | Radical recombination | C2–O4 0→1; both radicals paired → C2(=O3)(O4–H9)–C5 |

The confirmed target motif (chain, index 1, atoms 2–3–4–5) is `C–C(=O)–[OH]`, i.e. –CH₂–C(=O)OH on the chain; operations: 4 steps, 0 expansions, 0 supplies, 0 withdrawals. The final pool is the acid-ended fragment (mol_10: C2, O3, O4, C5, H9), the methyl-terminated chain fragment (mol_8: C1, H12), plus untouched O₂ (mol_2) and H₂O (mol_3).

## Mechanism in words

1. **Initiation, dark and thermal.** The O–O bond of the secondary hydroperoxide is the weak link (~40–45 kcal/mol); homolysis gives the caged pair [–CH(O•)– , •OH] (precedent R1 for an isolated linear secondary ROOH; nothing photochemical is required, consistent with `max_photons = 0`).
2. **β-Scission of the alkoxy radical.** The O3 unpaired electron pairs with the C1–C2 σ bond, giving the C2=O3 carbonyl and a chain radical at C1. Because C2 still carries its H, the product is a chain-end aldehyde, and one C–C bond of the original segment is severed — the acid carbon in the product has only one carbon neighbour, so a scission is unavoidable for a –C(=O)OH at this site.
3. **H transfer from the aldehyde to the adjacent radical.** C1• abstracts the aldehydic hydrogen, giving a –CH₃ terminus and the acyl radical –C(=O)•. This is a 1,2-H transfer within the original cage pair (the aldehydic C–H is weak), and it is the step that supplies the "extra" hydrogen that the methyl end needed while leaving C2 with none.
4. **Cage recombination with •OH.** The acyl radical combines with the •OH still carrying H9, forming C2–O4. Both oxygens of the hydroperoxide are thus retained: O3 becomes the carbonyl oxygen, and O4 (with its original hydrogen) becomes the acidic OH.

Net stoichiometry for the labelled window: –CH₂–CH(OOH)–CH₂– → –CH₂–C(=O)OH + CH₃– (one chain scission, no net O–O or C–H imbalance; the H on C2 ends on C1, the hydroperoxide H9 stays on the acid OH). O₂ and H₂O are spectators in this path.

## What was not verified, and legitimate alternatives

- The engine checks bond orders, electron bookkeeping and the declared target; it does **not** compute barriers. Steps 1 and 4 are the standard weak-bond homolysis and a barrierless radical–radical closure (analogous in kind to A4/R1), but I have not calculated an energy for β-scission (step 2) or for the 1,2-H transfer (step 3); the crowded 3-centre geometry of step 3 makes its barrier the least certain part of the sequence.
- **Competing O₂ chemistry is not excluded.** In air, the acyl radical of step 3 could instead add triplet O₂ (diffusion-controlled, cf. A6 for an acyl-radical + O₂ addition) to give –C(=O)OO•, then a peracid –C(=O)OOH (e.g. by H transfer from HO₂• or from a C–H), and finally the acid (peracid reduction/hydrolysis). That route needs additional H-donor/acceptor steps and was not run here; the engine did not test it and I make no claim about which is faster in the material. The chosen four-step path needs no O₂ or H₂O participation, so "humid air" acts only as a thermal, radical-initiating medium in this proposal.
- Radical-pair spin coupling after homolysis is unassigned by the engine (`spin coupling on 3,4 unassigned`); cage escape and spin statistics are not modelled, so the fraction of hydroperoxide that actually gives acid + methyl versus freely diffusing RO• + HO• remains open.
- Chain scission is part of the accepted route (the −CH₂–CH(OOH)–CH₂– window becomes an acid-ended chain plus a methyl-ended chain). The endpoint only required the acid to be on the chain; if a non-scission fate were demanded, this path would not serve.

<details>
<summary>Starting pool, declared endpoint and event ledger</summary>

### Starting pool

Submitted SMILES · `[*:1]CC(OO)C[*:2].O=O.O`

Mapped structures in the initial material pool

`*[CH2:1][CH:2]([O:3][O:4][H:9])[CH2:5]*`

`[O:6]=[O:7]` · X3Sigma_g-

`[O:8]([H:10])[H:11]`

### Modelling assumptions

The polyethylene chain is represented by an open -CH2-CH(OOH)-CH2- window with * continuations at both ends.

Humid air is taken to supply O2 and H2O; dark conditions mean no photoexcitation.

The requested carboxylic acid is recorded as a chain-bound -COOH group; its exact position and whether chain scission occurs are not fixed by the request.

### Declared endpoint

- chain · `C-C(=O)-[O&H1]`

### Event ledger

1. **Homolysis ↔ recombination** · Break O3–O4 · O3 unpaired e⁻ 0→1 · O4 unpaired e⁻ 0→1
2. **Radical 3-centre relay** · Break C1–C2 · C2–O3 1→2 · C1 unpaired e⁻ 0→1 · O3 unpaired e⁻ 1→0
3. **Radical 3-centre relay** · Form C1–H12 · C1 unpaired e⁻ 1→0 · C2 implicit H 1→0 · C2 unpaired e⁻ 0→1
4. **Homolysis ↔ recombination** · Form C2–O4 · C2 unpaired e⁻ 1→0 · O4 unpaired e⁻ 1→0

</details>
