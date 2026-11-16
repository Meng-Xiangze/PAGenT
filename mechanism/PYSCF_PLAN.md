# Planned PySCF refinement of generated pathways

Status: initial design with a subsequent unvalidated prototype implementation in ../dft_agent/. This document is not a validation report. Updated 2026-11-16. Existing graph-search validation remains unchanged. This document does not report DFT calculations or new chemical evidence.

## Scope and first deliverable

Refine generated mechanism candidates through mapped finite models, three-dimensional structures, PySCF calculations, structural checks, and comparable energy profiles. Preserve the generation kernel and original events. No kinetics, property or lifetime model is included.

The first demonstration should compare at least two competing pathways from a common material inventory. Export two paired profile sets: electronic energies and electronic energies plus scaled ZPE. Overlay the competing pathways in each set. Add verified transition states where available; missing barriers remain explicitly unknown. A full TS profile is a subsequent refinement of the same data, not a prerequisite for an honest intermediate-energy diagram.

## Fixed computational protocol

| Operation | Selected level |
| --- | --- |
| Geometry optimization, harmonic frequencies and direct TS search | PBE0-D3(BJ)/def2-SVPD |
| Final single-point energy | PBE0-D3(BJ)/def2-TZVPD |
| ZPE multiplier | 0.9848, transferred from PBE0/def2-SVPD; see provenance below |

Use diffuse functions for all species, including neutral reagents and byproducts, to avoid charge-dependent changes of method within a comparison. Closed-shell states use RKS; open-shell states use UKS with explicit charge, spin, SCF stability and spin diagnostics. Broken-symmetry singlets are approximations and must be labelled. Formal diradical graphs are not quantum eigenstates.

These functional and basis choices are a project protocol for a consistent starting point, not a literature claim of universal optimal accuracy. Pin PySCF, XC library, dispersion extension and basis definitions. Record explicit D3(BJ) parameters/options, integration grids, density-fitting/auxiliary basis settings if used, and SCF/geometry tolerances. The prototype fixes grid level 4, SCF tolerance 1e-9, and the existing checked-wavefunction policy. See its implementation and unvalidated status; the method must not be silently substituted.

For a species, define E0 = E_single_point + 0.9848 * ZPE_harmonic. The multiplier follows the frequency calculation level, not the single-point basis. Save unscaled ZPE and raw frequencies. Do not multiply the electronic energy or the entire thermal correction by this factor. Free-energy profiles are optional and require explicit temperature, standard state and low-frequency treatment. TS ZPE excludes the reaction-coordinate imaginary mode; additional imaginary modes require review rather than deletion to force acceptance.

## ZPE provenance and limits

