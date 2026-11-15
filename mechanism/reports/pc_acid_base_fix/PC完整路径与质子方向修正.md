# PC 末步质子转移：诊断与修正后的完整路径

## 结论

旧程序只检查供受体价态/电荷，允许酚向碳酸单酯阴离子供氢，也允许反向。旧目标固定为酚氧负离子，排序与终点据此奖励了可疑的反向转移。属于酸碱方向先验缺失与目标/终点偏置共同造成，不是多搜几步或增加预算可以解决的问题。

旧末步：Ar—OH + R—O—C(=O)—O− → Ar—O− + R—O—C(=O)—OH。新参考判据将该方向标为 disfavored；其反向标为 favored。原步骤仍是可回放的图变换，不能据此当成合理的水相关完整终点。

## 通用修正与适用范围

新增按局部结构识别的定性酸性参考：简单酚、羰基氧酸、碳酸单酯、简单醇、水/氢氧根及水合氢离子。强吸电子取代/未知位点保持 unknown，不任意禁止。原始规则仍生成候选并附方向/证据，只有显式选择 conditions.acid_base_reference=aqueous_qualitative 的搜索才筛除参考明显不利的转移。none 保留原无方向筛选语义，适用于不采用该参考的任务。

这是水相定性先验，不是精确分子 pKa，也不是反应能、势垒或非成键溶剂化计算。区间是工程保守范围；本 PC 芳基碳酸端采用结构外推，证据待定。

products/cycle 终点另外检查是否仍存在参考明显有利的酸碱收尾；local 仍可记录瞬时酚氧负离子。两当量碱的通用小分子测试能保留酚氧负离子终点，不一律要求中性。

## 输入与目标变更透明记录

反应物、数量、真实续链上下文、120秒上限、束宽、深度均未改变。明确启用水相定性参考。
原目标强制 [O-][c]；本轮完整水解查询改为 [O+0H1X2,O-1X1]-[c]，明确允许新释放芳氧端的 OH/O− 两态，初始酯氧不匹配。没有指定必经中间体，也没有在反应规则中按聚合物名称分支。
这不是声称原强制负电荷目标已作为完整终点通过；其局部生成与完整终点的区别由独立测试验证。

## 本轮结果

约3.6秒，6个展开状态；1次真实扩窗（表示事件），4个化学候选步骤。吸光0次，离子能量全部待定。未跑DFT。

### 事件1：real polymer continuation expansion

```text
*Oc1ccc(C(C)(C)c2ccc(OC(*)=O)cc2)cc1
→ *Oc1ccc(C(C)(C)c2ccc(OC(=O)Oc3ccc(C(C)(C)c4ccc(OC(*)=O)cc4)cc3)cc2)cc1
```

质子移动：`{}`；吸光0次；能量待定（扩窗无反应能含义）。

### 事件2：nucleophilic carbonyl addition

```text
*Oc1ccc(C(C)(C)c2ccc(OC(=O)Oc3ccc(C(C)(C)c4ccc(OC(*)=O)cc4)cc3)cc2)cc1 + O
→ *Oc1ccc(C(C)(C)c2ccc(OC([O-])([OH2+])Oc3ccc(C(C)(C)c4ccc(OC(*)=O)cc4)cc3)cc2)cc1
```

质子移动：`{}`；吸光0次；能量待定（扩窗无反应能含义）。

### 事件3：proton transfer

```text
*Oc1ccc(C(C)(C)c2ccc(OC([O-])([OH2+])Oc3ccc(C(C)(C)c4ccc(OC(*)=O)cc4)cc3)cc2)cc1
→ *Oc1ccc(C(C)(C)c2ccc(OC([O-])(O)[OH+]c3ccc(C(C)(C)c4ccc(OC(*)=O)cc4)cc3)cc2)cc1
```

质子移动：`{"36": {"from": [["O", 37]], "to": [["O", 39]]}}`；吸光0次；能量待定（扩窗无反应能含义）。

方向参考：`{"direction": "unknown", "delta_pKa_envelope": null, "donor": null, "acceptor_conjugate_acid": null, "donor_map": 37, "acceptor_map": 39, "interpretation": "Reference direction prior only; no barrier, solvation calculation or molecular free energy"}`。

### 事件4：tetrahedral carbonyl elimination

```text
*Oc1ccc(C(C)(C)c2ccc(OC([O-])(O)[OH+]c3ccc(C(C)(C)c4ccc(OC(*)=O)cc4)cc3)cc2)cc1
→ *C(=O)Oc1ccc(C(C)(C)c2ccc(O)cc2)cc1 + *Oc1ccc(C(C)(C)c2ccc(OC(=O)O)cc2)cc1
```

质子移动：`{}`；吸光0次；能量待定（扩窗无反应能含义）。

### 事件5：proton transfer

