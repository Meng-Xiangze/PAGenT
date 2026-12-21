# Case 83

[All questions](../README.md) · [Operation record](record.json)

**reported** · declared target matched · 5 requests

## Original question

Consider a polylactic acid (PLA) chain with a carboxylic acid chain end (–COOH), in contact with superoxide anion (O₂•⁻). Superoxide anion is in unlimited supply. Propose a plausible elementary pathway that forms the hydroperoxyl radical (HOO•). The hydroperoxyl radical must be present at the end.

## Starting pool

Submitted SMILES · `CC(O*)C(=O)O.[O-][O]`

Mapped structures in the initial material pool

`*[O:3][CH:2]([CH3:1])[C:4](=[O:5])[O:6][H:9]`

`[O-:7][O:8]`

### Modelling assumptions

The polymer tacticity is unspecified, so the depicted lactyl residue has no specified stereochemistry.

Only the terminal lactyl residue bearing the –COOH end is shown explicitly; the open site at the alkoxy oxygen continues into the rest of the PLA chain.

Superoxide anion is supplied in unlimited amount, as stated by the user.

The proton transferred to superoxide comes from the clearly indicated carboxylic acid O–H group.

## Retained pathway

![Retained steps](path.svg)

Each row shows the participating species. The engine checked these edits against the material pool. It did not establish kinetics, chemical preference or agreement with the original question.

1. **Closed-shell 3-centre relay** · Break O6–H9 · Form O7–H9 · O6 charge 0→-1 · O7 charge -1→0

### Declared endpoint

- free · `[OH][O]`
- cleaved · `[O:1][H:2]`

## Computation

no new calculation

## First answer

## Mechanism: proton transfer from the –COOH end to O₂•⁻

**Verified elementary step (step 1, accepted; path `278f06156950` confirmed)**

Starting pool (after `define_structure`):
- mol_1 = `CC(O*)C(=O)O` — the terminal lactyl residue with the –COOH end; atoms C1, C2, O3 (open site s1 into the rest of the chain), C4, O5 (=O), O6, H9 (the carboxylic O–H).
- mol_2 = `[O-][O]` — superoxide, O7 (charge −1) – O8 (one unpaired electron).

The single committed step was `primitive.polar_3center_relay` in the **reverse** direction with roles **a = O6, b = H9, c = O7**:

| Change | Before → after |
|---|---|
| O6–H9 σ bond | 1 → 0 (broken) |
| O7–H9 σ bond | 0 → 1 (formed, intermolecular) |
| O6 formal charge | 0 → −1 |
| O7 formal charge | −1 → 0 |
| O8 unpaired electrons | 1 → 1 (unchanged) |

Electron bookkeeping: a lone pair on the anionic O7 of superoxide takes the proton H9 while the O6–H9 σ pair stays on O6. The total charge is conserved (−1 → −1) and the single radical on O8 is carried through untouched, so the product on those three atoms is neutral H–O7–O8•, i.e. the hydroperoxyl radical HOO•.

**Products in the final pool**
- mol_3: `CC(O*)C(=O)[O-]` — the PLA chain is retained intact (same three carbons, same backbone, open site s1 at O3 unaltered); only the carboxylic O6 lost its hydrogen and became a carboxylate with charge −1. No main-chain bond or ester linkage was touched.
- mol_4: H–O7–O8•, atoms 7, 8, 9 — the hydroperoxyl radical, present at the end (confirmed as a *net* product: count 0 before, 1 after).

**confirm_path result**: both endpoint requirements matched — the required O–H cleavage (atoms 6, 9, step 1) and the free product `[OH][O]` (atoms 7, 8, step 1); no operations rejected, no withdrawals, one committed step, and the cleavage is linked to the product step.

**Chemical context and caveats**
- This is the acid–base component of the classic HO₂•/O₂•⁻ couple: donating a proton to superoxide gives HOO• directly. No second proton donor, water relay, or light is needed; the pool contained no water or other donor, and the proton comes from the clearly indicated carboxylic O–H. Because the partner is a small anion with a localized lone pair and the proton sits on an exposed O–H, a direct 3-centre (roughly collinear O···H···O) transfer is the economical route; a solvent relay (which would require an H-bond donor/acceptor shuttle) is not required here.
- The engine verified bonds, charge/radical bookkeeping and the declared target only. No barrier was computed, and I make no quantitative kinetic claim; in water the pKa match (HO₂• ≈ 4.8 vs. a carboxylic acid ≈ 4–5) puts this near thermoneutral, and it could also be formulated with the help of solvent, which the pool does not contain.
- Unchecked: whether a competing outer-sphere electron transfer (carboxylate → O₂•⁻ giving O₂²⁻/HO₂⁻ chemistry) or a follow-on HOO• reaction (e.g. H-abstraction from the chain) occurs — those were not requested and were not run.
