# Case 13

[All questions](../README.md) · [Operation record](record.json)

**reported** · declared target matched · 5 requests

## Original question

Consider poly(vinyl acetate) (PVAc) heated in the dark without oxygen or added reagents. Propose a plausible elementary pathway that releases a free, closed-shell acetic acid molecule and leaves an unsaturation on the polymer backbone.

## Starting pool

Submitted SMILES · `*[CH2:1][CH:2]([O:3][C:4](=[O:5])[CH3:6])[CH2:7][CH:8]([O:9][C:10](=[O:11])[CH3:12])*`

Mapped structures in the initial material pool

`*[CH2:1][CH:2]([O:3][C:4](=[O:5])[CH3:6])[CH2:7][CH:8](*)[O:9][C:10](=[O:11])[CH3:12]`

### Modelling assumptions

PVAc is treated as a regular linear chain and the written window contains two consecutive vinyl acetate repeat units with open continuations at both ends.

The dark, oxygen-free thermal conditions are taken as strictly thermal (no photons) and without external oxidants, acids, bases or other reagents.

The proposed elementary pathway is an intramolecular six-membered cyclic beta-H transfer/elimination in which a backbone CH hydrogen is transferred to the leaving acetate oxygen while the backbone C–O bond is broken.

Other possible thermal PVAc pathways and subsequent reactions of the resulting alkene are not required endpoints and are left open.

## Retained pathway

![Retained steps](path.svg)

Each row shows the participating species. The engine checked these edits against the material pool. It did not establish kinetics, chemical preference or agreement with the original question.

1. **6-centre cyclic concerted** · Break C2–O3 · C2–C7 1→2 · O3–C4 1→2 · C4–O5 2→1 · Form O5–H13 · C7 implicit H 2→1

### Declared endpoint

- free · `CC(=O)O`
- cleaved · `[C;X4;H1:1]-[O;X2:2]`
- chain · `[C&H1]=[C&H1]`

## Computation

no new calculation

## First answer

**Outcome: pathway confirmed (1 elementary step, 0 withdrawals, 0 rejected checks).**

**Proposed step** — an intramolecular six‑centre cyclic β‑elimination (concerted, closed‑shell singlet on both sides), executed with `primitive.cyclic_6center`:

| Bond | Change |
|---|---|
| C7–H13 (H13 = H on C7) | 1 → 0 (transferred) |
| O5···H13 | 0 → 1 (new bond) |
| C4–O5 (carbonyl) | 2 → 1 |
| O3–C4 | 1 → 2 |
| C2–O3 (ester C–O) | 1 → 0 (cleaved) |
| C2–C7 (backbone) | 1 → 2 |

So the carbonyl oxygen O5 of the pendant acetate abstracts a β‑hydrogen from the neighbouring backbone CH₂ (C7), the ester bond to the backbone (C2–O3) breaks, and the alkoxy oxygen O3 becomes the carbonyl of the departing acid.

**Verified endpoint (confirm_path, path_id bdfc6cec0e48)**
- *cleaved*: bond 2–3 (C2–O3) is gone entirely — matched.
- *chain*: [C&H1]=[C&H1] at atoms 2–7 — the backbone now carries –CH=CH–.
- *free*: one molecule of CC(=O)O (atoms 3,4,5,6 + H13) present after, absent before; C4(=O3)(O5–H)(CH₃), neutral, closed shell — matched, linked to step 1.
- Chain retention: both polymer continuation sites survive (s1 on atom 1, s2 on atom 8); the polymer stayed one connected molecule (1 → 2 molecules overall, only the acetate leaving). Charge 0 → 0, unpaired electrons 0 → 0, element counts C₈H₁₂O₄ unchanged.

**What this is and is not**
- It is one engine‑checked elementary step: connectivity, valences, electron and charge bookkeeping and the declared structural targets all pass.
- The barrier was **not** calculated here; plausibility rests on the known thermal behaviour of PVAc (concerted ester β‑elimination giving acetic acid and backbone polyene) and on the sampled geometry being compatible with a six‑membered TS (O5···C7 ~3.3 Å min). No DFT job was run, so relative rates against alternatives are unranked.
- Alternatives were not excluded: β‑H transfer from the other neighbour (C1) would give the same motif at the other side, the second repeat unit's acetate is equivalent by symmetry, and radical (homolytic) routes were not tested. A calculation on models or a barrier comparison would be needed to prefer one.
- Minor wording note: the recorded assumption text called the proton acceptor the "leaving acetate oxygen"; the verified step shows the acceptor is the carbonyl oxygen O5, while the former alkoxy oxygen O3 becomes the new carbonyl. The chemistry itself is unchanged.
