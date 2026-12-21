# Case 43

[All questions](../README.md) · [Operation record](record.json)

**reported** · declared target matched · 11 requests

## Original question

1,4-Polybutadiene, repeating unit –CH2–CH=CH–CH2–, is in contact with a trace of acetic acid, in the dark, under anaerobic conditions. Propose a plausible elementary pathway in which acetic acid catalyzes chain scission of the polybutadiene backbone.

## Starting pool

Submitted SMILES · `[*:1]CC=CC[*:2].CC(=O)O`

Mapped structures in the initial material pool

`*[CH2:1][CH:2]=[CH:3][CH2:4]*`

`[CH3:5][C:6](=[O:7])[O:8][H:9]`

### Modelling assumptions

The polymer is treated as an ideal regular linear 1,4-polybutadiene chain; the cis/trans geometry of its internal double bond is unspecified and does not affect the required chain-scission topology.

Acetic acid is a neutral closed-shell molecule present only in trace amount and is treated as a regenerated catalyst.

Because the system is dark and anaerobic, no photochemical initiation or O2/ROO• pathway is included.

The exact congruent backbone C–C bond that breaks is not fixed; the required endpoint is loss of backbone C–C connectivity.

## Retained pathway

![Retained steps](path.svg)

Each row shows the participating species. The engine checked these edits against the material pool. It did not establish kinetics, chemical preference or agreement with the original question.

1. **Closed-shell 3-centre relay** · C2–C3 2→1 · Form C2–H9 · Break O8–H9 · C3 charge 0→1 · O8 charge 0→-1

2. **Heterolysis ↔ coordination** · Break C1–C2 · C2–C3 1→2 · C1 charge 0→1 · C3 charge 1→0

3. **Closed-shell 3-centre relay** · C1–C13 1→2 · Form O8–H18 · C1 charge 1→0 · O8 charge -1→0 · C13 implicit H 2→1

### Declared endpoint

- cleaved · `[CH2:1]-[C:2]`
- present · `CC(=O)O`

## Computation

no new calculation

## First answer

A bookkeeping-verified ionic pathway was built and confirmed for this pool: acetic acid protonates a backbone double bond, a carbocation undergoes β-scission of the C1–C2 backbone bond, and acetate regenerates acetic acid by eliminating a β-H. The engine confirmed the declared endpoint: cleavage of the `[CH2:1]-[C:2]` backbone bond and retention/regeneration of neutral acetic acid, `CC(=O)O`.

**Verified elementary steps**

1. **Protonation of the backbone alkene.** Acetic acid O8–H9 transfers H9 to backbone carbon C2 while the C2=C3 π bond is reduced. Electron rearrangement places the positive charge on C3.\
   - Verified changes: C2–C3 order 2→1, C2–H9 formed, O8–H9 broken, C3 charge → +1, O8 charge → −1.\
   - This gives a secondary carbocation/acetate ion pair; it is not treated as a free ion.

2. **β-Scission / chain cleavage.** The C1–C2 σ bond is broken, and the electron pair forms the C2=C3 π bond, neutralizing C3 and leaving C1 as a carbocation.\
   - Verified changes: C1–C2 1→0, C2–C3 1→2, C1 charge → +1, C3 charge → 0.\
   - This is the actual backbone scission: C1 and C2 end in different fragments.

3. **Catalyst regeneration and carbocation termination.** Acetate O8 abstracts a β-H from C13 of the C1-bearing fragment; the C13–H electrons form C1=C13, neutralizing C1 and restoring neutral acetic acid.\
   - Verified changes: C1–C13 1→2, C13–H broken, O8–H formed, C1 charge → 0, O8 charge → −1→0.\
   - The H transferred from C13 replaces the H originally delivered from acetic acid to C2, so acetic acid is regenerated.

**Net result:** one backbone C1–C2 bond is broken, producing two neutral alkene-terminated chain fragments while acetic acid is restored. The operation count was 3 accepted steps, 2 chain expansions, 0 supplies, 0 withdrawals, and 0 rejected step checks. `confirm_path` reported endpoint verified: `broken_bond [1,2]` for the required cleavage and `CC(=O)O` present before and after.

**Limits and uncertainty:** the engine verified bond/charge/radical bookkeeping and the declared structural target, not kinetics or barriers. No DFT or solvent model was run. In particular, protonation by trace weak acetic acid in a hydrocarbon medium is expected to depend strongly on tight ion-pair stabilization; if separated ions are poorly stabilized, an assisted or higher-barrier route would be needed. The pathway therefore establishes a bookkeeping-valid ionic mechanism for the requested scission, not a demonstrated low-barrier process under the stated dark, anaerobic conditions.
