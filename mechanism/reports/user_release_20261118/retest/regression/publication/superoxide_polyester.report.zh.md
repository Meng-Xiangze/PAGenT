# superoxide_polyester

案例验收：通过

# PAGenT · 反应机理候选

## 任务条件

- **目标产物**：`[C]-[O]-[O]`

- **结构范围**：高分子局部结构

- **热反应**：允许

- **吸光上限**：0

- **离子过程**：受限离子通道

- **显式试剂**：`[O-][O] × 1`

- **重复结构**：`[*:1]CCCCC(=O)OCCCCOC(=O)C[*:2]`

- **搜索深度**：6

- **状态展开上限**：2500

- **本轮时间限制**：120 s

- **必经条件的位置**：位于目标生成依赖链上

- **无序必经结构**：无

- **有序必经结构**：无

停止原因：达到请求路径数

回放检查：通过

## 反应机理候选 1

### 步骤 1 · 亲核取代

平均键能粗估：待定；吸光次数：0

断开 C—O 键；形成 C—O 键。

$$
\begin{gathered}\cdots{ - }\allowbreak \mathrm{CH}_{2}{ - }\allowbreak \mathrm{O}{ - }\cdots \\ {}+ \mathrm{O}^{\bullet}{ - }\allowbreak \mathrm{O}^{-} \\ \downarrow \\ \cdots{ - }\allowbreak \mathrm{CH}_{2}{ - }\allowbreak \mathrm{O}{ - }\allowbreak \mathrm{O}^{\bullet} \\ {}+ \cdots{ - }\allowbreak \mathrm{O}^{-}\end{gathered}
$$

省略号表示未反应链段，连接关系沿用结构图。反应中心及相关侧基完整展开，自由基和电荷显式保留。

<details><summary>技术记录</summary>



```json

{
  "event": "7fd830e63610fea0c1934f6831e423f4b6821c0a02faf3cc25a5b7aa06534c53",
  "rule": "sp3_nucleophilic_substitution",
  "edits": [
    {
      "atoms": [
        2,
        3
      ],
      "before": 1.0,
      "after": 0,
      "maps": [
        3,
        4
      ]
    },
    {
      "atoms": [
        2,
        36
      ],
      "before": 0,
      "after": 1,
      "maps": [
        3,
        35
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
    "C|0372ea7c93b19acae2c22be73becf7fbadfa9b8f5254ac9339ab8b3900fc65cd": 1,
    "C|067a0fd6dea22b3c7f8331257c6d0f82a89fa2be91ffd76144743ff8458cc36c": 1
  }
}

```

</details>