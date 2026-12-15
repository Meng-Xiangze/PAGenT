# 文献能垒库 v7 ↔ 反应规则引擎：挂载对照（rule_mapping_v7）

2026-12-15。只做分析，没有改代码、笔记、PR 或 T112。库：`barrier_db_v7.json`（60 条 + HCl 六元环附加项）。引擎：仓库 `cursor/primitive-rule-library` HEAD 26e8f1e。

## 一、引擎规则清单（10 条）

当前规则库是 10 条纯拓扑基元（提交 fce6c39 用它们替换了原来 71 条按官能团写的规则）。规则卡说明写明：这些规则只管成断键、电子和连通性，不管官能团和能量。所以库里的官能团模板反应和引擎规则不是同一层级：一条规则底下会挂很多化学上不同的模板。

| 规则 id | 做什么 | 案例中用到的步数 | 挂上的库条目数 |
|---|---|---|---|
| `primitive.single_electron_transfer` | 0 键：分子间单电子转移，e⁻ + ³O₂ → 超氧 | 3 | 1 |
| `primitive.energy_transfer` | 0 键：激发态给体把能量/自旋传给另一分子，³O₂ → ¹O₂ 的唯一途径 | 0 | 0 |
| `primitive.homolysis_recombination` | 1 键：均裂 ↔ 复合（可逆）；π 键 2→1 为激发 | 118 | 12 |
| `primitive.heterolysis_coordination` | 1 键：异裂 ↔ 配位成键（可逆），不用于氢 | 2 | 2 |
| `primitive.radical_3center_relay` | 2 键：自由基三中心接力 A• + B–C → A–B + C•（夺 H、夺原子、自由基加成、逆向 β-断裂） | 158 | 22 |
| `primitive.polar_3center_relay` | 2 键：闭壳层三中心接力（质子转移、SN2、亲核加成及其逆向） | 117 | 18 |
| `primitive.open_4bond_concerted` | 4 键：开链协同（E2、酸碱协助的氢转移 + 断键） | 15 | 6 |
| `primitive.cyclic_4center` | 闭环四中心协同（四中心 HX 消除、[2+2]、1,3-H 互变、氨酯分解） | 23 | 12 |
| `primitive.cyclic_5center_dipolar` | 闭环五中心偶极 [3+2]（臭氧化） | 4 | 1 |
| `primitive.cyclic_6center` | 闭环六中心协同（酯 Ei、¹O₂ ene/[4+2]、6π 电环化、水/酸桥接力、HCl 自催化脱 HCl） | 28 | 14 |

步数统计来自 `steps_classified.json`，是笔记开/关两组案例存档里 468 个已接受步骤。`energy_transfer` 在这些案例里没有被用过。电子重排（decide_rearrangement）是规则步之后的配套动作，不是规则，不计入。

模型怎么知道规则：规则卡整段放进探索用的系统提示，位置在规则说明之后；专家笔记开着时，笔记整段接在系统提示末尾。

## 二、逐条挂载

类别：一对一 = 该规则只挂这一条模板；一条规则覆盖多条模板 = 该模板只用一条规则，但这条规则还挂着别的模板；一条模板分散在多条规则 = 同一模板在案例里按分步/协同、有无协助分子等写法用了不同规则，或模板本身含两个不同反应；无对应规则 = 没有可挂的规则。

