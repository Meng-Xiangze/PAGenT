# 规则生成聚合物光氧化候选路径

这是一套用于探索含碳、氢、氧体系的反应网络原型。程序按通用键变化和部分官能团规则生成候选步骤，跟踪原子、光子和模型能量，可搜索首次形成 CO₂ 的路径。目标是把候选过程展开成可检查的步骤，供后续针对具体体系计算与比较。

当前已有甲烷、乙烯、苯、乙酸乙酯、PE、PP 的开发记录；本仓库保留 PE/PP 示例，以及 PBAT 有限模型的搜索记录和候选路径。没有为搜索预先指定必经中间体。仓库内不包含对话记录、凭证或外部热化学／光谱数据库。

## 方法

- **反应和原子映射**：分子图使用明确的 C、H、O 原子及键级；规则生成抽氢、自由基加成、裂解、重组、过氧键相关反应、酯消除等候选。过氧键氧转移允许碳中心自由基及与 H/C 相连的 OH/RO 单中心氧自由基作为受体；离去侧 O 保留已有 H/C 键，不把原子 O 或 O–O–O 模式泛化进此反应族，也不隐含任意醚／酯 C–O 置换。基态 O₂ 单独按开壳层处理。这些都是规则可达的候选，而非速率排名或实验确认。
- **光化学**：只有基态、闭壳层、中性的单分子进入吸光入口，排除直接激发自由基和 O₂。羰基吸收后使用独立的 C·—O· 双自由基电子态节点，保留 σ 键；后续由图规则展开并计入同一吸光事件。过氧键光解生成自由基对。
- **共振与能量**：适用的共振画法归并为同一状态；自旋标签独立保存。暗反应记录将反应前重绘共振式的 `resonance_edits` 与实际断键、成键或键级变化的 `physical_edits` 分开，并保留可直接回放的组合 `edits`。参与物、保护位点及局部候选分层按实际反应中心检查，避免把共振重绘当成真实反应。使用可编辑的平均键能表和 O₂／HO₂ 等片段项估算反应焓，反应的键能值为零时原样保留。键能值不等于活化势垒、激发态精确能量或光子波长。
- **长链与区域**：完整图是权威结构；A 为当前活动原子，Fᵢ 为冻结连通片段，pⱼ 为真实跨界键。`region_graph.py` 提供按需扩展和逐步编辑；边界不足返回 `window_insufficient`，不会通过边界切割创造氢或链端。已保存的 PE/PP 路径可在有限延伸邻域中重新回放并按 A/F/p 表示。现阶段 A/F 层用于结构表示与回放，**并非对无限交联网络完成了全面搜索**。
- **PBAT**：`pbat_models.py` 构造 AA、AT、TT 局部邻域；A 是己二酸片段，T 是对苯二甲酸片段，通过丁二醇桥连接。外侧甲酯是受保护的有限模型边界，不允许用端基人为提供反应。`search_pbat.py` 可按羰基、丁二醇、己二酸和芳环碳分层探索；不假设共聚组成比例。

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
python outputs/check_ethylene_v5.py
python outputs/check_reaction_center_resonance.py
python outputs/check_bond_explicit_search.py
python outputs/check_explicit_excitation.py
python outputs/check_long_chain_extension.py
python outputs/check_normalized_region_paths.py
```

恢复脚本默认拒绝覆盖内容不同的现有结果；明确需要恢复示例时可使用 `--force`。

PBAT 的压缩示例包括 10 条已审计候选的完整模型、起始物、逐步状态和步骤；另保存其中 AA、TT、丁二醇暗路径的四组原始搜索记录。旧 AT 原始全集不随仓库分发，但相关已选候选所需的模型、状态和步骤都记录在 `pbat_typical_paths.json`。`outputs/pbat_routes.md` 记载分子级因果裁剪、每步能量与局限。报告中提及的其他历史搜索结果只记录统计，不在仓库中提供；中止的多光子搜索不列为已完成结果。

检查包括多端口冻结网络的连接、扩窗与预算失败、原子和键编辑回放、吸光资格和次数、共振一致性，以及9条代表路径的有限延伸比较。归一化结果中的原始 H、O 通常没有单独源映射；程序给对称等价原子分配持续的内部标记，不能将该标记视为实验区分的同位素身份。

其中 `check_reaction_center_resonance.py` 还用 PBAT 的 TT 芳香邻域检查实际反应中心、保护边界以及羰基激发后的候选分支，运行时间会比小分子检查长。

重新生成区域表达及手机长图：

```bash
python outputs/normalize_region_paths.py
python outputs/check_normalized_region_paths.py
python outputs/draw_pe_pp_mobile.py
```

结果写在 `outputs/pe_pp_region_paths.json` 和 `outputs/pe_pp_region_mobile.png`。公式由保存的结构图生成；原路径和净能量记录保留在已恢复的示例文件中。

用已恢复的 PBAT 代表路径生成 A/F/p 图和手机长图：

```bash
python outputs/normalize_pbat_paths.py
python outputs/draw_pbat_mobile.py
```

默认输出 `outputs/pbat_region_paths.json` 和 `outputs/pbat_paths_mobile.png`。回放按当前图的净变化、实际电子属性变化和已记录的物理反应中心展开活动区；即使共振后的净变化抵消了实际吸光位置，也会保留那个物理位置。旧式文件若只记录净编辑，不能将其称为已确定的真实反应中心。环的不同 Kekulé 画法只有在带映射的规范芳香图相同且连接一致时才允许对齐，图中环闭合标记保留键级。

PBAT 回放从丁二醇桥、两侧内羰基、相连氢及 O₂ 开始，把受保护的人工封端留在 F 中；F 是输入有限图中的冻结部分，不能当作已搜索的无限聚合物。TT 吸光候选的初始吸光位点 C1/O2 与产生 CO₂ 的 C3 不同：前者邻接受保护的外侧封端，图层标记“待扩窗”，需要真实链延伸后重查。图中 AA、TT、AT 六条路径只是选择展示，路径的吸光数不证明搜索空间中的全局最小值。

## 探索新体系

搜索简单有限模型，例如：

```bash
python outputs/search_explicit_polymer.py --model CCCCC --target 2 --beam 24 --depth 14 --budget 650 --out pe_search.json
```

PBAT 的结构自检与一个小规模试运行：

```bash
python outputs/pbat_models.py --out outputs/pbat_models.json
python outputs/search_pbat.py --case AT --goals carbonyl,BDO,adipate,aryl --beam 4 --depth 10 --budget 80 --out pbat_AT_paths.json
python outputs/search_pbat.py --case AT --goals BDO --beam 14 --depth 6 --budget 80 --local 32 --max-photons 0 --root-balanced --out pbat_AT_BDO_dark_balanced.json
```

`AA`、`AT`、`TT` 为有限相邻单元；`AT` 和反向 `TA` 作为同一类邻域。按目标碳来源分层不意味着中间体或反应机理被指定。丁二醇和芳环等分支是否被找到，取决于窗口、深度、每层束宽、各局部反应候选上限和计算预算；未找到不代表不可能。初始样例有两分子 O₂，这是搜索物料预算而非氧气计量上限。

## 使用边界

光谱与通道量子产率需要另行提供，缺失值不能作为零。当前直接光激发模板覆盖羰基和过氧键，尚未覆盖苯环自身直接吸收；芳香体系的共振与稳定能修正未由当前平均键能表充分描述，相关形式估值需单独标记。模型不计算自旋跃迁、笼效应、扩散、固相形貌或路径通量。

PBAT 示例中，羰基暗参考可包含高吸热的均裂引发；丁二醇碳暗候选首步约 +207 kJ/mol，包含电荷分离和氧转移，其净键能差为负不代表该过程在常温下可行。各条路线仅是规则和有限预算下的候选，并非机理、势垒、波长或速率的结论。

聚合物搜索使用有限分子邻域和预算截断；A/F/p 图层保留完整给定结构的连接关系，但不应把短链或有限延伸示例称为已经完成无限链／复杂交联网络的动力学模拟。无 DFT：该程序不会执行量子化学计算。

当共振重绘涉及保护边界时，候选记录会设置 `resonance_requires_boundary_expansion=True`；当前 PBAT 搜索器保存该标记，但尚不会据此自动对完整网络扩窗后重搜。此类步骤仍需扩窗核查，不能当作边界已验证。单次局部反应会受原子数及候选数量预算限制；预算不足不代表没有该反应。

乙酸乙酯光谱演示程序 `outputs/ethyl_acetate_photo_analysis.py` 和 `outputs/check_photo_rules.py` 保留供扩展；它们还需未随仓库分发的 MCM 光谱数据、乙酸乙酯截面数据及 GRI/RMG/NASA 热化学输入，不能仅凭本仓库运行。默认的键能及区域检查不依赖这些外部数据文件。
