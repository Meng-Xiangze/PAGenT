# 反应规则与文献审计（2026-11-17）

审计对象：44个整理后的规则条目，以及执行源码中的字面反应族。原有规则页43条，本次补入酯六中心热消除。未重新运行24模型整套验收；历史结果保持原样。

## 已落实的修正

- 普通与真实续链后端共同检查[1,5]氢迁移和6π闭环路径的明确双键构型；中央反式路径不再直接反应。构型未指定的候选保留，具体反应构象仍需准备。
- 六中心酯热消除统一限定为O=C—O—C—C—H局部结构，不外推为任意杂原子六中心消除。
- 没有物理改键的实际化学事件仍可有势垒：只依据明确的表示／吸光／电子转换事件种类标记不适用。电荷变化不能自动跳过。
- S、Si事件保存具体文献模型范围。硫醚/H₂O₂研究不被当作二硫化物或亚砜氧化的直接势能面证据；氟离子硅烷研究不被当作所有碱/硅氧网络的定量依据。
- 撤下亚砜氧化事件原有不匹配的实验来源链接，保留净氧化候选，事件标记为势能面未拆清。未编造中间体。

## 能量口径

反应焓、Arrhenius活化能、电子势垒、含ZPE的绝热势垒、活化自由能分别保存；未获取一致定义和底物对应关系时不赋值。平均键能估算不转成势垒。现有数值仍只有1,4-环己二烯脱H₂的实验Ea及有标注的同族类比，不给其他反应统一填零。

OH夺氢新文献的4.78/2.18 kcal mol⁻¹是甲烷/乙烷的绝热势垒，不能直接移植到任意C—H、ROO·夺氢或链内氢迁移。酯文献的实验拟合Ea与温度相关理论Ea也不合并成一个“推荐值”。本轮增加出处，不扩大数值估算范围。

## 逐条结果

