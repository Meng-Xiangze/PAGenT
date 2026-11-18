# superoxide_polycarbonate

案例验收：通过

# PAGenT · 反应机理候选

## 任务条件

- **目标产物**：`[C]-[O]-[O]`

- **结构范围**：高分子局部结构

- **热反应**：允许

- **吸光上限**：0

- **离子过程**：受限离子通道

- **显式试剂**：`[O-][O] × 1`

- **重复结构**：`[*:1]CCOC(=O)OCC[*:2]`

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
  "event": "acb4d811472f94de70b8c6a33773e937da3d71325e763707c9ce23282772ddef",
  "rule": "polymer.materialize_real_continuation",
  "edits": [],
  "evidence": {
    "grade": "input_topology",
    "scope": "Expand real structure and/or activate known support to test a local rule; no reaction asserted."
  },
  "pending": [],
  "inventory": {
    "G|[O:17][O-:18]": 1,
    "C|b27db7feffbaa54b76d281010d5ae3cc9e0685d7c5ffa5a4c6623b7e87273440": 1
  }
}

```

</details>

### 步骤 1 · 亲核取代

平均键能粗估：待定；吸光次数：0

断开 C—O 键；形成 C—O 键。

$$
\begin{gathered}\cdots{ - }\allowbreak \mathrm{O}{ - }\allowbreak \mathrm{CH}_{2}{ - }\cdots \\ {}+ \mathrm{O}^{\bullet}{ - }\allowbreak \mathrm{O}^{-} \\ \downarrow \\ \cdots{ - }\allowbreak \mathrm{CH}_{2}{ - }\allowbreak \mathrm{O}{ - }\allowbreak \mathrm{O}^{\bullet} \\ {}+ \cdots{ - }\allowbreak \mathrm{O}^{-}\end{gathered}
$$

省略号表示未反应链段，连接关系沿用结构图。反应中心及相关侧基完整展开，自由基和电荷显式保留。

<details><summary>技术记录</summary>



```json

{
  "event": "a3084d1980dcc617f4566ac7b0e16c52d4beb624d805caf004f40c2e82535da7",
  "rule": "sp3_nucleophilic_substitution",
  "edits": [
    {
      "atoms": [
        13,
        12
      ],
      "before": 1.0,
      "after": 0,
      "maps": [
        14,
        13
      ]
    },
    {
      "atoms": [
        13,
        35
      ],
      "before": 0,
      "after": 1,
      "maps": [
        14,
        18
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
    "C|4f81259b8d3fa96ff9521d95a6cbff02e14e700c1e702f8fe5786f25972cd358": 1,
    "C|948235938d408c9c2d43a6a8dc7da1bd3682effddaf2eacdd2c205bc44a722c6": 1
  }
}

```

</details>