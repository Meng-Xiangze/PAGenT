# Computational evidence

The agent compares calculations on specified molecular systems. A shared primitive narrows the search. Transfer to a new reaction still depends on the participating groups, substitution, medium, charge, spin and energy reference.

| Resource | Contents and use |
| --- | --- |
| [Literature catalogue](catalog.json) | 75 findings across 60 reaction entries and one supplementary item. The workbench shows the model, method, source, reference and limitations. |
| [Local reference calculations](self-computed) | Three records shared at the start of every study session. Each retains its original numerical protocol and scope. |
| [Comparison cards](../mechanism_agent/polymer_mechanism_agent/evidence_cards.json) | Ten literature comparisons and one local observation available to the agent. The full catalogue stays outside the prompt. |
| [Mechanistic notes](../mechanism_agent/polymer_mechanism_agent/expert_notes_default.json) | Four qualitative considerations on electronic states, proton relays, charge stabilization and the interpretation of evidence. |

## Data conventions

- The catalogue admits theoretical calculations. It distinguishes Marcus-model activation energies for electron transfer. Purely experimental estimates fall outside its scope.
- A record retains its location in the source, reaction model, computational method, quantity, units, energy reference and reported conditions. Separate fields hold SPE, U, H, G, ZPE, scale factor and corrected energy. Absolute energies use Eh. Missing values stay blank.
- Separated molecules, a pre-reaction complex and an existing radical pair can have different reference energies. Compare competing channels within a compatible reference group.
- An explicitly reported zero retains its source and scope. A finite scan with no detected peak, an interior maximum, an unverified candidate and a verified saddle have distinct meanings. See [calculation criteria](../dft/README.md#interpreting-a-calculation).
- New literature leads remain in a private inbox for source checking. New calculations have method and model identifiers. Study sessions use independent databases, and a calculation requested during a session belongs to that case.

## Shared local records

| Input | What to inspect |
| --- | --- |
| [Formaldehyde and water](self-computed/25af40aa3b3bce16fdda.json) | Mapped hydration reaction, stationary points and energy references |
| [Hydroperoxyl radical](self-computed/65f8c050aa557c7cd193.json) | A doublet minimum |
| [Nitrile and carboxylate model](self-computed/8f0e8b7716b5bc391211.json) | One gas-phase ion-pair starting geometry relaxed to a six-membered oxygen-containing ring. Card L1 reports this observation without assigning a barrier. |

## Sources for the comparison cards

A1–A7 and R1 can be located in the catalogue by reaction template and DOI. H1 and H2 use the following hydrolysis studies.

| Card | Comparison | Source |
| --- | --- | --- |
| H1 | Decomposition of a tetrahedral intermediate in alkaline methyl acetate hydrolysis, with and without water-assisted proton transfer | [Zhan, Landry and Ornstein, JACS 122, 2621–2627 (2000)](https://doi.org/10.1021/ja9937932) · [Abstract](https://scholars.uky.edu/en/publications/reaction-pathways-and-energy-barriers-for-alkaline-hydrolysis-of-/) |
| H2 | Acid hydrolysis of N-methylacetamide, including proton transfer to solvent during water attack and subsequent nitrogen protonation and C–N cleavage | [Zahn, J. Phys. Chem. B 107, 12303–12306 (2003)](https://pubs.acs.org/doi/abs/10.1021/jp034175h) |

## Catalogue source locations

| Reaction template | Article or report |
| --- | --- |
| `ROOH_OO_homolysis` | [Bach, Ayala and Schlegel (1996)](https://doi.org/10.1021/ja961838i) |
| `radical_radical_recombination`, `disproportionation` | [Knyazev, NIST GCR 09-923](https://doi.org/10.6028/NIST.GCR.09-923) |
| `HX_4center_elimination` | [Burgess and Manion, NIST manuscript](https://www.nist.gov/publications/ab-initio-calculations-and-rrkmmaster-equation-modeling-chloroalkanes-alkenes-hcl) · [Article](https://doi.org/10.1002/kin.20565) |
| `acid_hydrolysis_amide` | [Caglieri and Pagnan (2013)](https://doi.org/10.4067/S0718-07642013000300005) |
| `hemiacetal_fragmentation` | [Zhang and Kim (2008)](https://doi.org/10.5012/bkcs.2008.29.12.2528) |
| `ozonolysis` | [Olzmann et al. (1997)](https://doi.org/10.1021/jp971663e). The MP4 values are secondary citations to references 35 and 43. |
| `HCl_six_center_H_transfer` | [Янборисов and Борисевич (2006)](https://cyberleninka.ru/article/n/kvantovo-himicheskoe-issledovanie-mehanizma-degidrohlorirovaniya-hloralkenov) |
