# pps_peroxide_sulfoxide

案例验收：通过

# PAGenT · 反应机理候选

## 任务条件

- **目标产物**：`[S;+0](=[O;+0;H0])`

- **结构范围**：高分子局部结构

- **热反应**：允许

- **吸光上限**：0

- **离子过程**：受限离子通道

- **显式试剂**：`OO × 1`

- **重复结构**：`[*:1]c1ccc(S[*:2])cc1`

- **搜索深度**：12

- **状态展开上限**：2500

- **本轮时间限制**：120 s

- **必经条件的位置**：位于目标生成依赖链上

- **无序必经结构**：无

- **有序必经结构**：无

停止原因：达到请求路径数

回放检查：通过

## 反应机理候选 1

### 表示展开

真实结构的表示展开，不计化学步骤或能量台阶。

<details><summary>技术记录</summary>



```json

{
  "event": "4418a46dfff649a629119a67b23f6e8d7cf1a00a2b5dc2f7d713ba4cba1235ef",
  "rule": "polymer.materialize_real_continuation",
  "edits": [],
  "evidence": {
    "grade": "input_topology",
    "scope": "Expand real structure and/or activate known support to test a local rule; no reaction asserted."
  },
  "pending": [],
  "inventory": {
    "G|[H:12][O:13][O:14][H:15]": 1,
    "C|f345524503f01b059d68fd4f6b87b15c965662e59616f9b262c3671ab7addcb9": 1
  }
}

```

</details>

### 步骤 1 · 过氧化物向硫醚转氧

平均键能粗估：待定；吸光次数：0

形成 S—O 键；断开 O—O 键；断开 O—? 键；形成 O—? 键。

$$
\begin{gathered}\cdots{ - }\allowbreak \mathrm{S}{ - }\cdots \\ {}+ \mathrm{OH}{ - }\allowbreak \mathrm{OH} \\ \downarrow \\ \cdots{ - }\allowbreak \mathrm{S}\left(=\mathrm{O}\right){ - }\cdots \\ {}+ \mathrm{OH}_{2}\end{gathered}
$$

省略号表示未反应链段，连接关系沿用结构图。反应中心及相关侧基完整展开，自由基和电荷显式保留。

<details><summary>技术记录</summary>



```json

{
  "event": "521aa91de7ded195f242b4c2a79e489816875ecc70fa92226be3471a909f0b7e",
  "rule": "sulfide_peroxide_oxygen_transfer",
  "edits": [
    {
      "atoms": [
        6,
        25
      ],
      "atom_maps": [
        7,
        13
      ],
      "before": 0,
      "after": 2,
      "maps": [
        7,
        13
      ]
    },
    {
      "atoms": [
        25,
        26
      ],
      "atom_maps": [
        13,
        14
      ],
      "before": 1,
      "after": 0,
      "maps": [
        13,
        14
      ]
    },
    {
      "atoms": [
        25,
        24
      ],
      "atom_maps": [
        13,
        12
      ],
      "before": 1,
      "after": 0,
      "maps": [
        13,
        12
      ]
    },
    {
      "atoms": [
        26,
        24
      ],
      "atom_maps": [
        14,
        12
      ],
      "before": 0,
      "after": 1,
      "maps": [
        14,
        12
      ]
    }
  ],
  "evidence": {
    "grade": "model_quantum_chemistry_partial",
    "url": [
      "https://pubs.acs.org/doi/10.1021/ja036762m"
    ],
    "scope": "Reference: dimethyl sulfide + H2O2 in aqueous solution. ROOH donors and polymer sites are structural extensions."
  },
  "pending": [
    {
      "reason": "uncancelled unknown real-bond terms: {'unparameterized:2:O,S': 1}"
    }
  ],
  "inventory": {
    "C|fe8bc9e8c3243795cbb27a5e4fad30b2a371a9c39d9798bb2012c5bbf4e040a7": 1,
    "G|[H:12][O:14][H:15]": 1
  }
}

```

</details>