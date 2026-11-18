# pbat_base_chain_carboxylate_AA

案例验收：通过

# PAGenT · 反应机理候选

## 任务条件

- **目标产物**：`[CX3](=[OX1])[O-]`

- **结构范围**：高分子局部结构

- **热反应**：不启用

- **吸光上限**：0

- **离子过程**：受限离子通道

- **显式试剂**：`[OH-] × 1 ; O × 2`

- **重复结构**：真实续链上下文，见结构数据

- **搜索深度**：12

- **状态展开上限**：100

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
\begin{gathered}\cdots{ - }\allowbreak \mathrm{O}{ - }\allowbreak \mathrm{CH}_{2}{ - }\cdots \\ {}+ \mathrm{OH}^{-} \\ \downarrow \\ \cdots{ - }\allowbreak \mathrm{O}^{-} \\ {}+ \cdots{ - }\allowbreak \mathrm{CH}_{2}{ - }\allowbreak \mathrm{OH}\end{gathered}
$$

省略号表示未反应链段，连接关系沿用结构图。反应中心及相关侧基完整展开，自由基和电荷显式保留。

<details><summary>技术记录</summary>



```json

{
  "event": "73f44685be99a9341c1392ca49b48e47ee7b9831d38efb178f5d1e554ad9d9d9",
  "rule": "sp3_nucleophilic_substitution",
  "edits": [
    {
      "atoms": [
        6,
        0
      ],
      "before": 1.0,
      "after": 0,
      "maps": [
        7,
        1
      ]
    },
    {
      "atoms": [
        6,
        49
      ],
      "before": 0,
      "after": 1,
      "maps": [
        7,
        48
      ]
    }
  ],
  "evidence": {
    "grade": "pending",
    "scope": "Geometry, surface, barrier and nonbonded environment are not established."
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
    "G|[H:49][O:50][H:51]": 1,
    "G|[H:52][O:53][H:54]": 1,
    "C|0fa53f013a7bdcdd9216795daeadbfbb401f5fa8d2667a52687eaef30d9b7985": 1,
    "C|cbef10d0108f1e39f11fe84a108d6dd4518eefc1a150c61d98b6c2dffd7116ba": 1
  }
}

```

</details>