| # | 库条目 | 状态 | 挂载规则 | 类别 | 案例中实际用的规则（步数） | 说明 |
|---|---|---|---|---|---|---|
| 1 | 杂原子间质子转移（O/N 酸碱）（protonation_PT） | qualitative | `primitive.polar_3center_relay` | 一条规则覆盖多条模板 | polar_3center_relay 58 | 58 步全部用此规则 |
| 2 | 烷基 R• + ³O₂ → ROO•（R_O2_addition） | verified | `primitive.homolysis_recombination` | 一条规则覆盖多条模板 | homolysis_recombination 45 | 逆向（复合）；45 步 |
| 3 | ROO• + 烷基 C–H 分子间夺 H（伯/仲/叔、烯丙位）（ROO_RH_Habs） | verified | `primitive.radical_3center_relay` | 一条规则覆盖多条模板 | radical_3center_relay 23 | 23 步 |
| 4 | ³O₂ 直接夺 C–H（热引发）（O2_Habs_initiation） | verified | `primitive.radical_3center_relay` | 一条规则覆盖多条模板 | radical_3center_relay 22 | 22 步 |
| 5 | 烷基碳自由基 β-C–C 断裂（断链/连续断裂）（C_radical_beta_scission） | verified | `primitive.radical_3center_relay` | 一条规则覆盖多条模板 | radical_3center_relay 20 | 逆向（β-断裂）；20 步 |
| 6 | ROO• 分子内 H 转移（ROO_intra_Hshift） | verified | `primitive.radical_3center_relay` | 一条规则覆盖多条模板 | radical_3center_relay 17 | 17 步 |
| 7 | ROOH 单分子 O–O 均裂（ROOH_OO_homolysis） | verified | `primitive.homolysis_recombination` | 一条规则覆盖多条模板 | homolysis_recombination 17 | 17 步 |
| 8 | 酯碱性水解（OH⁻ 加成羰基为决速步）（base_hydrolysis_ester） | verified | `primitive.polar_3center_relay`、`primitive.cyclic_6center` | 一条模板分散在多条规则 | polar_3center_relay 14、cyclic_6center 1 | OH⁻ 加成/四面体中间体塌缩分步写用 polar；水接力一步断裂用六元环 |
| 9 | HO• + 烷基 C–H 夺 H（HO_RH_Habs） | verified | `primitive.radical_3center_relay` | 一条规则覆盖多条模板 | radical_3center_relay 14 | 14 步 |
| 10 | 饱和 C–C 热均裂（CC_backbone_homolysis_thermal） | verified | `primitive.homolysis_recombination` | 一条规则覆盖多条模板 | homolysis_recombination 13 | 13 步 |
| 11 | 脂肪族酯 + H₃O⁺ 酸催化水解（acid_hydrolysis_ester） | verified | `primitive.polar_3center_relay`、`primitive.open_4bond_concerted`、`primitive.cyclic_4center`、`primitive.cyclic_6center` | 一条模板分散在多条规则 | open_4bond_concerted 5、cyclic_4center 4、polar_3center_relay 4 | 分步：水进攻 polar，塌缩 polar 或四中心；水/酸协助协同：open_4bond 或六元环 |
| 12 | RO• β-C–C 断裂（RO_beta_scission） | verified | `primitive.radical_3center_relay` | 一条规则覆盖多条模板 | radical_3center_relay 13 | 逆向；13 步 |
| 13 | 烷基 R• 夺烷基 C–H（分子间/分子内回咬）（alkyl_R_Habs） | verified | `primitive.radical_3center_relay` | 一条规则覆盖多条模板 | radical_3center_relay 11 | 11 步 |
| 14 | 酯六元环 Ei 热消除（ester_pyrolysis_6center） | verified | `primitive.cyclic_6center` | 一条规则覆盖多条模板 | cyclic_6center 11 | 11 步 |
| 15 | 烷基 R• + HOO• 复合 → ROOH（cage_R_HOO_recomb） | verified | `primitive.homolysis_recombination` | 一条规则覆盖多条模板 | homolysis_recombination 11 | 逆向（复合）；11 步 |
| 16 | 烷基自由基–自由基复合（radical_radical_recombination） | verified | `primitive.homolysis_recombination` | 一条规则覆盖多条模板 | homolysis_recombination 9 | 逆向（复合）；9 步 |
| 17 | 亚磷酸酯/硫醚还原 ROOH（含 ¹O₂ 硫醚）（P_S_ROOH_reduction） | verified | `primitive.polar_3center_relay` | 一条规则覆盖多条模板 | polar_3center_relay 9 | S/P 进攻 O–O，O–O 断；9 步 |
| 18 | 卤代烷四中心 HX 消除（HCl/HF，含 OH⁻ E2）（HX_4center_elimination） | verified | `primitive.cyclic_4center`、`primitive.open_4bond_concerted`、`primitive.cyclic_6center` | 一条模板分散在多条规则 | cyclic_4center 4、cyclic_6center 2、open_4bond_concerted 2 | 四中心自发用四中心；OH⁻ E2 用开链四键；HCl 协助六元环见附加项 |
| 19 | 酰胺 + H₃O⁺ 酸催化水解（acid_hydrolysis_amide） | verified | `primitive.polar_3center_relay`、`primitive.open_4bond_concerted`、`primitive.cyclic_4center`、`primitive.cyclic_6center` | 一条模板分散在多条规则 | polar_3center_relay 2、cyclic_6center 2、open_4bond_concerted 2、cyclic_4center 1 | 同酯酸水解 |
| 20 | Norrish I α-断裂（三线态）（Norrish_I） | verified | `primitive.homolysis_recombination` | 一条规则覆盖多条模板 | homolysis_recombination 6、radical_3center_relay 1 | 激发态 •C–O• 上断 α 键；案例 82 第 2 步误用 radical_3center_relay 也通过了，按化学归均裂 |
| 21 | 发色团激发（n→π*、π→π*）（excitation） | n/a | `primitive.homolysis_recombination` | 一条规则覆盖多条模板 | homolysis_recombination 7 | π 键 2→1，画成 •C–O•；7 步 |
| 22 | RO•/酰氧自由基夺 C–H（RO_Habs） | verified | `primitive.radical_3center_relay` | 一条规则覆盖多条模板 | radical_3center_relay 7 | 7 步 |
| 23 | 弱键均裂（S–S、C–Cl、C–O）（weak_bond_homolysis_SS_CCl_CO） | verified | `primitive.homolysis_recombination` | 一条规则覆盖多条模板 | homolysis_recombination 6 | 6 步 |
| 24 | 半缩醛/偕二醇解离 → 醛 + 醇/水（hemiacetal_fragmentation） | verified | `primitive.cyclic_4center`、`primitive.polar_3center_relay`、`primitive.open_4bond_concerted`、`primitive.cyclic_6center` | 一条模板分散在多条规则 | polar_3center_relay 4、open_4bond_concerted 1、cyclic_4center 1 | 无催化四中心；分步 polar；水协助 open_4bond 或六元环（案例 25 第 1 步） |
| 25 | 过酸加成醛（Criegee/Baeyer–Villiger）（peracid_aldehyde_Criegee） | verified | `primitive.polar_3center_relay`、`primitive.cyclic_4center`、`primitive.cyclic_6center` | 一条模板分散在多条规则 | cyclic_6center 2、polar_3center_relay 2、cyclic_4center 2 | 加成 polar；关环/塌缩四中心；水或酸协助六元环 |
| 26 | ¹O₂ 与烯烃反应（ene、[4+2]）（singlet_O2） | verified | `primitive.cyclic_6center`、`primitive.polar_3center_relay`、`primitive.cyclic_4center` | 一条模板分散在多条规则 | cyclic_6center 4、polar_3center_relay 2 | ene、[4+2] 用六元环；硫醚 + ¹O₂ → 过亚砜用 polar；[2+2] 二氧杂环丁烷按规则卡用四中心（案例中未出现） |
| 27 | 富电子物种向 O₂ 单电子转移 / 超氧反应（SET_O2） | none | `primitive.single_electron_transfer` | 一对一 | single_electron_transfer 3、polar_3center_relay 3 | 电子转移本身 3 步；同类下另有 3 步是超氧后续反应（羧酸向超氧转移质子、超氧 SN2 取代），分别归 protonation_PT 和 polar |
| 28 | 酰过氧自由基 RC(O)OO• 夺 H → 过酸（acylperoxy_Habs_peracid） | none | `primitive.radical_3center_relay` | 一条规则覆盖多条模板 | radical_3center_relay 5 | 5 步 |
| 29 | 自由基攻 ROOH 的 O–O（SH2 转移 OH）（ROOH_radical_induced_OO） | qualitative | `primitive.radical_3center_relay` | 一条规则覆盖多条模板 | radical_3center_relay 5 | b = O，被转移的 –OH 带取代基；5 步（其中案例 63 第 1 步实为 ³O₂ 协同加成并断酯 C–O） |
| 30 | 醛 C–H 被夺（aldehyde_CH_abs） | verified | `primitive.radical_3center_relay` | 一条规则覆盖多条模板 | radical_3center_relay 5 | 5 步 |
| 31 | 芳酯/芳基碳酸酯光-Fries 重排（photo_Fries） | verified | `primitive.homolysis_recombination` | 一条模板分散在多条规则 | homolysis_recombination 4、open_4bond_concerted 1 | 分两步：ArO–C(O) 均裂，再笼内邻位复合（4 步）；案例 69 第 1 步写成 open_4bond 水协助一步，属另一种写法 |
| 32 | 烷基自由基歧化（disproportionation） | qualitative | `primitive.radical_3center_relay` | 一条规则覆盖多条模板 | radical_3center_relay 4 | 夺 β-H 后由电子重排把相邻单电子配成 C=C；4 步 |
| 33 | 醇四中心脱水（dehydration_4center） | verified | `primitive.cyclic_4center` | 一条规则覆盖多条模板 | cyclic_4center 4 | 4 步 |
| 34 | Si–O–Si 酸催化水解（acid_hydrolysis_siloxane） | verified | `primitive.polar_3center_relay`、`primitive.open_4bond_concerted` | 一条模板分散在多条规则 | open_4bond_concerted 2、polar_3center_relay 2 | 水进攻 Si 同时断 Si–O 用 polar；水协助并同时去质子用 open_4bond |
| 35 | 缩醛/糖苷 + H₃O⁺ 酸水解（acid_hydrolysis_acetal） | none | `primitive.polar_3center_relay` | 一条规则覆盖多条模板 | polar_3center_relay 4 | 水质子化缩醛碳上 SN2 式取代；4 步 |
| 36 | 酮–烯醇互变（keto_enol） | verified | `primitive.cyclic_4center`、`primitive.polar_3center_relay` | 一条模板分散在多条规则 | cyclic_4center 3、polar_3center_relay 1 | 无催化 1,3-H 互变用四中心；酸碱分步用 polar（水协助六元环未在案例出现） |
| 37 | 臭氧 1,3-偶极环加成（ozonolysis） | verified | `primitive.cyclic_5center_dipolar` | 一对一 | cyclic_5center_dipolar 4 | 三步都用此规则；4 步 |
| 38 | 激发态分子内质子转移（ESIPT） | verified | `primitive.radical_3center_relay` | 一条规则覆盖多条模板 | radical_3center_relay 4 | 激发态 •C–O• 夺酚羟基 H；4 步 |
| 39 | 端羟基回咬分子内酯交换 → 环状二酯（lactide_backbiting） | verified | `primitive.cyclic_4center`、`primitive.polar_3center_relay`、`primitive.open_4bond_concerted` | 一条模板分散在多条规则 | polar_3center_relay 1、open_4bond_concerted 1、cyclic_4center 1 | 协同关环并转质子用四中心；分步：加成 polar，关环并转质子 open_4bond |
| 40 | 羧基/羧酸根进攻腈 → 环状酰亚胺/内酰亚胺（nitrile_cyclization_polar） | none | `primitive.polar_3center_relay` | 一条规则覆盖多条模板 | polar_3center_relay 3 | 羧酸根 O 进攻腈鎓 C；3 步 |
| 41 | 脱羧（酰氧自由基/氨基甲酸）（decarboxylation） | verified | `primitive.radical_3center_relay`、`primitive.cyclic_4center`、`primitive.cyclic_6center` | 一条模板分散在多条规则 | cyclic_6center 1、radical_3center_relay 1、cyclic_4center 1 | 酰氧自由基脱羧是 β-断裂（radical relay）；氨基甲酸脱羧用四中心；醇协助用六元环 |
| 42 | 碳酸酯 + OH⁻ 碱性水解（base_hydrolysis_carbonate） | none | `primitive.polar_3center_relay` | 一条规则覆盖多条模板 | polar_3center_relay 3 | 3 步 |
| 43 | 酰胺碱性水解（base_hydrolysis_amide） | verified | `primitive.polar_3center_relay`、`primitive.heterolysis_coordination`、`primitive.cyclic_6center` | 一条模板分散在多条规则 | cyclic_6center 1、polar_3center_relay 1、heterolysis_coordination 1 | 加成 polar；四面体中间体 C–N 离去用异裂；水接力一步断裂用六元环 |
| 44 | Norrish II（γ-H 转移 + β-断裂）（Norrish_II） | verified | `primitive.radical_3center_relay`、`primitive.cyclic_6center` | 一条模板分散在多条规则 | radical_3center_relay 2、cyclic_6center 1 | 激发态 •C–O• 夺 γ-H 用 radical relay（2 步）；激发态酯一步六元环 H 转移并断裂（1 步）；随后 β-断裂另一步 |
| 45 | 氨酯热解离 → 异氰酸酯 + 醇（urethane_dissociation） | verified | `primitive.cyclic_4center` | 一条规则覆盖多条模板 | cyclic_4center 2 | 2 步 |
| 46 | 6π 电环化（electrocyclization） | verified | `primitive.cyclic_6center` | 一条规则覆盖多条模板 | cyclic_6center 2 | 2 步 |
| 47 | Si–O–Si + OH⁻ 碱性水解（base_hydrolysis_siloxane） | verified | `primitive.polar_3center_relay` | 一条规则覆盖多条模板 | polar_3center_relay 2 | OH⁻ 进攻 Si，Si–O 断；2 步 |
| 48 | 酸水解（其余底物，未细分）（acid_hydrolysis） | n/a | — | 无对应规则 | open_4bond_concerted 1、radical_3center_relay 1 | n/a 兜底类，不是一个具体反应；其 2 步实为 Criegee 加合物塌缩、酯 C–O 光解伴 O₂ 捕获 |
| 49 | 受阻酚 + ROO• 供 H（phenol_ArOH_ROO） | verified | `primitive.radical_3center_relay` | 一条规则覆盖多条模板 | radical_3center_relay 2 | 2 步 |
| 50 | 氨酯 + H₃O⁺ 酸水解（acid_hydrolysis_urethane） | verified | `primitive.polar_3center_relay`、`primitive.heterolysis_coordination` | 一条模板分散在多条规则 | polar_3center_relay 1、heterolysis_coordination 1 | 水进攻 polar；离去基以异裂离去 |
| 51 | ³O₂ 夺醛氢（O2_Habs_aldehyde） | verified | `primitive.radical_3center_relay` | 一条规则覆盖多条模板 | radical_3center_relay 1 | 1 步 |
| 52 | 碳正离子 β-C–C 断裂（carbocation_beta_scission） | verified | `primitive.polar_3center_relay` | 一条规则覆盖多条模板 | polar_3center_relay 1 | C⁺ 一侧的 β-断裂；1 步 |
| 53 | 过氧自由基自终止（四氧化物/Russell）（tetroxide_Russell） | verified | `primitive.homolysis_recombination`、`primitive.cyclic_6center` | 一条模板分散在多条规则 | cyclic_6center 1 | 库内来源：生成与分解都是两步，不是协同；两步写法用均裂/复合。案例 56 第 9 步按协同六元环写（规则卡也这样举例） |
| 54 | ROOH + 烷基 C–H 双分子分解（竞争）（ROOH_RH_bimolecular） | verified | `primitive.homolysis_recombination`、`primitive.radical_3center_relay` | 一条模板分散在多条规则 | — | 案例中未出现。原文：O–O 断裂后生成的 RO• 随即夺邻位 C–H；按基元步拆成均裂 + 夺 H 两步 |
| 55 | R• 夺 ROOH 的 O–H（竞争）（R_ROOH_OH_Habs） | qualitative | `primitive.radical_3center_relay` | 一条规则覆盖多条模板 | — | 案例中未出现；按夺 H 归此类 |
| 56 | R• 夺 ROOH 叔 C–H（竞争）（R_ROOH_CH_tert） | verified | `primitive.radical_3center_relay` | 一条规则覆盖多条模板 | — | 案例中未出现 |
| 57 | HO• + ROOH 夺 H（竞争）（HO_ROOH） | verified | `primitive.radical_3center_relay` | 一条规则覆盖多条模板 | — | 案例中未出现 |
| 58 | 仲烷基 ROOH → 酮 + H₂O 分子内（竞争）（ROOH_ketone_H2O） | verified | `primitive.cyclic_4center` | 一条规则覆盖多条模板 | — | 案例中未出现；仲 ROOH 的 α-H 经四元环转到 OH 上，同时断 O–O、成 C=O（按结构推断） |
| 59 | 笼内 RO• + •OH → 酮 + H2O（竞争）（RO_OH_cage_ketone） | verified | `primitive.radical_3center_relay` | 一条规则覆盖多条模板 | — | 案例中未出现；•OH 夺 RO• 的 α-H，随后电子重排成 C=O（歧化型） |
| 60 | 酰基自由基 + O₂ → 酰过氧自由基（acyl_O2） | qualitative | `primitive.homolysis_recombination` | 一条规则覆盖多条模板 | — | 逆向（复合）；与 R• + O₂ 同类 |
| 附 | HCl 协助的六元环 H 转移/脱 HCl（HCl_six_center_H_transfer） | 附加项 | `primitive.cyclic_6center` | 一条规则覆盖多条模板 | cyclic_6center（案例 04） | 案例 04 第 1 步 |

