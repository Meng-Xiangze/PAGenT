# hydroperoxyl_ester_control

案例验收：通过

# PAGenT · 反应机理候选

## 任务条件

- **目标产物**：`[C]-[O]-[O]`

- **结构范围**：任意组分中的局部结构

- **热反应**：允许

- **吸光上限**：0

- **离子过程**：受限离子通道

- **显式试剂**：`CC(=O)OCC × 1 ; [O]O × 1`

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

### 步骤 1 · 自由基加成

平均键能粗估：+124.0 kJ mol⁻¹；吸光次数：0

形成 O—C 键；C—O 双键变为单键。

$$
\begin{gathered}\mathrm{OH}{ - }\allowbreak \mathrm{O}^{\bullet} \\ {}+ \mathrm{CH}_{3}{ - }\allowbreak \mathrm{C}\left(=\mathrm{O}\right){ - }\allowbreak \mathrm{O}{ - }\allowbreak \mathrm{CH}_{2}{ - }\allowbreak \mathrm{CH}_{3} \\ \downarrow \\ \mathrm{CH}_{3}{ - }\allowbreak \mathrm{CH}_{2}{ - }\allowbreak \mathrm{O}{ - }\allowbreak \mathrm{C}\left(\mathrm{CH}_{3}\right)\left(\mathrm{O}^{\bullet}\right){ - }\allowbreak \mathrm{O}{ - }\allowbreak \mathrm{OH}\end{gathered}
$$

省略号表示未反应链段，连接关系沿用结构图。反应中心及相关侧基完整展开，自由基和电荷显式保留。

<details><summary>技术记录</summary>



```json

{
  "event": "ded31020bf4a2a55d8daa3ffc95200b6b99abcc6668178e18f6a9c6e0c9d1834",
  "rule": "legacy.radical_addition_to_pi_bond",
  "edits": [
    {
      "atoms": [
        2,
        7
      ],
      "before": 0,
      "after": 1,
      "maps": [
        17,
        5
      ]
    },
    {
      "atoms": [
        7,
        8
      ],
      "before": 2,
      "after": 1,
      "maps": [
        5,
        6
      ]
    }
  ],
  "evidence": {
    "grade": "legacy_structural_template",
    "scope": "See recorded rule and its specific evidence limits."
  },
  "pending": [],
  "inventory": {
    "G|[H:1][C:2]([H:3])([H:4])[C:5]([O:6])([O:7][C:8]([H:9])([H:10])[C:11]([H:12])([H:13])[H:14])[O:17][O:16][H:15]": 1
  }
}

```

</details>