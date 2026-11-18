# pet_base_terephthalate

案例验收：通过

# PAGenT · 反应机理候选

## 任务条件

- **目标产物**：`[CX3](=[OX1])[O-]`

- **结构范围**：高分子局部结构

- **热反应**：不启用

- **吸光上限**：0

- **离子过程**：受限离子通道

- **显式试剂**：`[OH-] × 2 ; O × 2`

- **重复结构**：`[*:1]OCCOC(=O)c1ccc(C(=O)[*:2])cc1`

- **搜索深度**：16

- **状态展开上限**：4000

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
\begin{gathered}\cdots{ - }\allowbreak \mathrm{CH}_{2}{ - }\allowbreak \mathrm{O}{ - }\cdots \\ {}+ \mathrm{OH}^{-} \\ \downarrow \\ \cdots{ - }\allowbreak \mathrm{O}^{-} \\ {}+ \cdots{ - }\allowbreak \mathrm{CH}_{2}{ - }\allowbreak \mathrm{OH}\end{gathered}
$$

省略号表示未反应链段，连接关系沿用结构图。反应中心及相关侧基完整展开，自由基和电荷显式保留。

<details><summary>技术记录</summary>



```json

{
  "event": "da83124bb1884b54f160878a2c9364b09c034b4af37d1f9380d1db20e5298707",
  "rule": "sp3_nucleophilic_substitution",
  "edits": [
    {
      "atoms": [
        15,
        16
      ],
      "before": 1.0,
      "after": 0,
      "maps": [
        16,
        17
      ]
    },
    {
      "atoms": [
        15,
        25
      ],
      "before": 0,
      "after": 1,
      "maps": [
        16,
        24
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
    "G|[H:25][O-:26]": 1,
    "G|[H:27][O:28][H:29]": 1,
    "G|[H:30][O:31][H:32]": 1,
    "C|c405d963ccb75aa7c627ac323e2ecfc15ae640b96715c51f152e46df7d7a4254": 1,
    "C|fb7b36ca319e72a6aac0b457f86916bd1597a4020d0140211eb05da451213ef2": 1
  }
}

```

</details>