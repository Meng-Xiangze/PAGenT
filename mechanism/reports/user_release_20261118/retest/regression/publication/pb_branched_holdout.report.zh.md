# pb_branched_holdout

案例验收：通过

# PAGenT · 反应机理候选

## 任务条件

- **目标产物**：`[C]-[O]-[O;H1]`

- **结构范围**：高分子局部结构

- **热反应**：允许

- **吸光上限**：0

- **离子过程**：受限离子通道

- **显式试剂**：`O=O × 1`

- **重复结构**：`[*:1]CC(C)=CCC[*:2]`

- **搜索深度**：6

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
  "event": "f1abbb6d221f58a801b075a3b4dee6a524f0c6e6e55cab9d7311249428852dd3",
  "rule": "polymer.materialize_real_continuation",
  "edits": [],
  "evidence": {
    "grade": "input_topology",
    "scope": "Expand real structure and/or activate known support to test a local rule; no reaction asserted."
  },
  "pending": [],
  "inventory": {
    "O|[\"oxygen_electronic_state\",\"a1Delta_g\",\"[O:17]=[O:18]\"]": 1,
    "C|9fca2035cce3f8dca87ce80e143bf437197814ce688ac4cc50cf14b11f252e63": 1
  }
}

```

</details>

### 表示展开

真实结构的表示展开，不计化学步骤或能量台阶。

<details><summary>技术记录</summary>



```json

{
  "event": "0753170e51d65f035cddd6833624060ec0de83c9460e89e15e52751bdcab5db8",
  "rule": "polymer.activate_materialized_region",
  "edits": [],
  "evidence": {
    "grade": "input_topology",
    "scope": "Expand real structure and/or activate known support to test a local rule; no reaction asserted."
  },
  "pending": [],
  "inventory": {
    "O|[\"oxygen_electronic_state\",\"a1Delta_g\",\"[O:17]=[O:18]\"]": 1,
    "C|ad414c26215130b44e325b52b0102d2de0f1ca04a937d5b00815d8b9827e6eb3": 1
  }
}

```

</details>

### 步骤 1 · 单线态氧烯反应（净过程）

平均键能粗估：-150.7 kJ mol⁻¹；吸光次数：0

C—C 双键变为单键；C—C 单键变为双键；断开 C—? 键；形成 C—O 键；O—O 双键变为单键；形成 O—? 键。

$$
\begin{gathered}\cdots{ - }\allowbreak \mathrm{CH}_{2}{ - }\allowbreak \mathrm{C}\left(\mathrm{CH}_{3}\right)=\mathrm{CH}{ - }\cdots \\ {}+ {}^{1}\mathrm{O}_{2} \\ \downarrow \\ \cdots{ - }\allowbreak \mathrm{CH}=\mathrm{C}\left(\mathrm{CH}_{3}\right){ - }\allowbreak \mathrm{CH}\left(\mathrm{O}{ - }\allowbreak \mathrm{OH}\right){ - }\cdots\end{gathered}
$$

省略号表示未反应链段，连接关系沿用结构图。反应中心及相关侧基完整展开，自由基和电荷显式保留。

<details><summary>技术记录</summary>



```json

{
  "event": "c727695ac7d145270867238f1432e55f740820758a7bf04cf24909ef5d8f5d80",
  "rule": "singlet_oxygen.singlet_O2_ene_hydroperoxide_candidate",
  "edits": [
    {
      "atoms": [
        26,
        24
      ],
      "before": 2,
      "after": 1,
      "maps": [
        45,
        43
      ]
    },
    {
      "atoms": [
        24,
        16
      ],
      "before": 1,
      "after": 2,
      "maps": [
        43,
        35
      ]
    },
    {
      "atoms": [
        16,
        29
      ],
      "before": 1,
      "after": 0,
      "maps": [
        35,
        48
      ]
    },
    {
      "atoms": [
        26,
        34
      ],
      "before": 0,
      "after": 1,
      "maps": [
        45,
        17
      ]
    },
    {
      "atoms": [
        34,
        35
      ],
      "before": 2,
      "after": 1,
      "maps": [
        17,
        18
      ]
    },
    {
      "atoms": [
        35,
        29
      ],
      "before": 0,
      "after": 1,
      "maps": [
        18,
        48
      ]
    }
  ],
  "evidence": {
    "grade": "model_experiment_and_quantum",
    "doi": [
      "10.1021/ja027225p"
    ],
    "scope": "Simple-alkene isotope experiments/computation; substrate-specific TS count and geometry pending."
  },
  "pending": [],
  "inventory": {
    "C|cfae74c2b574684ca67c313b25be566c2c7d2f93e3ec8b893e4d66f087d00da0": 1
  }
}

```

</details>