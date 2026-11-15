> Historical README preserved from commit 2d29032005ba76c888ae953b148efff16c2fa640. Claims and limitations below describe earlier versions; current results are in ../mechanism/VALIDATION.md (relative to repository root).

# 面向高分子的规则驱动反应路径生成工具

## 当前机理生成内核

新入口见 [mechanism/README.md](../mechanism/README.md)：默认内存搜索，支持目标路径、无目标网络、可选中间体和真实续链上下文。本轮 22 项典型体系均通过；PBAT 按 AA/AT/TT 分链段，合计 24 个模型、87 个事件逐步回放。能量与电子态证据不足处保留待定，未运行 DFT。

[覆盖与限制](../mechanism/reports/coverage.json) · [逐步路径与能量](../mechanism/reports/典型路径与能量.txt)

下文与原 `outputs/` 保留为旧版实验记录；当前内核能力和复现命令以 `mechanism/` 为准。

项目仓库：[polymer-pathway-toolkit](https://github.com/Meng-Xiangze/polymer-pathway-toolkit)（私有）。

这是一套以高分子为重点、探索当前已支持的碳、氢、氧、氯体系的反应路径原型。程序按完整分子图、通用键变化及部分官能团规则生成候选步骤，跟踪原子、电子态、光子和模型能量。对长链和复杂连接结构，A 表示活动区、F 表示冻结的其余连通片段、p 表示真实跨界键；区域工具可在给定完整结构中按反应需要扩展活动范围，不凭截断边界虚构链端或氢。

区域表达和按需扩展目前用于给定图的编辑与路径回放；搜索仍受有限完整邻域、保护边界和预算限制。尤其是 PBAT 候选触及封端时，需要扩展真实链段后重搜，程序尚未自动对无限链或复杂交联网络完成全面搜索。

光氧、热氧、热解与其他无氧反应均是潜在应用：氧气是否参与和是否允许吸光是相互独立的建模条件。路径目标可以因研究问题而变化，必经中间体不会由程序预先硬编码；具体覆盖仍取决于已实现的规则、初始物料和搜索范围。

甲烷、乙烯、苯、乙酸乙酯等小分子用于规则探索和验证；PE、PP、PBAT 和 PVC 是高分子有限模型实例。CO₂ 和苯是示例中的不同搜索目标。仓库保留历史 PE/PP 与 PBAT 搜索记录；当前实现不代表已覆盖所有元素、所有反应族或任意高分子网络。仓库内不包含对话记录、凭证或外部热化学／光谱数据库。

## 方法

- **反应和原子映射**：分子图使用明确的 C、H、O、Cl 原子及键级；规则生成抽氢、自由基加成、裂解、重组、过氧键相关反应、酯消除等候选。过氧键氧转移允许碳中心自由基及与 H/C 相连的 OH/RO 单中心氧自由基作为受体；离去侧 O 保留已有 H/C 键，不把原子 O 或 O–O–O 模式泛化进此反应族，也不隐含任意醚／酯 C–O 置换。基态 O₂ 单独按开壳层处理。这些都是规则可达的候选，而非速率排名或实验确认。
- **含氯热反应候选**：`halogen_rules.py` 按中性局部 C(Cl)–C(H) 结构生成协同脱 HCl 候选；`thermal_pi_rules.py` 按结构生成热 6π 电环化及逆反应、1,5-H 迁移和特定 1,4-H₂ 脱除候选，非 PVC 专属模板。协同事件中的多项键变化只记录一次，是否有相应过渡态、构型及能垒仍待验证。C–Cl、H–Cl、Cl–Cl、O–Cl 键能使用可编辑工程估值，未经具体物种校准。
- **中性态约束**：输入和新生成物种统一排除离子及带电荷分离的中间体，也不启用依赖电荷分离的原子转移模板。唯一的表示例外是**独立的中性 CO**：其闭壳层 Lewis 结构可编码为 `[C-]#[O+]`；这不把它当成离子反应中心，也不会放开其他带电结构。另有专门的 CO 与末端过氧自由基氧转移规则，形成 CO₂ 与 OH/RO，不依靠形式电荷定义反应性。当前还排除同一连通物种具有三个或更多未成对电子的候选，分别独立的单自由基不按一个三自由基计数。这些是搜索范围，不是断言实际化学中不存在相应物种。
- **光化学**：只有普通、闭壳层、中性的单分子进入吸光入口，排除直接激发自由基和 O₂。羰基吸收后使用独立的 C·—O· 形式双自由基电子态节点，保留 σ 键；形式键级变化是电子图示而不是已确认的 σ 断裂。过氧基吸光和后续 O–O 断裂作为不同记录事件，并不声称激发态一定存在稳定极小值。后续电子态转换、氢／氧转移或断裂不额外计光子。
- **共振与能量**：适用的共振画法归并为同一状态；自旋标签独立保存。共振重绘、电子态图示调整与实际断键、成键或键级变化分开记录，并保留可回放的组合 `edits`。使用可编辑的平均键能表和 O₂／HO₂ 等片段项估算形式反应能，键能值为零时原样保留。已知的 O₂ 电子项值单独记账；激发态能量没有依据时态修正总值为待定，不按零处理。键能值不等于活化势垒、激发态精确能量或光子波长。
- **基元候选与氧气态**：`elementary_event_network.py` 分别记录吸光、电子态转换和化学图变化；有文献支持的协同多键变化保持为同一事件。`quantum_elementary_rules.py` 以局部功能团生成 QOOH 成环及 Korcek 环化／两个裂解方向；对具体 PBAT 位点的构象、过渡态和自旋面仍待验证。O₂ 进料标记 X³Σg⁻；生成的 O₂ 无明确证据时标为 unknown，a¹Δg 和 b¹Σg⁺ 与其独立。条件性能量转移支路不是证明必然产生单重态氧。文献和适用范围见 [基元规则证据清单](../outputs/elementary_rule_evidence.md)。
- **长链与区域**：完整图是权威结构；A 为当前活动原子，Fᵢ 为冻结连通片段，pⱼ 为真实跨界键。`region_graph.py` 提供按需扩展和逐步编辑；边界不足返回 `window_insufficient`，不会通过边界切割创造氢或链端。已保存的 PE/PP 路径可在有限延伸邻域中重新回放并按 A/F/p 表示。现阶段 A/F 层用于结构表示与回放，**并非对无限交联网络完成了全面搜索**。
- **PBAT 示例**：`pbat_models.py` 构造 AA、AT、TT 局部邻域；A 是己二酸片段，T 是对苯二甲酸片段，通过丁二醇桥连接。外侧甲酯是受保护的有限模型边界，不允许用端基人为提供反应。`search_pbat.py` 可按羰基、丁二醇、己二酸和芳环碳分层探索；不假设共聚组成比例。其初始氧气数默认是两个，可由 `--oxygen-molecules` 更改；它与 `--max-photons` 相互独立。

## 安装

建议新建虚拟环境，安装依赖：

```bash
python -m pip install -r requirements.txt
```

开发环境测试使用 Python 3.14、RDKit 2026.09.2、NetworkX 3.6、NumPy 2.5、PyYAML 6、Matplotlib 3.11 和 Pillow 12。绘制中文图片需要 Microsoft YaHei、Noto Sans CJK SC 或其他可用的中文字体；也可用环境变量 `POLYMER_CJK_FONT` 指向本机字体文件。

## 恢复示例和运行检查

原始搜索记录和9条典型 PE/PP 路径位于 `examples/`，使用 gzip 保存。先恢复，脚本会验证压缩文件和内容的 SHA-256：

```bash
python scripts/restore_examples.py
python outputs/check_region_graph.py
python outputs/check_oxygen_transfer.py
python outputs/check_neutral_state_policy.py
python outputs/check_ethylene_v5.py
python outputs/check_reaction_center_resonance.py
python outputs/check_bond_explicit_search.py
python outputs/check_explicit_excitation.py
python outputs/check_quantum_elementary_rules.py
python outputs/check_carbonyl_alpha.py
python outputs/check_radical_policy.py
python outputs/check_path_constraints.py
python outputs/check_state_events.py
python outputs/check_elementary_event_network.py
python outputs/check_pbat_elementary_reporting.py
python outputs/check_halogen_rules.py
python outputs/check_thermal_pi_rules.py
python outputs/check_aromatic_product_energy.py
python outputs/check_pvc_search.py
python outputs/check_pvc_hcl_budget.py
python outputs/check_pvc_sixpi_audit.py
python outputs/check_long_chain_extension.py
python outputs/check_normalized_region_paths.py
```

恢复脚本默认拒绝覆盖内容不同的现有结果；明确需要恢复示例时可使用 `--force`。

PBAT 的压缩样例保留可追溯的历史搜索记录。旧 `pbat_typical_paths.json`、`pbat_region_paths.json` 及其相关图片是允许电荷分离时生成的历史结果，不能作为当前筛选结论；其中旧丁二醇碳五步候选含 `O⁺=C⁻`，已明确撤回。旧 AT 原始全集不随仓库分发；历史已选候选的模型、状态和步骤留在旧典型 JSON 中以供追溯。`outputs/pbat_neutral_routes.md` 是后续中性规则下的历史报告，`outputs/pbat_routes.md` 是撤回说明。

[已保存的 PBAT 分步报告](../outputs/pbat_elementary_routes.md)及相关数据是提交 [`355df59`](https://github.com/Meng-Xiangze/polymer-pathway-toolkit/commit/355df59e346754a54e4517f76467f35f443c276e) 的历史快照；本轮新增氯和热反应规则后，其源码哈希与当前版本不同。静态报告可直接阅读；要按保存数据通过严格源码哈希检查并重生成，应检出该提交及其示例，不把旧结果当作当前规则重新搜索所得。旧通用搜索 JSON 同样是该提交下的示例快照。

检查包括多端口冻结网络的连接、扩窗与预算失败、原子和键编辑回放、吸光资格和次数、共振一致性，以及9条代表路径的有限延伸比较。归一化结果中的原始 H、O 通常没有单独源映射；程序给对称等价原子分配持续的内部标记，不能将该标记视为实验区分的同位素身份。

PE/PP 九条路径生成于旧规则。此前复验表明记录不包含当时约束下的带电物种；其中 PE 主链 C2 和 PP 主链 C2 的两条双光子路径曾使用宽泛的旧 `atom transfer / pi rearrangement` 标签。该模板已移除，两个旧步骤曾在专门的 `CO peroxide oxygen transfer` 规则产生相同产物时通过迁移复验；当时九条路径的 73 步通过有限长链回放。这些历史检查并不自动证明旧路径符合后来新增的电子态及多自由基限制；它们仍是有限模型候选，不证明无限链上的动力学可行性。

其中 `check_reaction_center_resonance.py` 还用 PBAT 的 TT 芳香邻域检查实际反应中心、保护边界以及羰基激发后的候选分支，运行时间会比小分子检查长。

重新生成区域表达及手机长图：

```bash
python outputs/normalize_region_paths.py
python outputs/check_normalized_region_paths.py
python outputs/draw_pe_pp_mobile.py
```

结果写在 `outputs/pe_pp_region_paths.json` 和 `outputs/pe_pp_region_mobile.png`。公式由保存的历史结构图生成；原路径和净能量记录保留在已恢复的示例文件中。这一步只重绘旧记录，不重新生成或筛选反应网络。

用已恢复的 PBAT 代表路径生成 A/F/p 图和手机长图：

```bash
python outputs/normalize_pbat_paths.py
python outputs/draw_pbat_mobile.py
```

默认读取 `outputs/pbat_neutral_typical_paths.json`，输出 `outputs/pbat_neutral_region_paths.json` 和 `outputs/pbat_neutral_mobile.png`。回放按当前图的净变化、实际电子属性变化和已记录的物理反应中心展开活动区；即使共振后的净变化抵消了实际吸光位置，也会保留那个物理位置。旧式文件若只记录净编辑，不能将其称为已确定的真实反应中心。环的不同 Kekulé 画法只有在带映射的规范芳香图相同且连接一致时才允许对齐，图中环闭合标记保留键级。

PBAT 回放从丁二醇桥、两侧内羰基、相连氢及 O₂ 开始，把受保护的人工封端留在 F 中；F 是输入有限图中的冻结部分，不能当作已搜索的无限聚合物。TT 吸光候选的初始吸光位点 C1/O2 与产生 CO₂ 的 C3 不同：前者邻接受保护的外侧封端，图层标记“待扩窗”，需要真实链延伸后重查。展示路径的吸光数不证明搜索空间中的全局最小值。

## 探索新体系

通用命令行入口可根据 SMILES 反应物搜索指定 SMILES 或 SMARTS 目标。下面以乙烷生成甲基自由基为简单的无氧、无光测试；结果为规则生成的候选，不是实际反应速率预测：

```bash
python outputs/search_reaction_paths.py --reactant CC --target-smiles "[CH3]" --depth 2 --budget 20 --max-paths 2 --out reaction_paths.json
```

重复 `--reactant` 可以设置多个独立分子。`--oxygen-molecules` 和 `--max-photons` 分别控制额外基态 O₂ 数与吸光上限，默认均为 0；例如只加 `--oxygen-molecules 2` 允许有氧暗反应。目标使用 `--target-smiles` 匹配完整物种，或使用 `--target-smarts` 匹配单个物种中的子结构，两者选一。

中间物种约束默认全空。需要时可重复 `--via-smiles`，要求各指定物种均在目标之前生成，但不限制彼此次序；重复 `--ordered-smiles` 则要求按参数给出的顺序生成，每个事件最多推进一个顺序要求。初始物料不自动满足中间物种条件；目标与尚缺少的中间物种同时出现也不能视作先后发生。事件中已有的旁观分子不算新生成。纯电子态转换不能用来伪造中间物种生成；化学事件所形成的待赋态片段在后续电子赋态后可以作为可匹配产物。这些约束检查的是**物种出现历史**，并不证明目标原子经过了该中间物种。

程序按化学图匹配 O₂ 时不指定其电子态；要分别判断 O₂ 的 X³Σg⁻、a¹Δg、b¹Σg⁺ 或 unknown，需检查结果记录中的状态标签，而不能从 SMILES 目标推定。普通未受约束的目标若已在初始物料中，可返回零步结果。搜索受规则族、束宽、深度、原子数和预算限制，找不到路径并不等于不存在。

反应网络本身不会自动加入氧气或触发吸光。以下直接使用网络接口，只枚举正丁烷的**无氧、无光单步候选**；例如均裂的存在仅表示图规则允许，不代表在某个温度下势垒或速率已经确定：

```bash
python -c "import sys; sys.path.insert(0,'outputs'); from elementary_event_network import ElementaryBondNetwork; n=ElementaryBondNetwork(); r=n.initial('CCCC'); e=n.candidates((r,))[0]; print(e['family'], e['products'], e['photons'])"
```

若要研究无氧热解或其他目标，可在网络接口中自行设置初始分子与目标并构建搜索。是否调用 `excitation()`、是否把氧气加入初始集合分别由调用者决定；两者不能互相推定。下述 PBAT 及旧聚合物示例命令默认各使用两分子氧气；PBAT CLI 可通过 `--oxygen-molecules 0` 排除外加氧气。

当前 PBAT 入口使用显式事件网络；下面是有限预算的示例，不预设必经中间体。若没有找到路径，应扩大窗口或预算后再判断：

```bash
python outputs/search_pbat.py --case AT --goals BDO --beam 4 --depth 6 --budget 30 --local 32 --max-photons 1 --root-balanced --out pbat_AT_elementary_paths.json
python outputs/report_pbat_elementary.py
python outputs/normalize_pbat_elementary.py
python outputs/draw_pbat_elementary.py
```

例如，将示例改为无外加 O₂、无吸光的热过程，可对搜索命令增加 `--oxygen-molecules 0 --max-photons 0`。这只改变初始条件，PBAT 自身仍含氧原子，也不保证给定预算内一定产生 CO₂。

报告脚本读取 `outputs/pbat_*_elementary_paths.json` 中已完成且源码哈希相符的搜索；输出典型路径 JSON 和 Markdown。若保留的旧搜索文件与当前代码哈希不符，报告脚本会拒绝混用，应迁移旧文件或检出其对应提交。归一化脚本重放记录的原子、键、电子态和 A/F/p 区域，绘图脚本使用该结果生成手机长图。报告、区域文件和图片依赖**实际完成的搜索结果**；仓库中的历史压缩样例并不冒充新规则结果。代表路径的吸光次数只针对所展示序列，并非全局最小值。绘图继续使用 `POLYMER_CJK_FONT` 及系统中文字体回退。

PVC 热解的有限链段搜索以饱和链作为唯一初始物，不加光、O₂ 或预设中间体。目标是从链段真正释放的独立中性苯 C₆H₆，而非仍连接聚合物的苯环；苯身份要通过芳香结构核验。下面是一组可调整的有限预算，是否找到路径依赖搜索条件：

已完成的两组有效搜索分别记录在 [4 单元 PVC 苯路径](../outputs/pvc4_benzene_routes_v3.md)和 [6 单元 PVC 苯路径](../outputs/pvc6_benzene_routes_v3.md)：各 40 条搜索候选，可能包含位点或顺序相近的重复项，不等于 40 种独立机理。6 单元报告选择 3 条共 20 步展示，包括自由基闭环和热 6π 电环化等候选。此前只按 C₆H₆ 和环形特征筛选、可能误把累积双键环判为苯的旧结果已撤回；不能把这些旧结果当作有效苯路径。

```bash
python outputs/pvc_models.py --repeats 4
python outputs/search_pvc_benzene.py --repeats 4 --beam 8 --depth 10 --budget 50 --local 48 --out pvc4_benzene_search.json
python outputs/report_pvc_benzene.py --input pvc4_benzene_search.json --out pvc4_benzene_routes.md --region-json pvc4_benzene_region.json
python outputs/draw_pvc_benzene.py --input pvc4_benzene_region.json --out pvc4_benzene_mobile.png
```

### 6π 路径与三分子 HCl

[6π 路径完整对照](../outputs/pvc_sixpi_comparison.md)对比了三条逐步回放的记录，共 20 步；反应式保留真实残链、氯去向和苯碳映射：

- 旧自由搜索：六单元窗口中一条 6π 候选经 7 步产生苯和 4 个 HCl，全部终态的形式键能差为 +568 kJ/mol。
- [同起点删步核查](../outputs/pvc_sixpi_counterfactual.md)：省去该候选第 1 步，从相同饱和链起点按余下已知反应中心重新枚举，6 步得到苯和 3 个 HCl，形式键能差 +513 kJ/mol。这是**有引导的反事实规则回放**，不冒充自由搜索；旧路径作为原搜索记录仍然有效。
- 新自由搜索：四单元饱和链起步、不预设中间体，找到一条 7 步经 6π 产生苯的候选，累计与净 HCl 都为 3，形式键能差 +513 kJ/mol。不同窗口的初末态不同，不能把四单元和六单元的总能量直接比较，即使数值恰好相同。

新搜索将 HCl 的映射氯用于计数：净存在数和累计新生成数均要求为 3，不能把先生成 4 个再消耗 1 个记成三次。实际发生过的成环族和 6π 历史参与束宽分层；6π 不作为必经条件。四单元扩展 283 个状态，得到 35 条候选，其中 12 条记录到 6π 族；六单元扩展 289 个状态，得到 24 条候选，其中 4 条记录到 6π 族，但这些候选都包含游离 H，故未作为典型路线展示。候选条数不是独立机理数或反应产率。

三条展示记录的成环碳均已追踪至最终游离苯。形式能量包括所有保留残链和 HCl，不代表苯的单独生成焓；删去一步后图规则仍可回放，也不能推断两条路线的活化势垒、构象或动力学等价。

恢复示例数据后，可重跑有引导核查及生成对照图：

```bash
python outputs/audit_pvc_sixpi.py
python outputs/report_pvc_sixpi_comparison.py
python outputs/draw_pvc_benzene.py --comparison --input pvc_sixpi_comparison.json --out pvc_sixpi_comparison_mobile.png
```

也可以从饱和 PVC 独立重搜，在净与累计 HCl 都为 3 的条件下保留机制多样性：

```bash
python outputs/search_pvc_hcl_budget.py --repeats 4 --hcl-budget 3 --beam 32 --depth 10 --budget 320 --local 64 --out pvc4_hcl3_budget.json
python outputs/search_pvc_hcl_budget.py --repeats 6 --hcl-budget 3 --beam 32 --depth 10 --budget 320 --local 64 --out pvc6_hcl3_budget.json
```

两者都是有限深度和束宽内的候选搜索；每个族的结果存储设有限额。搜索起始只有饱和 PVC，不加入或指定 6π 中间体，也不使用外加氧气、光或 DFT。

链两端受保护，人工封端原子及其氢不参与反应；局部结构接近边界时须扩展真实链段再重搜。搜索按结构和反应族保留有限多样性，并不指定必须先脱 HCl 或先形成某个特定中间体。平均键能数值是形式筛选差，不是活化势垒；苯环芳香稳定化、链共轭、构象、固相效应与实验温度均未由该键能表定量描述。

搜索简单有限模型，例如：

```bash
python outputs/search_explicit_polymer.py --model CCCCC --target 2 --beam 24 --depth 14 --budget 650 --out pe_search.json
```

PBAT 的结构自检与一个小规模试运行：

```bash
python outputs/pbat_models.py --out outputs/pbat_models.json
python outputs/search_pbat.py --case AT --goals carbonyl,BDO,adipate,aryl --beam 4 --depth 10 --budget 80 --out pbat_AT_paths.json
python outputs/search_pbat.py --case AT --goals BDO --beam 14 --depth 6 --budget 80 --local 32 --max-photons 0 --root-balanced --out pbat_AT_BDO_neutral_paths.json
```

`AA`、`AT`、`TT` 为有限相邻单元；`AT` 和反向 `TA` 作为同一类邻域。按目标碳来源分层不意味着中间体或反应机理被指定。丁二醇和芳环等分支是否被找到，取决于窗口、深度、每层束宽、各局部反应候选上限和计算预算；未找到不代表不可能。初始样例有两分子 O₂，这是搜索物料预算而非氧气计量上限。

保存的本轮丁二醇中性搜索是在新增 CO 专用氧转移规则之前启动的，虽然受中性态约束，它并未覆盖这一后续新增的反应族。当前命令使用最新规则重新搜索，与保存结果的覆盖范围可能不同；已选路径另按最终规则回放。

## PMMA 生成 MMA：光照与氧气分别控制

PMMA 示例从饱和的头尾连接链段出发，以完整、独立、中性 MMA 为目标，不预置自由基或必经中间体，也不依赖原始端基引发。链内断裂产生的新自由基断端可以继续反应；这与假设初始材料已有活性端基不同。

```bash
python outputs/search_pmma_mma.py --oxygen-molecules 0 --max-photons 0 --beam 6 --depth 6 --budget 35 --out pmma_dark_o0.json
python outputs/search_pmma_mma.py --oxygen-molecules 2 --max-photons 0 --beam 8 --depth 8 --budget 90 --out pmma_dark_o2.json
python outputs/search_pmma_mma.py --oxygen-molecules 0 --max-photons 1 --beam 8 --depth 10 --budget 140 --out pmma_light_o0.json
python outputs/search_pmma_mma.py --oxygen-molecules 2 --max-photons 1 --beam 10 --depth 10 --budget 280 --out pmma_light_o2.json
python outputs/report_pmma_mma.py
python outputs/draw_pmma_mobile.py
```

[PMMA 四工况报告](../outputs/pmma_mma_comparison.md)按实际吸光与 O₂ 事件分组；允许光照或氧气不要求每条路径必须用到它们。报告从原始物料重新回放事件子序列，删除能省去的吸光／电子退激回环和分离分子旁支，但不声称证明了全反应网络的最少光子数或机理必要性。

`search_pmma_mma_balanced.py`复用同一反应生成器，另按首个真实化学事件的族、键变化类型和电子态来源轮流分配前沿名额。它不规定必须经过哪种物种或反应族，并记录每层候选与保留数量。可用它检查单纯扩大存储配额仍无法解决的束排序遗漏：

```bash
python outputs/search_pmma_mma_balanced.py --oxygen-molecules 0 --max-photons 1 --beam 12 --depth 10 --budget 200 --class-cap 128 --out pmma_light_o0_balanced.json
python outputs/search_pmma_mma_balanced.py --oxygen-molecules 2 --max-photons 1 --beam 12 --depth 10 --budget 280 --class-cap 128 --out pmma_light_o2_balanced.json
```

补充结果必须先完成，报告再通过重复的 `--extra 文件名` 参数合并；每次搜索的源码哈希和预算分别核验，合计命中包含重复候选，不能作为独立机制数。

事件族数超过固定束宽时仍可能整族遗漏。`search_pmma_mma_adaptive.py`将束宽作为软下限，按实际出现的族和电子态／片段分离分支增加名额；总展开预算和每层硬上限仍然有效，超限会在 trace 中明确记录。它没有指定必须发生光裂解或任何其他事件。

```bash
python outputs/search_pmma_mma_adaptive.py --oxygen-molecules 0 --max-photons 1 --beam 12 --family-cap 64 --depth 10 --budget 600 --class-cap 128 --out pmma_light_o0_adaptive.json
python outputs/report_pmma_mma.py --extra pmma_light_o0_wide.json --extra pmma_light_o2_wide.json --extra pmma_light_o0_balanced.json --extra pmma_light_o2_balanced.json --extra pmma_light_o0_adaptive.json --boundary-replay outputs/pmma_boundary_extension_audit.json
python outputs/draw_pmma_mobile.py
```

[聚合物边界规范](../outputs/polymer_boundary_method.md)区分已经存在于图中的 A/F 跨界键与尚未展开的原始续链口。含开放续链口的组分不能仅凭补价 SMILES 识别为游离小分子。`polymer_boundary.py`提供通用端口归属与完整性判断；其 PMMA 适配器遇到端口候选时接入真实重复结构后重判。它目前是线性链适配器，不能直接用于多口相连的交联网络。

最终代表路径另经双侧各增加一个完整 PMMA 重复单元后的逐事件重新枚举，检查同一映射 MMA、全部物料、电子态、光子数及形式键能差。该检查是有引导的有限扩窗回放，不冒充扩大窗口后的自由搜索。涉及保护边界的其他候选单独记录，尚未自动动态扩域覆盖整个无限网络。

本轮选出六条代表、23 个事件并全部通过扩窗回放。包括主链均裂后释放 MMA、酯侧基均裂引发、³O₂ 抽氢引发，以及从初始酯羰基吸光开始的候选。吸光酯酰基–O 断裂路线的形式总键能差为 +522 kJ/mol；激发态实际能量和旁生甲氧基片段电子态仍待定，这个数不是光子能量。MMA 来自邻近完整重复结构，受损侧酯单元另留在残链中。本轮未保留下光和 O₂ 都实际参与的独立典型序列；这不排除其他更长或未覆盖的路径。

```bash
python outputs/check_pmma_search.py
python outputs/check_pmma_rule_coverage.py
python outputs/check_pmma_reporting.py
```

## 使用边界

光谱与通道量子产率需要另行提供，缺失值不能作为零。当前直接光激发模板覆盖羰基和过氧键，尚未覆盖苯环自身直接吸收；芳香体系的共振与稳定能修正未由当前平均键能表充分描述，相关形式估值需单独标记。程序可以记录条件性的自旋态转换和片段相关性，但不计算跃迁概率、笼效应、扩散、固相形貌或路径通量。

PBAT 示例中，羰基暗参考可包含高吸热的均裂引发。各条路线仅是规则和有限预算下的候选，并非机理、势垒、波长或速率的结论；旧丁二醇碳候选因含电荷分离已撤回，不能继续引用其净能量作为当前结果。

聚合物搜索使用有限分子邻域和预算截断；A/F/p 图层保留完整给定结构的连接关系，但不应把短链或有限延伸示例称为已经完成无限链／复杂交联网络的动力学模拟。无 DFT：该程序不会执行量子化学计算。

当共振重绘涉及保护边界时，候选记录会设置 `resonance_requires_boundary_expansion=True`；当前 PBAT 搜索器保存该标记，但尚不会据此自动对完整网络扩窗后重搜。此类步骤仍需扩窗核查，不能当作边界已验证。单次局部反应会受原子数及候选数量预算限制；预算不足不代表没有该反应。

乙酸乙酯光谱演示程序 `outputs/ethyl_acetate_photo_analysis.py` 和 `outputs/check_photo_rules.py` 保留供扩展；它们还需未随仓库分发的 MCM 光谱数据、乙酸乙酯截面数据及 GRI/RMG/NASA 热化学输入，不能仅凭本仓库运行。默认的键能及区域检查不依赖这些外部数据文件。

