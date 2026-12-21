# Case 31

[All questions](../README.md) · [Operation record](record.json)

**reported** · declared target matched · 9 requests

## Original question

Consider poly(butylene adipate-co-terephthalate) (PBAT) undergoing hydrolysis in alkaline aqueous solution. Propose a plausible sequence of elementary reactions that cleaves one backbone ester linkage.

## Starting pool

Submitted SMILES · `[*]OCCCCOC(=O)CCCCC(=O)[*].[OH-].O`

Mapped structures in the initial material pool

`*[O:1][CH2:2][CH2:3][CH2:4][CH2:5][O:6][C:7](=[O:8])[CH2:9][CH2:10][CH2:11][CH2:12][C:13](*)=[O:14]`

`[O-:15][H:17]`

`[O:16]([H:18])[H:19]`

### Modelling assumptions

A representative PBAT backbone segment is modeled locally as a butylene adipate window; the polymer is a random co-polyester, so this window is not asserted to repeat regularly throughout the whole chain.

Alkaline aqueous solution is represented by explicit hydroxide plus water as the medium.

The requested event is one ester hydrolysis; other backbone linkages and the rest of the chain are left unchanged.

The directly implied products are a backbone carboxylate and a backbone alcohol, though no named product was requested.

No temperature, illumination, or additional catalyst was specified.

## Retained pathway

![Retained steps](path.svg)

Each row shows the participating species. The engine checked these edits against the material pool. It did not establish kinetics, chemical preference or agreement with the original question.

1. **Closed-shell 3-centre relay** · C7–O8 2→1 · Form C7–O15 · O8 charge 0→-1 · O15 charge -1→0

2. **Closed-shell 3-centre relay** · Break O6–C7 · C7–O8 1→2 · O6 charge 0→-1 · O8 charge -1→0

3. **Closed-shell 3-centre relay** · Form O6–H17 · Break O15–H17 · O6 charge -1→0 · O15 charge 0→-1

### Declared endpoint

- cleaved · `[O;D2:1]-[C;D3:2](=O)`

## Computation

no new calculation

## First answer

A plausible alkaline-hydrolysis sequence for one PBAT backbone ester linkage was built and structurally confirmed with the engine.

**Verified pathway** (`path_id` 98dacfdc2eac; three elementary steps)

1. **Hydroxide attack on the ester carbonyl**\
   Hydroxide O15 attacks carbonyl carbon C7. The C7=O8 double bond becomes C7–O8 single, forming a tetrahedral oxyanion intermediate with O8 formal charge −1 and O15 neutral.

2. **Collapse of the tetrahedral intermediate**\
   The C7–O8 bond reforms as a double bond while the backbone ester C7–O6 bond breaks. This is the actual backbone cleavage: O6 becomes a polymeric alkoxide and the carbonyl-containing fragment becomes a carboxylic acid.

3. **Proton transfer**\
   The proton H17 transfers from the carboxylic acid oxygen O15 to alkoxide O6, giving the neutral alcohol terminus on O6 and a carboxylate on O15.

**Net structural result**

- One backbone ester C–O linkage, specifically atom pair **6–7**, is broken.
- The products are a chain-end alcohol fragment (`mol_7`) and a carboxylate-terminated fragment (`mol_8`).
- The original hydroxide oxygen O15 is retained in the carboxylate product.
- Charge and atom balances remain correct; no radicals or extra intermediates remain in the final pool.

**Engine record and scope**

- Confirmed cleavage: `[O;D2:1]-[C;D3:2](=O)` via broken bond **6–7**.
- Operations: **3 committed steps, 0 expansions, 0 supplements, 0 withdrawals.**
- No step proposal was rejected.

The proton transfer was represented as a direct acid–base step between the carboxylic acid and alkoxide; it is strongly favored and consistent with alkaline water. In real aqueous solution, solvent-assisted proton relays are likely, and I did not test that alternative or calculate barriers. The model is a local butylene-adipate ester window of random PBAT and does not assert that all polymer linkages or terephthalate esters follow the identical local path. The engine verifies connectivity and electron accounting, not transition-state barriers or tetrahedral-intermediate lifetime.
