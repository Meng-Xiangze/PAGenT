# PAGenT: ROS rules and academic cases

Inputs for the later canonical jobs are in [examples/current_typical_sweep](../../examples/current_typical_sweep/).
No DFT was run. Search limits were unchanged: 120 seconds per case, with the
original depth, beam, enumeration and inventory limits. Intermediate constraints
are absent except in the six explicit user-constraint tests.
The ROS cases supply ¹O2 or O2·− explicitly; they do not simulate ROS production.
Their zero photon count refers to the recorded reaction path after that feed.

| Run | Actual result |
|---|---|
| Baseline, 22 groups / 24 models | 24 accepted representative paths |
| Deep ROS / methanolysis development cases and controls | 15 passed, 1 failed control |
| ROS structural holdouts | 3 passed |
| Explicit intermediate constraints and resume | 6 passed |
| ROS local-rule checks | 13 passed |
| Bilingual rule documentation | 6 passed |

All 49 exported result projections passed graph/state/inventory replay. Forty-five
contain paths; four are expected no-path constraint/structure cases. A control may
pass while another reaction reaches its target: controls forbid a specific rule,
not all chemical transformations.

## Eight deep groups

| Group | Actual coverage | Assessment |
|---|---|---|
| 1. PE / PP | Thermal cleavage, beta-scission / disproportionation and oxygen capture | All three tasks hit |
| 2. PMMA | Dark/light free MMA; separate unordered/ordered intermediate and resume checks | Both PMMA tasks hit; six constraint checks passed |
| 3. PBAT | AA / AT / TT water/base cleavage and methanol/acid methanolysis | All six tasks hit; full product/catalyst endpoints retained |
| 4. External structure | PBT sequence, PA66, mixed siloxane and shared crosslinked context | Four existing holdout models hit; real continuation/cleavage/release retained |
| 5. Singlet-O2 ene | Polybutadiene, triplet substitution and no-allylic-H controls | All three checks passed; ene remains a net transformation |
| 6. Diene ring formation | First addition, diradical adduct, ring closure | Positive hit; frozen nonconjugated full-search control failed |
| 7. Sulfide / singlet O2 | Persulfoxide, outer-O transfer; explicit water/alcohol addition tool | Both sulfoxide searches hit; selected paths leave solvent untouched. Solvent-involved full product cycles remain incomplete |
| 8. Superoxide | Polyester/carbonate O-alkyl SN2, protonation, ether/amide and HOO controls | All six checks passed |

## Failed control and remaining chemistry

`diene_nonconjugated_control` first performs thermal 1,4 H2 elimination, creating
a conjugated segment. Singlet-O2 addition and ring closure then occur on that
new structure. The initial nonconjugated direct-rule test passes. The frozen
full-search “no diene rule anywhere” condition fails and is retained unchanged.

The two sulfide product paths transfer the outer oxygen of a persulfoxide to a
second sulfur centre. Their supplied water/methanol is a spectator in the chosen
path. Local explicit-solvent addition to the sulfurane is executable and replayed;
its complete solvent-involved downstream product cycle is not supplied as a
confirmed elementary pathway. The methanol sulfurane is a literature minimum;
water and intrachain encounter geometries are structural extensions.

State-resolved proton-catalysed superoxide disproportionation and its full
singlet/triplet branching are not implemented. Existing HOO disproportionation
retains **unknown** product-O2 term. No arbitrary donor/acceptor electron-transfer
rule was added. Supplied ¹O2 and ³O2 remain distinct executable inputs.

Three baseline models retain pre-existing multi-bond candidates requiring
elementarity review: PDMS and mixed siloxane acid-assisted Si–O substitution,
and PPS peroxide oxygen transfer. Exact flags appear in the baseline table.

## Artifacts and reproduction

- [Full stepwise Chinese report](PATHS.md).
- [Complete 24 + 19 case coverage table](COVERAGE.md).
- [All 24 baseline outcomes](baseline/summary.json), [19 deep outcomes](deep/summary.json).
- [Intermediate constraints](intermediate_constraints/summary.json).
- [Step table](steps.csv), [export verification](exports.json).
- Compact results for the later run are in `../agent_release_20261117/publication/`.

From a repository checkout:

```bash
python -m pytest mechanism/tests
```

These files record the earlier run.
The source manifest, frozen job hashes and actual stop reasons accompany results.
Missing time samples remain missing. `*` denotes real continuation ports, never
artificially capped free ends. Unknown energies remain null; tabulated average
bond-energy estimates are separate from mechanism figures.
