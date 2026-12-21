# Case 65

[All questions](../README.md) · [Operation record](record.json)

**reported** · declared target matched · 12 requests

## Original question

Polystyrene is exposed to sunlight in air. Propose a plausible elementary pathway that forms a hydroperoxide group (C–OOH) on a backbone benzylic carbon, the carbon that carries the phenyl ring. The hydroperoxide must still be on the polystyrene chain at the end.

## Starting pool

Submitted SMILES · `[*:1]CC(c1ccccc1)[*:2].O=O`

Mapped structures in the initial material pool

`*[CH2:1][CH:2](*)[c:3]1[cH:4][cH:5][cH:6][cH:7][cH:8]1`

`[O:9]=[O:10]` · X3Sigma_g-

### Modelling assumptions

The polystyrene is represented as a regular head-to-tail linear chain, with one -CH2-CH(Ph)- repeat and open polymer continuations.

Sunlight is treated as illumination without a finite photon dose.

Air supplies triplet molecular oxygen; no bulk water phase is asserted.

The required hydroperoxide is formed by replacing a benzylic backbone C-H hydrogen with C-OOH; unspecified byproducts and subsequent photochemistry are free.

## Retained pathway

![Retained steps](path.svg)

Each row shows the participating species. The engine checked these edits against the material pool. It did not establish kinetics, chemical preference or agreement with the original question.

1. **Homolysis ↔ recombination** · C2 implicit H 1→0 · C2 unpaired e⁻ 0→1 · H19 unpaired e⁻ 0→1

2. **Homolysis ↔ recombination** · Form C2–O9 · O9–O10 2→1 · C2 unpaired e⁻ 1→0 · O10 unpaired e⁻ 0→1 · O9–O10 triplet→∅

3. **Radical 3-centre relay** · Form O10–H20 · O10 unpaired e⁻ 1→0 · C15 implicit H 1→0 · C15 unpaired e⁻ 0→1

4. **Homolysis ↔ recombination** · Form C15–H19 · C15 unpaired e⁻ 1→0 · H19 unpaired e⁻ 1→0

### Declared endpoint

- chain · `[C&X4](-[O&X2]-[O&X2&H1])(-c)(-[C&X4])-[C&X4]`

## Computation

no new calculation

## First answer

## Verified pathway: benzylic hydroperoxide on polystyrene

The engine accepted four elementary steps on the numbered pool and confirmed the target: a backbone carbon C2 that carries the phenyl ring now bears a hydroperoxide, **C2–O9–O10–H20**, while remaining bonded to both chain neighbours C1 and C16. The chain is retained.

### Steps as executed

1. **Photoinitiation — benzylic C–H homolysis**\
   C2–H was homolysed to give the backbone benzylic radical C2• and H• (H19). One photon was recorded as a hypothesis.\
   *Engine facts:* bond C2–H 1→0; unpaired electrons on C2 and H19 0→1.

2. **O₂ addition to the benzylic radical**\
   Triplet O₂ added to C2• to form the polymer peroxyl radical.\
   *Engine facts:* new C2–O9 bond; O9–O10 becomes single; C2 unpaired 1→0; O10 carries the remaining unpaired electron. This is the standard autoxidation propagation step.

3. **Intramolecular H transfer to the peroxyl radical**\
   The terminal peroxyl oxygen O10• abstracted a benzylic hydrogen (H20) from the neighbouring repeat unit C15–H, giving the hydroperoxide O10–H20 and a radical at C15.\
   *Engine facts:* O10–H20 formed; C15–H broken; unpaired electron moves from O10 to C15.\
   The sampled O10···C15 distance was 2.87–3.22 Å, consistent with a geometrically accessible intramolecular transfer in a six-membered arrangement; no barrier is claimed.

4. **Radical termination**\
   The H• atom (H19) from step 1 recombined with the C15• radical to restore C15–H19.\
   *Engine facts:* C15–H19 formed; unpaired electrons on C15 and H19 1→0. The final molecule is a single closed-shell polystyrene chain bearing C2–OOH.

### What was confirmed

- Endpoint check matched the required motif `[C&X4](-[O&X2]-[O&X2&H1])(-c)(-[C&X4])-[C&X4]` at atoms **1, 2, 3, 9, 10, 16**.
- Hydroperoxide remains on the polystyrene chain; chain open sites s1 and s2 are preserved.
- Operations: **4 committed steps, 1 chain expansion, 0 supplies, 0 withdrawals, 0 rejected step checks**.
- Photon accounting: 1 photon recorded under unlimited illumination (sunlight); absorption not verified.

### Chemical caveats and unchecked points

- Step 1 is a **simplified photoinitiation**. Real polystyrene photo-oxidation often starts from trace chromophores, impurities, or excited-state/charge-transfer routes; direct benzylic C–H homolysis by sunlight is a hypothesis the engine did not verify. Excited-state accessibility and spin coupling after homolysis are unverified.
- The O₂ addition step uses triplet O₂; the engine checks electron bookkeeping but does not calculate spin-allowed pathways or surface crossings.
- Step 3 is modelled as a radical 3-centre relay; the distance sample is geometric only, not a barrier. In a real polymer film, intermolecular H abstraction from another chain competes.
- Step 4 is one plausible termination choice. In air, H• could instead be trapped by O₂ to give HOO•, and cage escape could lead to other products; the engine did not exclude these alternatives.
- No local DFT, barrier heights, or kinetic rankings were computed; the pathway is structurally and electron-bookkeeping verified, not kinetically proven.
