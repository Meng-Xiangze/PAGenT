# Case 83

[All questions](../README.md) · [Operation record](record.json)

**reported** · declared target matched · 5 requests

## Original question

Consider a polylactic acid (PLA) chain with a carboxylic acid chain end (–COOH), in contact with superoxide anion (O₂•⁻). Superoxide anion is in unlimited supply. Propose a plausible elementary pathway that forms the hydroperoxyl radical (HOO•). The hydroperoxyl radical must be present at the end.

## Starting pool

Submitted SMILES · `*OC(C)C(=O)O.[O-][O]`

Mapped structures in the initial material pool

`*[O:1][CH:2]([CH3:3])[C:4](=[O:5])[O:6][H:9]`

`[O-:7][O:8]`

### Modelling assumptions

The PLA is represented by one lactic-acid repeat unit at the carboxylic-acid chain end, with an open continuation (*) toward the rest of the polymer.

The terminal carboxylic acid O-H is the proton donor; superoxide is the base.

The hydroperoxyl radical is represented as neutral HOO• by [OH][O].

Superoxide anion is available in unlimited supply, as stated in the question.

## Retained pathway

![Retained steps](path.svg)

Each row shows the participating species. The engine checked these edits against the material pool. It did not establish kinetics, chemical preference or agreement with the original question.

1. **Closed-shell 3-centre relay** · Break O6–H9 · Form O7–H9 · O6 charge 0→-1 · O7 charge -1→0

### Declared endpoint

- present · `[OH][O]`

## Computation

no new calculation

## First answer

**Confirmed pathway.** The verified route is a single intermolecular proton transfer from the terminal carboxylic-acid group of the PLA chain to superoxide anion.

- **Reactants in the pool:** PLA carboxylic-acid chain end with terminal O6–H9 (atom 9 is the explicit acidic hydrogen) and superoxide O7–O8, where O7 carries formal charge −1 and O8 carries one unpaired electron.
- **Elementary step:** `primitive.polar_3center_relay` (forward), with O7 as the acceptor of the proton (a = 7), H9 as the transferring hydrogen (b = 9), and O6 as the donor oxygen (c = 6).
- **Verified bond changes:** O6–H9 is broken (order 1 → 0) and O7–H9 is formed (order 0 → 1).
- **Charge and electron bookkeeping:** O7 changes from charge −1 to 0; O6 changes from 0 to −1. The single unpaired electron stays on O8, and total charge and electron count are conserved.
- **Products:** neutral HOO• (O7–O8 with the radical on O8, represented as `[OH][O]`) plus a PLA-chain carboxylate at the former acid end (O6 bearing charge −1).

**Result:** One accepted step; confirm_path verified that the required hydroperoxyl radical is present at the endpoint. No withdrawals or rejected steps occurred.

**Caveats:** The engine verified the bond changes, electron bookkeeping, charge balance, and endpoint connectivity; it did not calculate a barrier. This is a plausible minimal acid–base step: superoxide is a strong base, so direct proton abstraction from a carboxylic acid is chemically reasonable. This route does not by itself rule out relay-assisted proton transfer or other competing reactions in the medium. The PLA was represented by the lactic-acid repeat unit at the carboxylic-acid end; the polymer continuation was retained.
