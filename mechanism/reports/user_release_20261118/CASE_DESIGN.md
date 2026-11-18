# Frozen paired cases / 冻结的成对案例

The six inputs are in [`examples/user_release_20261118`](../../examples/user_release_20261118/frozen_cases.json). Each pair shares its starting local structure, reagent counts, target and search settings. Input hashes and the frozen evaluator are recorded in `study_manifest.json`. No reference intermediates are supplied to the generator.

| Pair | Independent change | Predetermined observation |
|---|---|---|
| Substituted unsaturated chain | Explicit O₂ term, a¹Δg or X³Σg⁻ | The singlet case is evaluated for the singlet-oxygen ene family. The triplet case is checked for forbidden singlet-oxygen events in its recorded network. |
| Poly(2-hydroxybutyrate) local ester | Explicit H₂O or H₂¹⁸O | A target-dependent net ester cleavage and oxygen provenance are examined. Oxygen maps, actual bond edits and final isotope placement are listed separately. |
| Exterior network | Two continuation ports share a three-carbon exterior, or lead to two separate exterior fragments | Expansion records, original attachment bonds and external-instance identity are inspected. Completing a target without materializing a port is recorded as incomplete coverage of that port. |

Breaking the outside connection in the third pair changes two hydrogen atoms needed to complete the resulting finite termini. The polymer's displayed four-carbon active fragment and target are identical. The shared and split fixtures test graph and material bookkeeping; they are not claimed to represent a measured crosslinked material.

## Source scope / 文献范围

- Singleton, D. A. et al. *Mechanism of Ene Reactions of Singlet Oxygen. A Two-Step No-Intermediate Mechanism*. **J. Am. Chem. Soc.** 2003. Kinetic isotope effects and electronic-structure calculations for small alkenes inform the local ene expectation. [DOI: 10.1021/ja027225p](https://doi.org/10.1021/ja027225p)
- Polanyi, M.; Szabo, A. *On the mechanism of hydrolysis. The alkaline saponifications of amyl acetate*. **Trans. Faraday Soc.** 1934, 30, 508–512. The isotope experiment concerns a small ester under alkaline conditions. [DOI: 10.1039/TF9343000508](https://doi.org/10.1039/TF9343000508)
- Bender, M. L. *Oxygen Exchange as Evidence for the Existence of an Intermediate in Ester Hydrolysis*. **J. Am. Chem. Soc.** 1951, 73, 1626–1629. Carbonyl oxygen exchange supplies context for interpreting isotopic oxygen; it does not choose the polymer's reaction site. [DOI: 10.1021/ja01148a063](https://doi.org/10.1021/ja01148a063)
- *Bond Scission in a Perfect Polyethylene Chain and the Consequences for the Ultimate Strength*. **Macromolecules** 2000, 33, 9098–9108. Ab initio treatment of C–C scission motivates the local scission family. Shared versus split exterior connections are software fixtures. [DOI: 10.1021/ma000682a](https://doi.org/10.1021/ma000682a)

The 49 regression cases and the eight overlapping deep themes retain their original reference index in [`EVIDENCE.json`](../../examples/ros_academic/EVIDENCE.json) and the frozen manifest. The additional isotope and topology observations are calculated from saved structures after the search and are identified separately from the frozen automatic judgment.
