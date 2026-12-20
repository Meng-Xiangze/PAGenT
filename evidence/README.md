# 计算证据

| 数据 | 使用方式 |
| --- | --- |
| [文献目录](catalog.json) | 工作台按反应类型展示实际体系、方法、出处、参照和缺口。60 个反应条目和 1 项补充条目，共 75 条摘录 |
| [自算原始记录](self-computed) | 整理过的三个本地计算。保留各自的方法版本、原始驻点和核验范围 |
| [短表](../mechanism_agent/polymer_mechanism_agent/evidence_cards.json) | 模型研究时可见的 11 组对照，含 10 组文献资料和 1 组自算资料。完整目录不会塞入每轮上下文 |
| [默认专家笔记](../mechanism_agent/polymer_mechanism_agent/expert_notes_default.json) | v33 的四条定性思路，涵盖电子态、质子接力、电荷稳定与证据表述 |

## 可比性

先匹配变键、参与基团、取代环境、介质、荷电与自旋，再判断参照是否相同。基元编号只能收窄范围。分离反应物、预反应复合物与已经形成的自由基对可能对应不同的能量零点。单个体系的数值只能作有条件的类比。竞争通道只在可比的对照组内排序。

## 录入

- 只收理论计算数据。电子转移的 Marcus 模型活化能单独标识。纯实验反推值不进入目录。
- 记录文献位置、原型结构、方法和物理量。保留原文单位、能量参照及条件。SPE、U、H、G、ZPE、缩放因子和校正后总能分栏，绝对能量用 Eh。未摘录的项目留空。
- 论文明确给出零时保留原值和论证范围。有限扫描未见峰、局部有峰、无鞍点证据、候选失败和已验证过渡态分别表述。不能由驻点搜索失败推导出零。
- 模型提交的文献线索先保存在个人收件箱，待人工核实来源。已完成的自算结果按方法和模型身份查回。每个案例新增的结果只留在该题的独立库和计算附件里。

## 模型看到的资料

短表中的 A1–A7 和 R1 可以按模板与 DOI 在目录中定位。L1 对应[氰基羧酸模型](self-computed/8f0e8b7716b5bc391211.json)。H1、H2 使用两篇单独的水解文献，与目录中的同名反应共享分类。下表列出两张卡的直接来源。

| 卡片 | 可复核的结论 | 来源 |
| --- | --- | --- |
| H1 | 比较乙酸甲酯碱水解中四面体中间体的分解。显式水参与质子转移可降低这一步的计算能垒 | [Zhan、Landry 和 Ornstein，JACS 122, 2621–2627 (2000)](https://doi.org/10.1021/ja9937932)，[摘要](https://scholars.uky.edu/en/publications/reaction-pathways-and-energy-barriers-for-alkaline-hydrolysis-of-/) |
| H2 | N-甲基乙酰胺的酸水解模拟中，水进攻时向溶剂移交质子，随后发生氮质子化和 C–N 断裂 | [Zahn，J. Phys. Chem. B 107, 12303–12306 (2003)，摘要](https://pubs.acs.org/doi/abs/10.1021/jp034175h) |

## 目录的补充书目信息

下表补全原摘录中缺少的定位信息。案例回放使用计算当时的原始目录。书目补录不改变数值、参考态或模型输入。

| 条目 | 原文或报告 |
| --- | --- |
| `ROOH_OO_homolysis` | [Bach、Ayala 和 Schlegel，1996](https://doi.org/10.1021/ja961838i) |
| `radical_radical_recombination`、`disproportionation` | [Knyazev，NIST GCR 09-923](https://doi.org/10.6028/NIST.GCR.09-923) |
| `HX_4center_elimination` | [Burgess 和 Manion，NIST 原稿](https://www.nist.gov/publications/ab-initio-calculations-and-rrkmmaster-equation-modeling-chloroalkanes-alkenes-hcl) · [期刊论文](https://doi.org/10.1002/kin.20565) |
| `acid_hydrolysis_amide` | [Caglieri 和 Pagnan，2013](https://doi.org/10.4067/S0718-07642013000300005) |
| `hemiacetal_fragmentation` | [Zhang 和 Kim，2008](https://doi.org/10.5012/bkcs.2008.29.12.2528) |
| `ozonolysis` | [Olzmann 等，1997](https://doi.org/10.1021/jp971663e)。目录中的 MP4 数值来自文内转引，见原文参考文献 35、43 |
| `HCl_six_center_H_transfer` | [Янборисов 和 Борисевич，2006](https://cyberleninka.ru/article/n/kvantovo-himicheskoe-issledovanie-mehanizma-degidrohlorirovaniya-hloralkenov)，沿用原文链接 |
