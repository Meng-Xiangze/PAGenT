# Case 16

[All questions](../README.md) · [Operation record](record.json)

**reported** · declared target matched · 20 requests

## Original question

Poly(ethylene oxide) (PEO), repeating unit –CH2CH2–O–, undergoes inert thermal pyrolysis under nitrogen, with no O2 and no irradiation. Propose a plausible elementary pathway that leads to chain scission and forms an aldehyde chain end on the PEO fragments.

## Starting pool

Submitted SMILES · `[*:1]CCO[*:2]`

Mapped structures in the initial material pool

`*[CH2:1][CH2:2][O:3]*`

### Modelling assumptions

The request is for a plausible elementary pathway, not a unique experimentally proven mechanism; backbone radical beta-scission is offered as one feasible oxygen-free route.

Nitrogen is treated only as an inert atmosphere and is not incorporated; no O2, water, catalyst, or irradiation is supplied.

The PEO window is the shortest regular repeat with open chain continuations; its actual degree of polymerization and end groups are unspecified.

An aldehyde chain end is interpreted as a terminal formyl group, -CH=O, attached to a PEO fragment.

## Retained pathway

![Retained steps](path.svg)

Each row shows the participating species. The engine checked these edits against the material pool. It did not establish kinetics, chemical preference or agreement with the original question.

1. **Homolysis ↔ recombination** · Break C7–O9 · C7 unpaired e⁻ 0→1 · O9 unpaired e⁻ 0→1

2. **Radical 3-centre relay** · Form C7–H10 · C4 implicit H 2→1 · C4 unpaired e⁻ 0→1 · C7 unpaired e⁻ 1→0

3. **Radical 3-centre relay** · C4–O6 1→2 · Break O6–C8 · C4 unpaired e⁻ 1→0 · C8 unpaired e⁻ 0→1

### Declared endpoint

- cleaved · `[C&H2:1]-[O:2]`
- chain · `[O&H0]-[#6]-[C&X3&H1]=[O&H0]`

## Computation

no new calculation

## First answer

## Proposed pathway (verified, `path_id 34c52a55f5f3`)

The window used is three PEO repeats, `…–C1H₂–C2H₂–O3–C5H₂–C4H₂–O6–C8H₂–C7H₂–O9–…`, with open polymer continuations at C1 (`s1`) and O9 (`s4`). All three steps are thermal radical steps: dark, no O₂, no photons, no charges, no added supply.

| step | rule | verified atom change |
|---|---|---|
| 1 | homolysis / recombination (forward) | backbone **C7–O9 1→0**; C7 and O9 each gain one unpaired electron. One chain becomes two fragments: a chain-bearing alkoxy radical `…–O9•` and a chain radical `…–O4H₂–C7H₂•` |
| 2 | radical 3-centre relay | **C7···H10–C4**: the H that was on C4 (a CH₂ α to the ether oxygen O6) transfers to C7 through a 5-membered TS (sampled C4···C7 3.08–3.12 Å). C7 closes as a methyl ether end; the radical lands on C4, which now carries **one** hydrogen (α-oxy radical) |
| 3 | radical 3-centre relay | β-scission **C4–O6 1→2, O6–C8 1→0**, unpaired electron moved to C8. The chain splits again |

**Products after step 3**

- `mol_5`: ‹chain›–C1H₂–C2H₂–O3–C5H₂–**C4H=O6** — the PEO fragment carrying an aldehyde terminus, still attached to the polymer continuation at C1. This is the chain-end formyl group: atoms [3,4,5,6] = `O–C–CH=O` match `[O&H0]-[#6]-[C&X3&H1]=[O&H0]`.
- `mol_6`: H₃C–CH₂• (ethyl radical, C8 radical, C7 became CH₃ via H10).
- `mol_3`: `…–O9•`, the alkoxy chain-end radical.
- **Scission**: bond [6,8] = O6–C8, a backbone CH₂–O bond, ends with no bond at all (`cleaved` matched, step 3).

confirm_path returned **confirmed**: cleaved bond [6,8] linked to step 3, chain motif [3,4,5,6] linked to steps 1–3, no unlinked cleavages. Operations: **3 steps, 2 chain expansions, 0 supplies, 1 withdrawal**.

## How to read the result

- The mechanism is initiation → hydrogen relocation → β-scission of an α-oxy radical, the standard oxygen-free route by which a PEO backbone radical converts an ether C–O bond into a carbonyl plus a new chain end. The aldehyde is genuine: the formyl carbon is a chain CH₂ that first lost one hydrogen (step 2) and then had its O–C neighbour become its C=O (step 3), so it still carries exactly one H.
- **What was withdrawn vs. rejected**: my first construction cleaved C1–C2 in step 1, which left the aldehyde on the small molecule CH₃OCH₂CHO with no polymer continuation; confirm_path rejected that endpoint (`endpoint_not_met`, chain motif not on a chain). I withdrew those three accepted steps (`withdraw_steps k=1`, a withdrawal, not a rejection of the individual steps) and rebuilt the pathway from the other end of the chain so the aldehyde sits on the fragment that retains the chain continuation.
- **Unchecked / uncertain**: no barriers were computed (no local DFT run, no TS search), so ordering and rates are not established; the engine verified connectivity, electron and charge bookkeeping and the declared targets only. Radical-pair spin coupling is unassigned; nothing here excludes alternative channels (e.g. direct C–C homolysis followed by unzipping to formaldehyde, or molecular six-centre eliminations). Termination is untested — O9• and the ethyl radical are left as persistent radicals; recombination of O9• with C8• to an ethyl ether end would be an obvious additional step I did not commit. The pool is treated as a neutral melt/gas model; no ionic or medium-stabilised route was examined.