Kesharwani, M. K.; Brauer, B.; Martin, J. M. L. "Frequency and Zero-Point Vibrational Energy Scale Factors for Double-Hybrid Density Functionals (and Other Selected Methods): Can Anharmonic Force Fields Be Avoided?" Journal of Physical Chemistry A 2015, 119, 1701-1714. DOI: [10.1021/jp508422u](https://doi.org/10.1021/jp508422u). [Author-hosted full text](https://webhome.weizmann.ac.il/home/comartin/OAreprints/260.pdf), Table 5, journal page 1708 (PDF page 8).

Table 5 reports optimal **ZPVE** factors: PBE0/def2-SVP 0.9817; **PBE0/def2-SVPD 0.9848**; PBE0/def2-TZVPD 0.9834. These are not the harmonic-frequency or fundamental-frequency factors from the other tables.

The selected value is an exact table match for the functional/basis pair **without D3(BJ)**. Its application to PBE0-D3(BJ)/def2-SVPD is an explicitly declared transfer approximation, not a separately fitted dispersion-corrected recommendation. No specific calibration for polymer fragments, ions, broken-symmetry states or excited states is claimed. Excited-state ZPE requires separate review rather than automatic inheritance.

The [Truhlar frequency-scale database](https://comp.chem.umn.edu/freqscale/version3b2.htm) independently explains the distinction between ZPE, harmonic and fundamental scaling. It is cited for that distinction, not as the source of 0.9848.

## Model construction and comparability

- Preserve atom maps; assign separate IDs to artificial caps. Caps are calculation devices, not reagents, released products or physical chain ends.
- Before comparing steps, map the whole pathway comparison onto a common real-atom window, consistent exterior topology, boundary constraints and caps. Expansion must not introduce an unbalanced change in model composition. End effects must not become artificial reaction sites.
- Generate a small conformer set and explicit encounter geometries for reacting partners. Compare conformers by one declared policy and record their identities.
- Compute each profile point from the complete conserved inventory: remaining reagents, catalyst and released byproducts as well as the reactive fragment. Use a common initial-inventory zero: relative E_i = sum_j(n_ij E_j) - sum_j(n_0j E_j). Define whether a point is an encounter complex or separated fragments; do not double-count either.
- All pathways in a comparison use the same protocol, inventory, model boundary and energy correction convention. Do not splice absolute energies from different methods. A method upgrade recomputes the corresponding layer of the comparison.
- No nonbonded solvation is included in this stage. Diffuse functions do not model solvent stabilization. Ionic energies refer to gas-phase/explicit-local models and do not establish solution equilibria.

## TS policy

| Event | Planned treatment |
| --- | --- |
| Resonance redraw or purely representational pairing normalization | No separate physical event, TS or energy plateau |
| Photon absorption | Vertical excitation; no ordinary nuclear-coordinate TS |
| Local proton transfer inside a contact complex; direct ion association | **Skip TS search by project convention**; optimize endpoints and report reaction energy; barrier null, not zero |
| Direct radical recombination; simple homolytic dissociation; selected radical-O2 capture | Use endpoint dissociation/reaction energies where explicitly exempted; otherwise attempt direct TS guesses. No automatic scans or blanket barrierless claim |
| H abstraction, beta scission, substitution, elimination, additions, rearrangements and concerted multibond changes | Search for TS unless a specific calculation/evidence supports another treatment |
| Internal conversion or intersystem crossing | Separate interstate process; not a zero-barrier ordinary reaction |

The local proton-transfer/ion-association exemption is a user-selected approximation, not a proof of barrierlessness. It does not cover remote transfers or other coupled bond changes. Suggested result statuses: not_applicable_representation, photophysical, skipped_by_policy, scan_supported_no_saddle, ts_verified, ts_not_found. An unsuccessful TS search is not evidence of no saddle. Scans support only the examined channel and electronic surface. Simple dissociation can require substantial energy even without a finite saddle.

Verified TSs require a relevant single imaginary mode and connectivity checks to the intended endpoints. A saddle below separated-reactant energy is still a saddle. Radical/O2 capture is not universally saddle-free: see [ethyl + O2 study](https://pubmed.ncbi.nlm.nih.gov/30990689/) and [phenyl + O2 submerged-TS study](https://pubmed.ncbi.nlm.nih.gov/38174881/). Examples of saddle-free alkane dissociation/recombination surfaces are discussed in [10.1021/acs.jpca.8b00877](https://doi.org/10.1021/acs.jpca.8b00877). These sources justify case-dependent classification, not rate modelling in this project.

## Photochemical branch

Retain the generator's excitation eligibility policy, but do not equate the formal diradical representation with a calculated excited state. Ground-state DFT on that drawing is not an excitation-energy calculation. TDDFT/TDA vertical excitation requests must record the root, transition properties and state identity; excited-state optimization and root tracking require a separately checked workflow. Distinguish singlet/triplet oxygen and all electronic-surface references. Absorption arrows do not provide a reusable photon-energy credit for subsequent thermal steps. Interstate crossings are not automatically extra thermal TS steps. The fixed ground-state protocol does not guarantee an adequate description of multireference bond breaking or crossings.

## Minimal implementation and acceptance

1. Extend the existing quantum-request export to build mapped geometries, consistent caps, conformers and encounter complexes.
2. Execute/cache calculations by actual geometry, charge, electronic state and method; preserve convergence diagnostics, energies, frequencies and model definitions.
3. Check optimized connectivity and proton locations. Record collapse to another species or dissociation as a result; do not silently rewrite the generated event. Link confirmed, rejected or revised quantum assessments to the original event version.
4. Refine surviving routes with direct TS guesses under the policy above. No automatic scan prerequisite or fallback.
5. Export energy tables and paired electronic/scale-corrected profiles with common zeros. Draw verified TS peaks only; label skipped/unknown barriers and photon arrows explicitly.

First completion gate: two competing pathways in one system, consistent inventories/models, optimized and checked representative intermediates, reproducible calculation records, and both comparison plots. Report calculation failures and unresolved states honestly. Do not require every TS or a validated dominant mechanism to claim this limited deliverable.

## Software capability sources

- [PySCF DFT and dispersion](https://pyscf.org/user/dft.html): functional configuration and dispersion extension support; not validation of the selected protocol's accuracy.
- [PySCF geometry optimization](https://pyscf.org/user/geomopt.html): optimizer interfaces and TS extension options; not a turnkey general TS finder.
- [PySCF density fitting](https://pyscf.org/user/df.html) and [basis loading](https://pyscf.org/pyscf_api_docs/pyscf.gto.basis.html).
- [PySCF TDDFT](https://pyscf.org/user/tddft.html): excited-state energies and transition properties; not automatic treatment of crossings.

No calculations, new rule changes, kinetic module or additional search benchmarks are performed by publishing this plan.

## Prototype implementation and overriding scan policy

The [DeepSeek agent framework](../dft_agent/README.md) implements preparation, run/resume, status and export for two profiles only: this notebook and bkyun. The [delivery standard](../dft_agent/DELIVERY_STANDARD.zh.md) defines complete evidence packages. This is a proto demo, not product infrastructure. No DeepSeek calls, backend tests or chemical validation were performed for this framework; existing PE pilot work is separate. Default scans are prohibited, including as a TS prerequisite or failed-guess fallback. Any necessary exception requires a documented scope and explicit user authorization. Use direct chemically reasonable TS guesses and retain wavefunction diagnostics. Ground-state framework scope does not establish a complete photochemical mechanism.