### 分类计数（60 条，不含附加项）

- 一对一：2 条（SET_O2、ozonolysis）
- 一条规则覆盖多条模板：40 条
- 一条模板分散在多条规则：17 条
- 无对应规则：1 条（acid_hydrolysis）
- 附加项 HCl 六元环：一条规则覆盖多条模板（cyclic_6center）。

## 三、按规则反查

| 规则 id | 挂上的库条目 |
|---|---|
| `primitive.single_electron_transfer` | SET_O2 |
| `primitive.energy_transfer` | （无） |
| `primitive.homolysis_recombination` | R_O2_addition、ROOH_OO_homolysis、CC_backbone_homolysis_thermal、cage_R_HOO_recomb、radical_radical_recombination、Norrish_I、excitation、weak_bond_homolysis_SS_CCl_CO、photo_Fries、tetroxide_Russell、ROOH_RH_bimolecular、acyl_O2 |
| `primitive.heterolysis_coordination` | base_hydrolysis_amide、acid_hydrolysis_urethane |
| `primitive.radical_3center_relay` | ROO_RH_Habs、O2_Habs_initiation、C_radical_beta_scission、ROO_intra_Hshift、HO_RH_Habs、RO_beta_scission、alkyl_R_Habs、RO_Habs、acylperoxy_Habs_peracid、ROOH_radical_induced_OO、aldehyde_CH_abs、disproportionation、ESIPT、decarboxylation、Norrish_II、phenol_ArOH_ROO、O2_Habs_aldehyde、ROOH_RH_bimolecular、R_ROOH_OH_Habs、R_ROOH_CH_tert、HO_ROOH、RO_OH_cage_ketone |
| `primitive.polar_3center_relay` | protonation_PT、base_hydrolysis_ester、acid_hydrolysis_ester、P_S_ROOH_reduction、acid_hydrolysis_amide、hemiacetal_fragmentation、peracid_aldehyde_Criegee、singlet_O2、acid_hydrolysis_siloxane、acid_hydrolysis_acetal、keto_enol、lactide_backbiting、nitrile_cyclization_polar、base_hydrolysis_carbonate、base_hydrolysis_amide、base_hydrolysis_siloxane、acid_hydrolysis_urethane、carbocation_beta_scission |
| `primitive.open_4bond_concerted` | acid_hydrolysis_ester、HX_4center_elimination、acid_hydrolysis_amide、hemiacetal_fragmentation、acid_hydrolysis_siloxane、lactide_backbiting |
| `primitive.cyclic_4center` | acid_hydrolysis_ester、HX_4center_elimination、acid_hydrolysis_amide、hemiacetal_fragmentation、peracid_aldehyde_Criegee、singlet_O2、dehydration_4center、keto_enol、lactide_backbiting、decarboxylation、urethane_dissociation、ROOH_ketone_H2O |
| `primitive.cyclic_5center_dipolar` | ozonolysis |
| `primitive.cyclic_6center` | base_hydrolysis_ester、acid_hydrolysis_ester、ester_pyrolysis_6center、HX_4center_elimination、acid_hydrolysis_amide、hemiacetal_fragmentation、peracid_aldehyde_Criegee、singlet_O2、decarboxylation、base_hydrolysis_amide、Norrish_II、electrocyclization、tetroxide_Russell、HCl_six_center_H_transfer（附加项） |