| 规则 | 出处性质 | 文献 | 能垒 |
|---|---|---|---|
|σ键均裂|family_foundation|[10.1021/ar020230d](https://doi.org/10.1021/ar020230d)|pending|
|自由基夺氢|model_or_family_source|[10.1002/9780470084960.ch14](https://doi.org/10.1002/9780470084960.ch14)<br>[10.1039/d0cp02560g](https://doi.org/10.1039/d0cp02560g)|pending|
|自由基β-裂解|model_or_family_source|[10.1002/9780470084960.ch14](https://doi.org/10.1002/9780470084960.ch14)<br>[10.1134/S0023158408010011](https://doi.org/10.1134/S0023158408010011)<br>[10.1139/v02-206](https://doi.org/10.1139/v02-206)|pending|
|自由基对π键加成|model_or_family_source|[10.1002/9780470084960.ch15](https://doi.org/10.1002/9780470084960.ch15)<br>[10.1002/9780470084960.ch16](https://doi.org/10.1002/9780470084960.ch16)<br>[10.1139/v02-206](https://doi.org/10.1139/v02-206)|pending|
|自由基偶合|model_or_family_source|[10.1002/9780470084960.ch14](https://doi.org/10.1002/9780470084960.ch14)<br>[10.1021/jp067585p](https://doi.org/10.1021/jp067585p)|pending|
|自由基歧化|family_foundation|[10.1002/9780470084960.ch14](https://doi.org/10.1002/9780470084960.ch14)|pending|
|酰基自由基脱羰|family_foundation|[10.1002/9780470084960.ch14](https://doi.org/10.1002/9780470084960.ch14)|pending|
|三重态氧捕获自由基|model_or_family_source|[10.1016/j.pecs.2010.06.006](https://doi.org/10.1016/j.pecs.2010.06.006)<br>[10.1021/jp112152n](https://doi.org/10.1021/jp112152n)|pending|
|三重态氧夺氢|family_foundation|[10.1016/j.pecs.2010.06.006](https://doi.org/10.1016/j.pecs.2010.06.006)|pending|
|质子转移|family_foundation|[10.1002/9780470084960.ch8](https://doi.org/10.1002/9780470084960.ch8)|pending|
|饱和碳亲核取代（SN2）|family_foundation|[10.1002/9780470084960.ch10](https://doi.org/10.1002/9780470084960.ch10)|pending|
|羰基亲核加成|family_foundation|[10.1002/9780470084960.ch16](https://doi.org/10.1002/9780470084960.ch16)|pending|
|四面体中间体消除|family_foundation|[10.1002/9780470084960.ch16](https://doi.org/10.1002/9780470084960.ch16)|pending|
|碱促进β-消除（E2）|family_foundation|[10.1002/9780470084960.ch17](https://doi.org/10.1002/9780470084960.ch17)|pending|
|硅中心亲核取代|model_or_family_source|[10.1021/om011055s](https://doi.org/10.1021/om011055s)|pending|
|酸辅助硅氧键断裂|model_or_family_source|[10.1021/om011055s](https://doi.org/10.1021/om011055s)|pending|
|碱辅助硅氧键取代|model_or_family_source|[10.1039/c9nj03719e](https://doi.org/10.1039/c9nj03719e)|pending|
|氢过氧化物氧化硫醚|model_or_family_source|[10.1021/ja036762m](https://doi.org/10.1021/ja036762m)|pending|
|过氧自由基对CO的加成|model_or_family_source|[10.1134/S0023158408010011](https://doi.org/10.1134/S0023158408010011)<br>[10.1021/jp067597a](https://doi.org/10.1021/jp067597a)<br>[10.1039/c9cp06642j](https://doi.org/10.1039/c9cp06642j)|pending|
|羰基光激发|model_or_family_source|[10.1039/c6cp04046b](https://doi.org/10.1039/c6cp04046b)|not_applicable|
|烯烃光激发|model_or_family_source|[10.1063/1.1807378](https://doi.org/10.1063/1.1807378)|not_applicable|
|芳环光激发|model_or_family_source|[10.1039/d1sc00775k](https://doi.org/10.1039/d1sc00775k)|not_applicable|
|过氧键光激发|model_or_family_source|[10.1021/acs.jpca.1c07785](https://doi.org/10.1021/acs.jpca.1c07785)|not_applicable|
|激发态羰基α-裂解|model_or_family_source|[Femtochemistry of Norrish Type-I Reactions: I. Experimental and Theoretical Studies of Acetone and Related Ketones on the S₁ Surface](https://authors.library.caltech.edu/records/zm8m4-p1d02)<br>[10.1021/ja201559r](https://doi.org/10.1021/ja201559r)|pending|
|激发态过氧键断裂|model_or_family_source|[10.1021/acs.jpca.1c07785](https://doi.org/10.1021/acs.jpca.1c07785)<br>[10.1021/acs.jpca.5c00762](https://doi.org/10.1021/acs.jpca.5c00762)|pending|
|单线态氧烯反应|net_transformation_two_TS_no_minimum|[10.1021/ja027225p](https://doi.org/10.1021/ja027225p)|pending|
|热6π电环化闭环|model_or_family_source|[10.1021/jp984710r](https://doi.org/10.1021/jp984710r)|pending|
|热6π电环化开环|model_or_family_source|[10.1021/acs.joc.3c02103](https://doi.org/10.1021/acs.joc.3c02103)|pending|
|热[1,5]-氢σ迁移|model_or_family_source|[10.1021/jo025917q](https://doi.org/10.1021/jo025917q)<br>[10.1039/b605100f](https://doi.org/10.1039/b605100f)|pending|
|六元环二烯芳构化脱H₂|model_or_family_source|[10.1039/TF9676300985](https://doi.org/10.1039/tf9676300985)|reference_or_family_analogue|
|氢过氧烷基自由基成环|model_or_family_source|[10.1021/acs.jpca.3c03918](https://doi.org/10.1021/acs.jpca.3c03918)<br>[10.1021/jp112152n](https://doi.org/10.1021/jp112152n)|pending|
|γ-酮氢过氧化物成环|model_or_family_source|[10.1021/ja4034439](https://doi.org/10.1021/ja4034439)|pending|
|环过氧化物碎裂|model_or_family_source|[10.1021/ja4034439](https://doi.org/10.1021/ja4034439)|pending|
|真实高分子链段展开与反应范围调整|representation|表示操作，无化学出处要求|not_applicable|
|氢过氧化物氧化亚砜|surface_unresolved|未分配基元势能面出处|pending|
|中性热脱氯化氢|family_foundation|[10.1002/9780470084960.ch17](https://doi.org/10.1002/9780470084960.ch17)|pending|
|单线态氧与共轭二烯加成|model_or_family_source|[10.1021/ja010138x](https://doi.org/10.1021/ja010138x)|pending|
|二烯过氧双自由基闭环|model_or_family_source|[10.1021/ja010138x](https://doi.org/10.1021/ja010138x)|pending|
|单线态氧与硫醚加成|model_or_family_source|[10.1021/ja973782d](https://doi.org/10.1021/ja973782d)|pending|
|水或醇加成于过硫氧化物|model_or_family_source|[10.1021/ja973782d](https://doi.org/10.1021/ja973782d)|pending|
|过硫氧化物向硫中心转氧|model_or_family_source|[10.1021/ja973782d](https://doi.org/10.1021/ja973782d)|pending|
|超氧对酯／碳酸酯的烷基侧取代|model_or_family_source|[10.1021/jp2073914](https://doi.org/10.1021/jp2073914)|pending|
|超氧质子化|model_or_family_source|[10.1002/cphc.202000318](https://doi.org/10.1002/cphc.202000318)|pending|
|酯的六中心热消除|model_or_family_source|[10.1016/j.cherd.2020.03.001](https://doi.org/10.1016/j.cherd.2020.03.001)|pending|

## 仍需补齐的证据

- 通用自由基、离子和消除规则中，教材支持反应族，不逐一给出当前底物的极小值、过渡态或自旋表面。
- 自由基过氧化物氧转移、开壳层π受氢、孤对电子辅助脱氢和完全多键解离仍缺少逐通道的定量来源。保留候选，不标为已知低能垒通道。
- 链内夺氢与分子间夺氢不能共用一个势垒；仍需按迁移环大小、供氢键及受体分类采集数据。
- 硅碱催化的F⁻/甲醇模型、含S—S受体的氧化、亚砜继续氧化及水参与的过硫氧化物后续过程，保留明确的模型外推范围。
- 单线态氧烯反应作为两过渡态、无稳定中间体的净变化；不插入文献未定位的中间体。超氧歧化的产氧态仍未补齐。

### 执行族中尚无独立规则页条目的清单

- `complete multiple-bond dissociation`：reaction_rules_v3.py
- `neutral beta-HX elimination`：concerted_event_rules.py
- `open-shell pi H abstraction`：reaction_rules_v3.py
- `peroxide oxygen transfer`：reaction_rules_v3.py

## 验证与复现

```powershell
python outputs/mechanism_kernel/validation/check_rule_audit.py
python outputs/mechanism_kernel/validation/check_activation_reference.py
$env:PYTHONPATH='outputs/workbench'
python -m unittest discover -s outputs/workbench/tests -p test_rule_documentation.py -v
python -m unittest discover -s outputs/workbench/tests -p test_bibliography.py -v
```

针对性规则8项、既有能垒层8项、规则说明6项、文献格式3项，共25项通过。规则检查包括公共事件回放、两后端构型对照、酯结构负对照、硫氧化证据分级、电荷变化与未知能垒。未运行DFT，未增加搜索预算，未同步GitHub。