```text
*Oc1ccc(C(C)(C)c2ccc(OC(=O)O)cc2)cc1 + [OH-]
→ *Oc1ccc(C(C)(C)c2ccc(OC(=O)[O-])cc2)cc1 + O
```

质子移动：`{"38": {"from": [["O", 37]], "to": [["O", 35]]}}`；吸光0次；能量待定（扩窗无反应能含义）。

方向参考：`{"direction": "favored", "delta_pKa_envelope": [8.0, 20.0], "donor": {"class": "carbonic_monoester_reference", "pKa_envelope": [-2.0, 6.0], "source": "https://pubmed.ncbi.nlm.nih.gov/21413029/", "scope": "Measured monoalkyl acids pKa <4; aryl/polymer extension is a conservative structural extrapolation, not a measured value", "basis": "aqueous_qualitative_prior", "not_a_reaction_energy": true}, "acceptor_conjugate_acid": {"class": "water_reference", "pKa_envelope": [14.0, 18.0], "source": null, "scope": "engineering class envelope; molecule-specific value pending", "basis": "aqueous_qualitative_prior", "not_a_reaction_energy": true}, "donor_map": 37, "acceptor_map": 35, "interpretation": "Reference direction prior only; no barrier, solvation calculation or molecular free energy"}`。

## 质子与负电荷最后的位置

进攻水 O37(H36,H38) 的 H36 转到离去氧 O39，最终留在新酚羟基；H38 留在新碳酸酸端，随后转给 OH− 的 O35。原 OH− 自带 H34 不移动，最终水为 O35(H34,H38)。
负电荷最终在碳酸单酯 O37，而不是酚氧 O39；原羰基氧保留在羰基。原可疑末步将 H36 从 O39 搬回 O37，本轮没有该步。

最终完整物料：
```text
1 × *[C:44]([O:43][c:42]1[c:41]([H:60])[c:40]([H:59])[c:71]([C:68]([c:67]2[c:48]([H:64])[c:49]([H:65])[c:50]([O:39][H:36])[c:61]([H:51])[c:66]2[H:52])([C:69]([H:53])([H:54])[H:55])[C:70]([H:56])([H:57])[H:58])[c:47]([H:63])[c:46]1[H:62])=[O:45]
1 × *[O:1][c:12]1[c:11]([H:27])[c:10]([H:26])[c:29]([C:30]([C:31]([H:15])([H:16])[H:17])([C:32]([H:18])([H:19])[H:20])[c:33]2[c:2]([H:21])[c:3]([H:22])[c:4]([O:5][C:6](=[O:7])[O-:37])[c:8]([H:24])[c:9]2[H:25])[c:28]([H:14])[c:23]1[H:13]
1 × [H:34][O:35][H:38]
```

独立验证：`{"schema_version": "mechanism-verification-v1", "status": "passed", "events_verified": 5, "transitions_verified": 5, "paths_replayed": 1, "no_DFT": true, "scope": "graph/state/inventory replay; not a proof of a PES or reaction rate"}`。

终点：
```json
{
  "requested_level": "products",
  "product_states_complete": true,
  "product_skeletons_complete": true,
  "acid_base_reference": "aqueous_qualitative",
  "acid_base_relaxation_pending": [],
  "cycle_complete": false,
  "complete": true,
  "product_states": [
    {
      "selector": {
        "smarts": "[O+0H1X2,O-1X1]-[c]",
        "scope": "polymer_fragment"
      },
      "count": 1,
      "required": 1
    },
    {
      "selector": {
        "smarts": "[CX3](=[O;+0])-[$([O;+0;H1]),$([O;-1])]",
        "scope": "polymer_fragment"
      },
      "count": 1,
      "required": 1
    }
  ],
  "forbidden_product_states": [
    {
      "selector": {
        "smarts": "[O;+1]",
        "scope": "polymer_fragment"
      },
      "count": 0
    },
    {
      "selector": {
        "smarts": "[O;-1]-[CX4]",
        "scope": "polymer_fragment"
      },
      "count": 0
    }
  ],
  "catalysts": [],
  "scope": "explicit mapped product predicates and catalyst species balance; not PES validation"
}
```

## 数据依据与限制

- [Phenol/phenolate aqueous study](https://pubs.rsc.org/en/content/articlehtml/2024/cp/d4cp02212b)：引用体相酚 pKa 9.99；本工具简单酚区间8–12是工程范围，不是每个取代酚的实测值。
- [Monoalkyl carbonate experimental study](https://pubmed.ncbi.nlm.nih.gov/21413029/)：单烷基碳酸因分解未得到精确 pKa，实验表明低于4。PC芳基端并非该实验对象；代码使用−2至6的保守结构外推，不能冒充PC实测值。
- 其余水/醇等区间也只作定性工程先验；来源不足保留待定。局部四面体结构是否为极小值、转移几何、速率及相对通道仍需后续验证。本阶段不运行DFT。
