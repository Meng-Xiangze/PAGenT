# PAGenT: ROS rules and academic cases

Frozen inputs: [manifest](../../examples/ros_academic/frozen_manifest.json).
Rule evidence: [substrates, methods and supported steps](../../examples/ros_academic/EVIDENCE.json).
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

- [Full stepwise Chinese report](PATHS.zh.md), [English report](PATHS.en.md).
- [Polymer equations and printable reading reports](READING_REPORTS.md).
- [Complete 24 + 19 case coverage table](COVERAGE.zh.md).
- [All 24 baseline outcomes](baseline/summary.json), [19 deep outcomes](deep/summary.json).
- [Intermediate constraints](intermediate_constraints/summary.json).
- [Step table](steps.csv), [export verification](exports.json).
- `publication/`: editable bilingual SVGs without energy labels, compressed
  standard results, exact search-network records, actual history, layout data
  and unexecuted QM handoffs with complete inventories and stable event order.
- `software_checks/`: actual software-check logs.

From a repository checkout:

```powershell
python mechanism/validation/check_ros_rules.py
python mechanism/validation/check_ordinary_state_pairing.py
python mechanism/validation/check_intermediate_constraints.py
python mechanism/validation/run_ros_academic.py
$env:MECHANISM_SWEEP_OUT='reports/ros_academic/baseline'
python mechanism/validation/run_frozen_current_sweep.py
python mechanism/validation/export_ros_academic.py
python mechanism/validation/export_ros_reading_reports.py
python mechanism/validation/summarize_ros_academic.py
```

These commands start new reproductions; the committed files record this run.
The source manifest, frozen job hashes and actual stop reasons accompany results.
Missing time samples remain missing. `*` denotes real continuation ports, never
artificially capped free ends. Unknown energies remain null; tabulated average
bond-energy estimates are separate from mechanism figures.

## 中文结果说明

24个基础模型均命中；19个深入／留出任务中18项通过、1项负对照失败；
6项用户中间产物约束检查通过。全部49份导出结果通过回放。
PBAT的AA、AT、TT及其醇解分别保存，未拼接历史结果。

¹O₂烯反应按无稳定中间体的净过程记录；二烯按加成与双自由基闭环拆步；
硫醚允许具名的R₂S⁺—O—O⁻中间体。O₂·⁻复用公共质子转移与取代，
带上对应文献和明确ROS身份。水、醇仍按真实物料追踪。

非共轭二烯负对照经热脱氢产生了共轭结构，故整条搜索的原负对照失败；
初始结构的直接规则检查通过。硫醚两条选中亚砜路径没有消耗溶剂，
溶剂参与的完整后续循环仍列为缺项。详见上方分组表与逐步报告。
