# constraints_unordered

案例验收：通过

# PAGenT · 反应机理候选

## 任务条件

- **目标产物**：`C=O`

- **结构范围**：游离分子

- **热反应**：允许

- **吸光上限**：0

- **离子过程**：受限离子通道

- **显式试剂**：`[C-]#[O+] × 1 ; CO[O] × 1 ; O=O × 1`

- **重复结构**：真实续链上下文，见结构数据

- **搜索深度**：3

- **状态展开上限**：2500

- **本轮时间限制**：120 s

- **必经条件的位置**：位于目标生成依赖链上

- **无序必经结构**：`COO[C]=O · 独立游离分子 ; C[O] · 独立游离分子`

- **有序必经结构**：无

停止原因：达到请求路径数

回放检查：通过

## 反应机理候选 1

### 步骤 1 · peroxy radical addition to CO

平均键能粗估：+66.0 kJ mol⁻¹；吸光次数：0

C—O 三键变为双键；形成 C—O 键。

$$
\begin{gathered}\mathrm{C}^{-}\equiv \mathrm{O}^{+} \\ {}+ \mathrm{CH}_{3}{ - }\allowbreak \mathrm{O}{ - }\allowbreak \mathrm{O}^{\bullet} \\ \downarrow \\ \mathrm{O}=\mathrm{C}^{\bullet}{ - }\allowbreak \mathrm{O}{ - }\allowbreak \mathrm{O}{ - }\allowbreak \mathrm{CH}_{3}\end{gathered}
$$

省略号表示未反应链段，连接关系沿用结构图。反应中心及相关侧基完整展开，自由基和电荷显式保留。

<details><summary>技术记录</summary>



```json

{
  "event": "0c7290237410bdf3f1bdd23d146c346fb966f8977227c0a8f542d9975a8bd769",
  "rule": "radical.CO_peroxy_addition",
  "edits": [
    {
      "atoms": [
        0,
        1
      ],
      "before": 3,
      "after": 2,
      "maps": [
        1,
        2
      ]
    },
    {
      "atoms": [
        0,
        7
      ],
      "before": 0,
      "after": 1,
      "maps": [
        1,
        8
      ]
    }
  ],
  "evidence": {
    "grade": "model_quantum_chemistry",
    "doi": [
      "10.1134/S0023158408010011",
      "10.1021/jp067597a"
    ],
    "scope": "ROO radical addition to CO; O-O bond retained in RO-O-C(radical)=O."
  },
  "pending": [],
  "inventory": {
    "O|[\"oxygen_electronic_state\",\"X3Sigma_g-\",\"[O:9]=[O:10]\"]": 1,
    "G|[C:1](=[O:2])[O:8][O:7][C:4]([H:3])([H:5])[H:6]": 1
  }
}

```

</details>

### 步骤 2 · β 裂解

平均键能粗估：-349.0 kJ mol⁻¹；吸光次数：0

C—O 单键变为双键；断开 O—O 键。

$$
\begin{gathered}\mathrm{O}=\mathrm{C}^{\bullet}{ - }\allowbreak \mathrm{O}{ - }\allowbreak \mathrm{O}{ - }\allowbreak \mathrm{CH}_{3} \\ \downarrow \\ \mathrm{O}=\mathrm{C}=\mathrm{O} \\ {}+ \mathrm{CH}_{3}{ - }\allowbreak \mathrm{O}^{\bullet}\end{gathered}
$$

省略号表示未反应链段，连接关系沿用结构图。反应中心及相关侧基完整展开，自由基和电荷显式保留。

<details><summary>技术记录</summary>



```json

{
  "event": "f2d591362ec4b686394f01dc1eb8840ef9bdab85d76097b7cd2f203f23ea3642",
  "rule": "legacy.beta_scission",
  "edits": [
    {
      "atoms": [
        0,
        2
      ],
      "before": 1,
      "after": 2,
      "maps": [
        1,
        8
      ]
    },
    {
      "atoms": [
        2,
        3
      ],
      "before": 1,
      "after": 0,
      "maps": [
        8,
        7
      ]
    }
  ],
  "evidence": {
    "grade": "legacy_structural_template",
    "scope": "See recorded rule and its specific evidence limits."
  },
  "pending": [],
  "inventory": {
    "O|[\"oxygen_electronic_state\",\"X3Sigma_g-\",\"[O:9]=[O:10]\"]": 1,
    "G|[C:1](=[O:2])=[O:8]": 1,
    "G|[H:3][C:4]([H:5])([H:6])[O:7]": 1
  }
}

```

</details>

### 步骤 3 · disproportionation / open-shell pi H acceptor

平均键能粗估：-180.0 kJ mol⁻¹；吸光次数：0

断开 ?—C 键；形成 ?—O 键；C—O 单键变为双键；O—O 双键变为单键。

$$
\begin{gathered}\mathrm{CH}_{3}{ - }\allowbreak \mathrm{O}^{\bullet} \\ {}+ {}^{3}\mathrm{O}_{2} \\ \downarrow \\ \mathrm{CH}_{2}=\mathrm{O} \\ {}+ \mathrm{OH}{ - }\allowbreak \mathrm{O}^{\bullet}\end{gathered}
$$

省略号表示未反应链段，连接关系沿用结构图。反应中心及相关侧基完整展开，自由基和电荷显式保留。

<details><summary>技术记录</summary>



```json

{
  "event": "90e2a536befced62ddb626df14b5fafa13b91d71d90021697ee79e6e6223da03",
  "rule": "legacy.disproportionation_/_open-shell_pi_H_acceptor",
  "edits": [
    {
      "atoms": [
        0,
        1
      ],
      "before": 1,
      "after": 0,
      "maps": [
        3,
        4
      ]
    },
    {
      "atoms": [
        0,
        6
      ],
      "before": 0,
      "after": 1,
      "maps": [
        3,
        10
      ]
    },
    {
      "atoms": [
        1,
        4
      ],
      "before": 1,
      "after": 2,
      "maps": [
        4,
        7
      ]
    },
    {
      "atoms": [
        5,
        6
      ],
      "before": 2,
      "after": 1,
      "maps": [
        9,
        10
      ]
    }
  ],
  "evidence": {
    "grade": "legacy_structural_template",
    "scope": "See recorded rule and its specific evidence limits."
  },
  "pending": [],
  "inventory": {
    "G|[C:1](=[O:2])=[O:8]": 1,
    "G|[C:4]([H:5])([H:6])=[O:7]": 1,
    "G|[H:3][O:10][O:9]": 1
  }
}

```

</details>