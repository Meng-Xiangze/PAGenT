# superoxide_protonation

案例验收：通过

# PAGenT · 反应机理候选

## 任务条件

- **目标产物**：`[O]-[O;H1]`

- **结构范围**：游离分子

- **热反应**：允许

- **吸光上限**：0

- **离子过程**：受限离子通道

- **显式试剂**：`[O-][O] × 1 ; [OH3+] × 1`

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

### 步骤 1 · 质子转移

平均键能粗估：待定；吸光次数：0

断开 O—? 键；形成 O—? 键。

$$
\begin{gathered}\mathrm{OH}_{3}^{+} \\ {}+ \mathrm{O}^{\bullet}{ - }\allowbreak \mathrm{O}^{-} \\ \downarrow \\ \mathrm{O}^{\bullet}{ - }\allowbreak \mathrm{OH} \\ {}+ \mathrm{OH}_{2}\end{gathered}
$$

省略号表示未反应链段，连接关系沿用结构图。反应中心及相关侧基完整展开，自由基和电荷显式保留。

<details><summary>技术记录</summary>



```json

{
  "event": "299762dbb0ae8bbe2d0204cf488d776e651564f01900b7a1df8a93058325c7f8",
  "rule": "proton_transfer_hetero",
  "edits": [
    {
      "atoms": [
        1,
        0
      ],
      "atom_maps": [
        4,
        3
      ],
      "before": 1,
      "after": 0,
      "maps": [
        4,
        3
      ]
    },
    {
      "atoms": [
        5,
        0
      ],
      "atom_maps": [
        2,
        3
      ],
      "before": 0,
      "after": 1,
      "maps": [
        2,
        3
      ]
    }
  ],
  "evidence": {
    "grade": "model_quantum_chemistry",
    "doi": [
      "10.1002/cphc.202000318"
    ],
    "scope": "Explicit protonation of superoxide gives hydroperoxyl; subsequent disproportionation and O2 spin require separate channels."
  },
  "pending": [
    {
      "side": "reactant",
      "species": "[H:3][O+:4]([H:5])[H:6]",
      "reason": "ionic thermochemistry not parameterized"
    },
    {
      "side": "reactant",
      "species": "[O:1][O-:2]",
      "reason": "ionic thermochemistry not parameterized"
    }
  ],
  "inventory": {
    "G|[O:1][O:2][H:3]": 1,
    "G|[O:4]([H:5])[H:6]": 1
  }
}

```

</details>