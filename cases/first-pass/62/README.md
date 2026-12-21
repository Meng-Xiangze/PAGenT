# Case 62

[All questions](../README.md) · [Operation record](record.json)

**reported** · declared target matched · 12 requests

## Original question

Poly(vinyl chloride) (PVC), repeating unit –CH2–CHCl–, is irradiated with UV light under nitrogen, with no O2. Propose a plausible elementary pathway that releases hydrogen chloride (HCl) and leaves a C=C bond on the PVC backbone.

## Starting pool

Submitted SMILES · `[*]CC(Cl)[*]`

Mapped structures in the initial material pool

`*[CH2:1][CH:2](*)[Cl:3]`

### Modelling assumptions

The polymer is treated as a regular, linear PVC chain; the written unit is one representative repeat with open continuation ports.

Nitrogen is inert and no oxygen-containing species participate.

The UV wavelength and photon dose are unspecified; a small finite photon dose is assumed for initiation.

Tacticity, chain length, and end groups are unspecified.

## Retained pathway

![Retained steps](path.svg)

Each row shows the participating species. The engine checked these edits against the material pool. It did not establish kinetics, chemical preference or agreement with the original question.

1. **Homolysis ↔ recombination** · Break C2–Cl3 · C2 unpaired e⁻ 0→1 · Cl3 unpaired e⁻ 0→1

2. **Radical 3-centre relay** · Form Cl3–H7 · Cl3 unpaired e⁻ 1→0 · C6 implicit H 2→1 · C6 unpaired e⁻ 0→1

3. **Radical 3-centre relay** · Break Cl4–C5 · C5–C6 1→2 · Cl4 unpaired e⁻ 0→1 · C6 unpaired e⁻ 1→0

4. **Homolysis ↔ recombination** · Form C2–Cl4 · C2 unpaired e⁻ 1→0 · Cl4 unpaired e⁻ 1→0

### Declared endpoint

- cleaved · `[C&H1:1]-[Cl:2]`
- chain · `[C&H1]=[C&H1]`
- free · `[H]Cl`

## Computation

no new calculation

## First answer

## Plausible pathway: photon-initiated radical dehydrochlorination

A four-step radical chain-cycle is sufficient. It uses one neighbouring repeat unit as the dehydrochlorinated target while a second unit acts as the UV-sensitive radical source and is restored at the end.

### Verified elementary steps

1. **UV-induced C–Cl homolysis**
   - One photon is recorded as absorbed.
   - `C2–Cl3` bond order 1 → 0.
   - Products: backbone radical at `C2` and chlorine radical `Cl3•`.
   - Rule: `primitive.homolysis_recombination`, forward.

2. **Chlorine-radical hydrogen abstraction**
   - `Cl3•` abstracts `H7` from the adjacent backbone `CH2` carbon `C6`.
   - Formed `Cl3–H7` (hydrogen chloride); broke `C6–H7`.
   - `C6` becomes a carbon-centred radical; its hydrogen count goes 2 → 1.
   - Rule: `primitive.radical_3center_relay`, forward.

3. **β-Elimination of chlorine to form the C=C bond**
   - The `C6` radical supplies the electron that pairs with the adjacent `C5–Cl4` bond electrons.
   - `C5–C6` bond order 1 → 2, forming the backbone π bond.
   - `C5–Cl4` breaks and releases `Cl4•`.
   - Both `C5` and `C6` now carry one hydrogen, giving the verified backbone motif `[C&H1]=[C&H1]`.
   - Rule: `primitive.radical_3center_relay`, forward.

4. **Radical termination**
   - `Cl4•` recombines with the `C2` radical to re-form `C2–Cl4`.
   - This restores the initiating site and leaves no unpaired electrons.
   - Rule: `primitive.homolysis_recombination`, reverse.

### Net result

The final pool contains:

- a PVC backbone segment with the verified double bond `C5=C6`, both carbons bearing one hydrogen;
- one molecule of HCl, `Cl3–H7`;
- the sacrificial repeat unit restored to its original C–Cl connectivity.

Thus the net change is loss of HCl from one –CH2–CHCl– unit to give a –CH=CH– backbone unit.

### Verification status and limits

- `confirm_path` confirmed the endpoint: cleavage requirement matched, the `[C&H1]=[C&H1]` backbone motif matched, and free HCl was present.
- Operation counts: **4 committed steps, 1 chain expansion, 0 supplied molecules, 0 withdrawals, 0 rejected step checks**.
- The engine validated connectivity, bond orders, charge, radical bookkeeping and the declared endpoint.
- It does **not** verify UV absorption or excited-state dynamics (`absorption_verified: false`, `electronic_evolution_verified: false`), and intermediate spin coupling was left unassigned.
- No barriers were computed. Hydrogen abstraction and β-elimination are chemically plausible radical steps, but their actual rates in solid PVC and competition with chain propagation, crosslinking or alternative terminations are unresolved.
- Alternative routes—such as a concerted photoelimination or a longer radical chain—were not tested, so they are not excluded.
