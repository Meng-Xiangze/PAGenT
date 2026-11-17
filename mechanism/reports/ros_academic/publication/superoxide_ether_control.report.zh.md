# superoxide_ether_control

案例验收：通过

# PAGenT · 反应机理候选

## 任务条件

- **目标产物**：[C]-[O]-[O]

- **结构范围**：任意组分中的局部结构

- **热反应**：允许

- **吸光上限**：0

- **离子过程**：受限离子通道

- **显式试剂**：CCOCC × 1 ; [O-][O] × 1

- **重复结构**：真实续链上下文，见结构数据

- **搜索深度**：6

- **状态展开上限**：2500

- **本轮时间限制**：120 s

- **必经条件的位置**：位于目标生成依赖链上

- **无序必经结构**：无

- **有序必经结构**：无

停止原因：达到请求路径数

回放检查：通过

## 反应机理候选 1

### 步骤 1 · 单键均裂

平均键能粗估：+348.0 kJ mol⁻¹；吸光次数：0

断开 C—C 键；生成两个单自由基组分。

$$
\begin{gathered}\mathrm{CH}_{3}{ - }\allowbreak \mathrm{CH}_{2}{ - }\allowbreak \mathrm{O}{ - }\allowbreak \mathrm{CH}_{2}{ - }\allowbreak \mathrm{CH}_{3} \\ \downarrow \\ \mathrm{CH}_{3}^{\bullet} \\ {}+ \mathrm{CH}_{3}{ - }\allowbreak \mathrm{CH}_{2}{ - }\allowbreak \mathrm{O}{ - }\allowbreak \mathrm{CH}_{2}^{\bullet}\end{gathered}
$$

省略号表示未反应链段，连接关系沿用结构图。反应中心及相关侧基完整展开，自由基和电荷显式保留。

<details><summary>技术记录</summary>



```json

{
  "event": "6bca7dc974c0e30a0a31427b2f7c30036f9ae7a72ece1525c25751af2968dd63",
  "rule": "legacy.sigma_homolysis",
  "edits": [
    {
      "atoms": [
        8,
        11
      ],
      "before": 1,
      "after": 0,
      "maps": [
        9,
        12
      ]
    }
  ],
  "evidence": {
    "grade": "legacy_structural_template",
    "scope": "See recorded rule and its specific evidence limits."
  },
  "pending": [],
  "inventory": {
    "G|[O:16][O-:17]": 1,
    "G|[C:12]([H:13])([H:14])[H:15]": 1,
    "G|[H:1][C:2]([H:3])([H:4])[C:5]([H:6])([H:7])[O:8][C:9]([H:10])[H:11]": 1
  }
}

```

</details>

### 步骤 2 · radical recombination

平均键能粗估：待定；吸光次数：0

形成 C—O 键。

$$
\begin{gathered}\mathrm{CH}_{3}^{\bullet} \\ {}+ \mathrm{O}^{\bullet}{ - }\allowbreak \mathrm{O}^{-} \\ \downarrow \\ \mathrm{CH}_{3}{ - }\allowbreak \mathrm{O}{ - }\allowbreak \mathrm{O}^{-}\end{gathered}
$$

省略号表示未反应链段，连接关系沿用结构图。反应中心及相关侧基完整展开，自由基和电荷显式保留。

<details><summary>技术记录</summary>



```json

{
  "event": "386058daa9f19a1e303b2c196125edf7a9bc51750085ea3d0e5383abc3607ab6",
  "rule": "radical.radical_recombination",
  "edits": [
    {
      "atoms": [
        0,
        4
      ],
      "before": 0,
      "after": 1,
      "maps": [
        12,
        16
      ]
    }
  ],
  "evidence": {
    "grade": "structural_template",
    "scope": "Parameterized radical topology; no substrate-specific TS or rate is asserted."
  },
  "pending": [
    {
      "side": "reactant",
      "species": "[O:16][O-:17]",
      "reason": "ionic thermochemistry not parameterized"
    },
    {
      "side": "product",
      "species": "[C:12]([H:13])([H:14])([H:15])[O:16][O-:17]",
      "reason": "ionic thermochemistry not parameterized"
    }
  ],
  "inventory": {
    "G|[H:1][C:2]([H:3])([H:4])[C:5]([H:6])([H:7])[O:8][C:9]([H:10])[H:11]": 1,
    "G|[C:12]([H:13])([H:14])([H:15])[O:16][O-:17]": 1
  }
}

```

</details>