没有库条目的规则：`primitive.energy_transfer`（激发态敏化 ³O₂ → ¹O₂、激发态猝灭）。`primitive.heterolysis_coordination` 只在分散类模板的离去步骤里出现，没有以它为主的条目。


## 四、没有文献数值的条目：按官能团相近的已核模板推广

范围：状态 none 5 条、qualitative 5 条。n/a 2 条不推广：excitation 是激发，不是能垒；acid_hydrolysis 是兜底类。

推广值只表示量级参考，**不是该反应的文献值**，入库时应单列为“推广”，写明推广自哪条模板。只用库内已核（verified）的计算值做推广来源。

| 条目 | 状态 | 推广自 | 为什么相近（具体结构） | 推广带过来的值（物理量类型） | 备注 |
|---|---|---|---|---|---|
| 酰过氧自由基 RC(O)OO• 夺 H → 过酸（acylperoxy_Habs_peracid） | none | ROO• + 烷基 C–H 分子间夺 H（ROO_RH_Habs） | 两者都是过氧自由基末端 O• 夺 C–H 上的 H，经 O···H···C 过渡态；区别只在过氧碳上：酰过氧是 RC(=O)–OO•，烷基过氧是 R–OO• | 仲 C–H 17.01、伯 19.83、叔 14.76 kcal/mol（71.2、83.0、61.8 kJ/mol）；能垒 E‡，是否含 ZPE 未明写 | 本条已存同一自由基的分子内 1,4/1,5-H 转移 24.5–29.6 kcal/mol（ΔE+ZPE），可作旁证，但分子内受环大小影响 |
| 缩醛/糖苷 + H₃O⁺ 酸水解（acid_hydrolysis_acetal） | none | 脂肪族酯 + H₃O⁺ 酸催化水解（acid_hydrolysis_ester），取水进攻那一步 | 都是先把氧质子化，再由水进攻与这个氧相连的碳：缩醛是 R₂C(OR')–O⁺HR'，酯是 RC(OH⁺)–OR'；区别是缩醛碳上没有羰基，进攻时 C–O 同时断（SN2 式） | 水加成 TS 21.6 kcal/mol（90.4 kJ/mol）；ΔG‡ | 来源是张力 β-内酯，只能作量级；若取整条酸水解 24.2 kcal/mol，那是决速的后续步骤，不对应这一步 |
| 碳酸酯 + OH⁻ 碱性水解（base_hydrolysis_carbonate） | none | 酯碱性水解（base_hydrolysis_ester） | 都是 OH⁻ 加成到羰基碳生成四面体中间体，再断 C–O 离去；碳酸酯是 RO–C(=O)–OR，比酯 R–C(=O)–OR 多一个氧 | 乙酸甲酯 + OH⁻ 10.19 kcal/mol（42.6 kJ/mol）；自由能剖面，类型以自由能为主但未逐值注明 | 案例 30 是二芳基碳酸酯，酯条目明确不含芳香酯，推广时注意 |
| 羧基/羧酸根进攻腈 → 环状酰亚胺（nitrile_cyclization_polar） | none | 端羟基回咬分子内酯交换（lactide_backbiting） | 都是分子内氧亲核剂关环：一端的 O（羟基或羧酸根）进攻同一分子内的亲电碳，生成环状中间体；区别是被进攻的是腈鎓 C≡N⁺–H，不是酯羰基 C=O | 46.9 kcal/mol（196.2 kJ/mol），无催化；ΔG‡（298.15 K） | 来源生成五元环内酯；案例 19 关的是六元环，环大小不同 |
| 富电子物种向 O₂ 单电子转移（SET_O2） | none | 不推广 | 库内没有任何电子转移能垒；最接近的是 R• + ³O₂ 复合，但那是成键，不是电子转移 | — | 留空，等计算文献 |
| 杂原子间质子转移（O/N 酸碱）（protonation_PT） | qualitative | 不推广 | 已有定性计算结论：质子化酯羰基在显式水中不是极小点，极易逆向。库内没有杂原子间质子转移的数值；酮–烯醇是 C–H 参与的互变，不相近 | — | 保留定性结论即可 |
| 自由基攻 ROOH 的 O–O（SH2 转移 OH）（ROOH_radical_induced_OO） | qualitative | 不推广 | 库内没有自由基进攻 O–O 的数值。硫醚 + H₂O₂ 是闭壳层亲核进攻，ROOH 均裂是单分子断键，都不是同一类反应 | — | 留空 |
| 烷基自由基歧化（disproportionation） | qualitative | 烷基自由基–自由基复合（radical_radical_recombination） | 反应物相同：两个烷基碳自由基；歧化是一个自由基夺另一个的 β-H，复合是两个单电子配对成 C–C；两者都是自由基–自由基终止，常一起发生 | 无能垒（只有扩散限制速率，MD） | 本条自身的定性描述也是无能垒、扩散限制，推广与之一致。本条已存的 C₂H₅• + HOO• 歧化 15.3 kcal/mol 是另一个自由基，不采用 |
| R• 夺 ROOH 的 O–H（竞争）（R_ROOH_OH_Habs） | qualitative | 本条已存的类似物：C₂H₅• + HOO• 夺 O–H | 都是烷基碳自由基夺过氧的 O–H；区别是被夺的是 HOO• 而不是 ROOH，且 HOO• 本身是自由基 | 三重态 0.7、单重态 11.7 kcal/mol（2.9、49.0 kJ/mol）；ΔE+ZPE | 推广自类似物，不是 ROOH 本身的文献值 |
| 酰基自由基 + O₂ → 酰过氧自由基（acyl_O2） | qualitative | 烷基 R• + ³O₂ → ROO•（R_O2_addition） | 都是碳自由基的单电子与 ³O₂（•O–O•）的一个单电子配对成 C–O 键；区别是酰基碳连着 C=O | 无能垒 | 本条自身定性描述也是无能垒加成，推广与之一致 |

小结：10 条里 7 条可以推广（3 条 none、4 条 qualitative），3 条不推广（SET_O2、protonation_PT、ROOH_radical_induced_OO）。

另外，有数值但数值不属于目标反应本身的条目，不算缺数值，只提醒：Norrish_I 的 2.2–2.6 kcal/mol 来自带 α-杂原子的芳酮；P_S_ROOH_reduction 的 37.3 kcal/mol 来自硫醚 + H₂O₂；lactide_backbiting 的 46.9 kcal/mol 来自生成五元环内酯的 γ-羟基酯。

## 五、联动方案（建议，未实施）

**结论：能挂，但规则 id 只能定位到一组模板，定位不到具体模板。** 10 条规则是拓扑基元，`radical_3center_relay` 一条就挂了 22 个库条目，能垒从 HO• 夺 H 的约 2 kJ/mol 到 ³O₂ 夺 C–H 的 212.6 kJ/mol。所以联动要两级：规则 id 缩小范围，官能团模板对上具体反应。

最简单的做法：

1. 每个库条目加一个字段 `rule_ids`，写它能由哪些规则完成（就是第二节“挂载规则”一栏）。不新增规则，不改规则卡。
2. 把库压成短表，按 `rule_ids` 排在对应规则卡下面，一起放进系统提示里规则卡所在的位置。每行只写：模板反应、能垒、物理量类型、适用范围；推广条目前标“推广”并写推广自哪条。完整 9 项字段留在库文件里，不进提示。
3. 模型提交某一步时，已经写了 rule_id 和角色对应的原子，引擎也知道这一步前后的结构。它在该规则下的模板里按官能团找对应的那条，引用这条的能垒和适用范围来判断这一步是否合理。同一条规则下官能团对不上的模板不参与比较。
4. 库里没有的反应，模型按官能团找最接近的模板类比，并说明类比自哪条，和第四节的推广做法一样。

不建议另加一个按 rule_id 查库的工具：多一个工具、多一轮调用，而库本身不大，直接放进提示就够了。

**和专家笔记的分工：**
- 数据库：放数值，以及数值之间的比较，例如 ROOH 单分子 O–O 均裂 2.09 eV 高于 ROOH + C–H 双分子分解 1.02 eV；六元环与四中心的比较。
- 笔记：只留数值表达不了的原则，即激发态、电荷分离（不写两性离子）、超配位。
- 审查员：去掉。
- 笔记里“能量最低化”“断键时的承接”“弱键先断”“环张力”这几条带有排序意味，和数据库的数值比较有重叠。是否删减由用户决定，这里只指出重叠。v31“电荷分离”一条的原文用了材料名称来限定，不符合官能团写法的规矩，可顺手改成官能团说法。

**历史核对：** 没有查到以前做过“库挂规则”并失败的记录。相关的历史决定有两条：一是 71 条按官能团写的规则已被 10 条拓扑基元取代，所以不能为了挂库把规则拆回按官能团写；二是用户反对在回执里替模型补提示（例如 rule_id 写错时提示最接近的规则名），所以联动只把数据摆给模型，不在回执里加判断或建议。
