# carbonate_substituted_holdout

案例验收：通过

# PAGenT · 反应机理候选

## 任务条件

- **目标产物**：`[C]-[O]-[O]`

- **结构范围**：高分子局部结构

- **热反应**：允许

- **吸光上限**：0

- **离子过程**：受限离子通道

- **显式试剂**：`[O-][O] × 1`

- **重复结构**：`[*:1]CC(C)OC(=O)OCC[*:2]`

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
  "event": "0b57da3626389ebfdfc85145ec7915742e4a1748e391315b98d354ab20830712",
  "rule": "polymer.materialize_real_continuation",
  "edits": [],
  "evidence": {
    "grade": "input_topology",
    "scope": "Expand real structure and/or activate known support to test a local rule; no reaction asserted."
  },
  "pending": [],
  "inventory": {
    "G|[O:20][O-:21]": 1,
    "C|f7658d4b4e4e555c5448c3e428e8f308ad4d368dac5ebfffad1f46b61c28c306": 1
  }
}

```

</details>

### 步骤 1 · 亲核取代

平均键能粗估：待定；吸光次数：0

断开 C—O 键；形成 C—O 键。

$$
\begin{gathered}\cdots{ - }\allowbreak \mathrm{O}{ - }\allowbreak \mathrm{CH}\left(\mathrm{CH}_{3}\right){ - }\cdots \\ {}+ \mathrm{O}^{\bullet}{ - }\allowbreak \mathrm{O}^{-} \\ \downarrow \\ \cdots{ - }\allowbreak \mathrm{CH}\left(\mathrm{CH}_{3}\right){ - }\allowbreak \mathrm{O}{ - }\allowbreak \mathrm{O}^{\bullet} \\ {}+ \cdots{ - }\allowbreak \mathrm{O}^{-}\end{gathered}
$$

省略号表示未反应链段，连接关系沿用结构图。反应中心及相关侧基完整展开，自由基和电荷显式保留。

<details><summary>技术记录</summary>



```json

{
  "event": "3cf7931dfd7e428b0de3bb03986c4de2a07fa4886eb31719da92253c956bb24d",
  "rule": "sp3_nucleophilic_substitution",
  "edits": [
    {
      "atoms": [
        11,
        13
      ],
      "before": 1.0,
      "after": 0,
      "maps": [
        12,
        14
      ]
    },
    {
      "atoms": [
        11,
        41
      ],
      "before": 0,
      "after": 1,
      "maps": [
        12,
        21
      ]
    }
  ],
  "evidence": {
    "grade": "model_experiment_and_quantum",
    "doi": [
      "10.1021/jp2073914"
    ],
    "scope": "O-alkyl SN2 in carboxylic esters/carbonates; DFT with Poisson-Boltzmann continuum. Explicit inventory model does not import solvent barriers."
  },
  "pending": [
    {
      "reason": "ionic thermochemistry not parameterized"
    },
    {
      "reason": "ionic thermochemistry not parameterized"
    }
  ],
  "inventory": {
    "C|3b0260de78a6c7565893e5040fd7f3cbec518a19a88264b6cc40b90513b5d31c": 1,
    "C|8f943b4c96a1771806b8d07687c68e6a1dec1c5ce20ff3efe1a6d8223b94d10c": 1
  }
}

```

</details>