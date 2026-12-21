# Case 10

[All questions](../README.md) · [Operation record](record.json)

**reported** · declared target matched · 9 requests

## Original question

A hydroxyl-terminated polylactic acid chain undergoes thermal depolymerization without added reagents. Propose a plausible reaction pathway that releases lactide.

## Starting pool

Submitted SMILES · `[OH][CH](C)C(=O)O[CH](C)C(=O)O[CH](C)C(=O)*`

Mapped structures in the initial material pool

`*[C:14]([CH:12]([O:11][C:9]([CH:7]([O:6][C:4]([CH:2]([O:1][H:16])[CH3:3])=[O:5])[CH3:8])=[O:10])[CH3:13])=[O:15]`

### Modelling assumptions

The polymer is a linear PLA chain with a terminal hydroxyl on a CH(CH3) end; the far end is left as an open continuation because the user did not specify it.

The depolymerization is thermal and without added reagents; no solvent, catalyst, or oxygen supply is assumed.

The released lactide is the cyclic dimer of lactic acid.

A plausible pathway is intramolecular backbiting by the terminal hydroxyl onto a chain ester carbonyl, with scission of the ester bond connecting the two-unit lactide segment to the remaining chain.

## Retained pathway

![Retained steps](path.svg)

Each row shows the participating species. The engine checked these edits against the material pool. It did not establish kinetics, chemical preference or agreement with the original question.

1. **4-centre cyclic concerted** · Form O1–C9 · Break O1–H16 · C9–O10 2→1 · Form O10–H16

2. **4-centre cyclic concerted** · C9–O10 1→2 · Break C9–O11 · Break O10–H16 · Form O11–H16

### Declared endpoint

- free · `CC1OC(=O)C(C)OC1=O`
- cleaved · `[C:1](=[O])-[O:2]`

## Computation

no new calculation

## First answer

## Plausible thermal pathway

**Two-step intramolecular backbiting by the terminal –OH**, with no added reagent, catalyst, solvent, or light. All steps are formal closed-shell, neutral processes.

1. **Nucleophilic addition / proton transfer to form a tetrahedral intermediate**
   - Terminal hydroxyl oxygen **O1–H16** attacks the ester carbonyl carbon **C9** of the second lactate repeat.
   - **O1–C9** forms; **O1–H16** breaks.
   - The **C9=O10** π bond is reduced to a single bond and **H16** moves to **O10**.
   - Result: neutral tetrahedral intermediate at C9 with **O1, O10–H16, O11, and C7** attached; the new O1–C9 bond already defines the six-membered lactide ring skeleton.

2. **Tetrahedral collapse / lactide release**
   - **C9–O10** reforms the carbonyl double bond.
   - **O10–H16** breaks and **O11–H16** forms.
   - **C9–O11** cleaves, freeing the ring.
   - Result: released **lactide**, `CC1OC(=O)C(C)OC1=O` (atoms 1–10), and a shortened chain bearing regenerated terminal hydroxyl **O11–H16** at C12 and retaining its open continuation.

## Verification

`confirm_path` succeeded for path `6164928fadc6`:
- **Free lactide** matched, 0 before → 1 after, atoms **1–10**.
- **Required ester C–O cleavage** matched as **C9–O11**, formed in step 2.
- Both accepted steps feed the product; no unlinked cleavage or photon step.

Operation counts: **2 accepted steps, 0 expansions, 0 supplements, 1 withdrawal, 0 rejected step checks**. The withdrawal discarded an uncommitted one-step substitution proposal; it was not an engine rejection.

## Limitations

The engine verifies connectivity, electron bookkeeping, and declared targets—not thermal accessibility. No barrier was calculated: step 1 is a four-centre proton-coupled addition, and sampled reactant conformers place O1 and C9 as far as ~4.6 Å apart, so folding is required and the barrier could be substantial. Step 2 samples O10···O11 at ~2.25 Å, which is geometrically reasonable. Stereochemistry of the released lactide was not specified or checked, and alternative pathways such as radical chain scission or catalyzed depolymerization were not tested.
