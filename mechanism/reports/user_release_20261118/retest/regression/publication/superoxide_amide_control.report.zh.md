# superoxide_amide_control

案例验收：通过

# PAGenT · 反应机理候选

## 任务条件

- **目标产物**：`[C]-[O]-[O]`

- **结构范围**：任意组分中的局部结构

- **热反应**：允许

- **吸光上限**：0

- **离子过程**：受限离子通道

- **显式试剂**：`CC(=O)N(C)C × 1 ; [O-][O] × 1`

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

### 步骤 1 · 亲核加成羰基

平均键能粗估：待定；吸光次数：0

C—O 双键变为单键；形成 C—O 键。

$$
\begin{gathered}\mathrm{CH}_{3}{ - }\allowbreak \mathrm{C}\left(=\mathrm{O}\right){ - }\allowbreak \mathrm{N}\left(\mathrm{CH}_{3}\right){ - }\allowbreak \mathrm{CH}_{3} \\ {}+ \mathrm{O}^{\bullet}{ - }\allowbreak \mathrm{O}^{-} \\ \downarrow \\ \mathrm{CH}_{3}{ - }\allowbreak \mathrm{N}\left(\mathrm{CH}_{3}\right){ - }\allowbreak \mathrm{C}\left(\mathrm{CH}_{3}\right)\left(\mathrm{O}^{-}\right){ - }\allowbreak \mathrm{O}{ - }\allowbreak \mathrm{O}^{\bullet}\end{gathered}
$$

省略号表示未反应链段，连接关系沿用结构图。反应中心及相关侧基完整展开，自由基和电荷显式保留。

<details><summary>技术记录</summary>



```json

{
  "event": "992b2417bc0efe2efa19bc5b51deed971ceec2290524cae2cd0b7e2d325f62a5",
  "rule": "carbonyl_nucleophilic_addition",
  "edits": [
    {
      "atoms": [
        4,
        5
      ],
      "atom_maps": [
        5,
        6
      ],
      "before": 2,
      "after": 1,
      "maps": [
        5,
        6
      ]
    },
    {
      "atoms": [
        4,
        16
      ],
      "atom_maps": [
        5,
        17
      ],
      "before": 0,
      "after": 1,
      "maps": [
        5,
        17
      ]
    }
  ],
  "evidence": {
    "grade": "pending",
    "scope": "Local graph candidate; proton transfer, ion separation, reaction geometry, transition state and environmental energetics require independent evidence."
  },
  "pending": [
    {
      "side": "reactant",
      "species": "[H:1][C:2]([H:3])([H:4])[C:5](=[O:6])[N:7]([C:8]([H:9])([H:10])[H:11])[C:12]([H:13])([H:14])[H:15]",
      "reason": "bond parameters outside the calibrated legacy CHOCl table"
    },
    {
      "side": "reactant",
      "species": "[O:16][O-:17]",
      "reason": "ionic thermochemistry not parameterized"
    },
    {
      "side": "product",
      "species": "[H:1][C:2]([H:3])([H:4])[C:5]([O-:6])([N:7]([C:8]([H:9])([H:10])[H:11])[C:12]([H:13])([H:14])[H:15])[O:17][O:16]",
      "reason": "bond parameters outside the calibrated legacy CHOCl table; ionic thermochemistry not parameterized"
    }
  ],
  "inventory": {
    "G|[H:1][C:2]([H:3])([H:4])[C:5]([O-:6])([N:7]([C:8]([H:9])([H:10])[H:11])[C:12]([H:13])([H:14])[H:15])[O:17][O:16]": 1
  }
}

```

</details>