# diene_nonconjugated_control

案例验收：未通过

# PAGenT · 反应机理候选

## 任务条件

- **目标产物**：[#6]1[#6]=[#6][#6]OO1

- **结构范围**：高分子局部结构

- **热反应**：允许

- **吸光上限**：0

- **离子过程**：受限离子通道

- **显式试剂**：O=O × 1

- **重复结构**：[*:1]CC=CCC=CC[*:2]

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
  "event": "62d065ea33b1daeb06bbe2b09b04f210343af556df46d2d858138e47215bfc4e",
  "rule": "polymer.materialize_real_continuation",
  "edits": [],
  "evidence": {
    "grade": "input_topology",
    "scope": "Expand real structure and/or activate known support to test a local rule; no reaction asserted."
  },
  "pending": [],
  "inventory": {
    "O|[\"oxygen_electronic_state\",\"a1Delta_g\",\"[O:18]=[O:19]\"]": 1,
    "C|c04463d8734a24aaa146d02025a375515e883f2361cbf3fc6165e9129f18252b": 1
  }
}

```

</details>

### 表示展开

真实结构的表示展开，不计化学步骤或能量台阶。

<details><summary>技术记录</summary>



```json

{
  "event": "99d0fc31a6f5899c8a80a161c3dee021c5802abebde830e620604b0f0f83befb",
  "rule": "polymer.activate_materialized_region",
  "edits": [],
  "evidence": {
    "grade": "input_topology",
    "scope": "Expand real structure and/or activate known support to test a local rule; no reaction asserted."
  },
  "pending": [],
  "inventory": {
    "O|[\"oxygen_electronic_state\",\"a1Delta_g\",\"[O:18]=[O:19]\"]": 1,
    "C|fa6c8f1af4e3d99fd563b3a6d53642eb695c4c527cd2b4839d35f36a55776ab4": 1
  }
}

```

</details>

### 表示展开

真实结构的表示展开，不计化学步骤或能量台阶。

<details><summary>技术记录</summary>



```json

{
  "event": "a60a56184d99564bc78da664ea90df9fedadf747ba894d4252131a344dceea9a",
  "rule": "polymer.materialize_real_continuation",
  "edits": [],
  "evidence": {
    "grade": "input_topology",
    "scope": "Expand real structure and/or activate known support to test a local rule; no reaction asserted."
  },
  "pending": [],
  "inventory": {
    "O|[\"oxygen_electronic_state\",\"a1Delta_g\",\"[O:18]=[O:19]\"]": 1,
    "C|c87a0fccb0728d02647b762765e459e6af0bf7804d8b458a4273cb3ada96cfa6": 1
  }
}

```

</details>

### 步骤 1 · thermal 1,4 molecular H2 elimination

平均键能粗估：+124.0 kJ mol⁻¹；吸光次数：0

形成 ?—? 键；断开 ?—C 键；断开 ?—C 键；C—C 单键变为双键；C—C 双键变为单键；C—C 单键变为双键。

$$
\begin{gathered}\cdots{ - }\allowbreak \mathrm{CH}_{2}{ - }\allowbreak \mathrm{CH}=\mathrm{CH}{ - }\allowbreak \mathrm{CH}_{2}{ - }\cdots \\ \downarrow \\ \cdots{ - }\allowbreak \mathrm{CH}=\mathrm{CH}{ - }\allowbreak \mathrm{CH}=\mathrm{CH}{ - }\cdots \\ {}+ \mathrm{H}{ - }\allowbreak \mathrm{H}\end{gathered}
$$

省略号表示未反应链段，连接关系沿用结构图。反应中心及相关侧基完整展开，自由基和电荷显式保留。

<details><summary>技术记录</summary>



```json

{
  "event": "575a963079683d9130bf5dfb104c7d588603cff8f53ffc4ddcb2adc85bccaa2b",
  "rule": "concerted.thermal_1,4_molecular_H2_elimination",
  "edits": [
    {
      "atoms": [
        3,
        7
      ],
      "before": 0,
      "after": 1,
      "maps": [
        4,
        8
      ]
    },
    {
      "atoms": [
        3,
        11
      ],
      "before": 1,
      "after": 0,
      "maps": [
        4,
        12
      ]
    },
    {
      "atoms": [
        7,
        14
      ],
      "before": 1,
      "after": 0,
      "maps": [
        8,
        15
      ]
    },
    {
      "atoms": [
        11,
        12
      ],
      "before": 1,
      "after": 2,
      "maps": [
        12,
        13
      ]
    },
    {
      "atoms": [
        12,
        13
      ],
      "before": 2,
      "after": 1,
      "maps": [
        13,
        14
      ]
    },
    {
      "atoms": [
        13,
        14
      ],
      "before": 1,
      "after": 2,
      "maps": [
        14,
        15
      ]
    }
  ],
  "evidence": {
    "doi": [
      "10.1039/TF9676300985",
      "10.1039/A907979C"
    ],
    "method": "1967 thermal 1,4-cyclohexadiene unimolecular H2-loss kinetics; 2000 photoexperiment and computed ground-state pathways.",
    "reference_scope": "1,4-cyclohexadiene reference; general H-C-C=C-C-H templates and polymer transition state require validation."
  },
  "pending": [],
  "inventory": {
    "O|[\"oxygen_electronic_state\",\"a1Delta_g\",\"[O:18]=[O:19]\"]": 1,
    "C|e4be43a18f459f0877b32428d7185c810a4f4e0a961962f6ded638e6098d44bc": 1,
    "G|[H:4][H:8]": 1
  }
}

```

</details>

### 表示展开

真实结构的表示展开，不计化学步骤或能量台阶。

<details><summary>技术记录</summary>



```json

{
  "event": "748f34d8949cf0c9bf7feceab8f1c77bb0c17518caeda2aaa176a5dceb195a86",
  "rule": "polymer.materialize_real_continuation",
  "edits": [],
  "evidence": {
    "grade": "input_topology",
    "scope": "Expand real structure and/or activate known support to test a local rule; no reaction asserted."
  },
  "pending": [],
  "inventory": {
    "O|[\"oxygen_electronic_state\",\"a1Delta_g\",\"[O:18]=[O:19]\"]": 1,
    "G|[H:4][H:8]": 1,
    "C|09a1ad7093cef0a82f21a428fd144d7df1e9e15495d7f82f9bdc052765c6733f": 1
  }
}

```

</details>

### 步骤 2 · 单线态氧与共轭二烯加成

平均键能粗估：+68.3 kJ mol⁻¹；吸光次数：0

C—C 双键变为单键；O—O 双键变为单键；形成 C—O 键。

$$
\begin{gathered}\cdots{ - }\allowbreak \mathrm{CH}=\mathrm{CH}{ - }\cdots \\ {}+ {}^{1}\mathrm{O}_{2} \\ \downarrow \\ \cdots{ - }\allowbreak \mathrm{CH}\left(\mathrm{O}{ - }\allowbreak \mathrm{O}^{\bullet}\right){ - }\allowbreak \mathrm{CH}^{\bullet}{ - }\cdots\end{gathered}
$$

省略号表示未反应链段，连接关系沿用结构图。反应中心及相关侧基完整展开，自由基和电荷显式保留。

<details><summary>技术记录</summary>



```json

{
  "event": "ff66d568d116f8c499f548e6aef9c4bb6ce79ab34295a4ef951139e5c6444ad3",
  "rule": "ros.singlet_O2_diene_diradical_addition",
  "edits": [
    {
      "atoms": [
        9,
        10
      ],
      "before": 2.0,
      "after": 1,
      "maps": [
        12,
        13
      ]
    },
    {
      "atoms": [
        68,
        69
      ],
      "before": 2.0,
      "after": 1,
      "maps": [
        18,
        19
      ]
    },
    {
      "atoms": [
        9,
        68
      ],
      "before": 0,
      "after": 1,
      "maps": [
        12,
        18
      ]
    }
  ],
  "evidence": {
    "grade": "model_quantum_chemistry",
    "doi": [
      "10.1021/ja010138x"
    ],
    "scope": "1,3-cyclohexadiene stepwise diradical surface; transfer to acyclic/polymer diene is a candidate."
  },
  "pending": [],
  "inventory": {
    "G|[H:4][H:8]": 1,
    "C|802c0c7a4a4430e4dadd7ea2ddaff95eb40626b461309707cfce91edd722b6b7": 1
  }
}

```

</details>

### 步骤 3 · 二烯过氧双自由基闭环

平均键能粗估：-261.0 kJ mol⁻¹；吸光次数：0

C—C 单键变为双键；C—C 双键变为单键；形成 O—C 键。

$$
\begin{gathered}\cdots{ - }\allowbreak \mathrm{CH}\left(\mathrm{O}{ - }\allowbreak \mathrm{O}^{\bullet}\right){ - }\allowbreak \mathrm{CH}^{\bullet}{ - }\allowbreak \mathrm{CH}=\mathrm{CH}{ - }\cdots \\ \downarrow \\ \cdots{ - }\allowbreak \mathrm{CH}{}^{\langle 1\rangle}{ - }\allowbreak \mathrm{CH}=\mathrm{CH}{ - }\allowbreak \mathrm{CH}\left(\mathrm{O}{ - }\allowbreak \mathrm{O}{}^{\langle 1\rangle}\right){ - }\cdots\end{gathered}
$$

省略号表示未反应链段，连接关系沿用结构图。反应中心及相关侧基完整展开，自由基和电荷显式保留。

<details><summary>技术记录</summary>



```json

{
  "event": "5bd698364a2cf6beb95fa48a6784d4f7158494d3aa6e43083e4769c453b5b28d",
  "rule": "ros.diene_peroxide_diradical_ring_closure",
  "edits": [
    {
      "atoms": [
        10,
        11
      ],
      "before": 1.0,
      "after": 2,
      "maps": [
        13,
        14
      ]
    },
    {
      "atoms": [
        11,
        12
      ],
      "before": 2.0,
      "after": 1,
      "maps": [
        14,
        15
      ]
    },
    {
      "atoms": [
        16,
        12
      ],
      "before": 0,
      "after": 1,
      "maps": [
        19,
        15
      ]
    }
  ],
  "evidence": {
    "grade": "model_quantum_chemistry",
    "doi": [
      "10.1021/ja010138x"
    ],
    "scope": "Stepwise 1,3-cyclohexadiene singlet-O2 model; local acyclic/polymer transfer is a candidate."
  },
  "pending": [],
  "inventory": {
    "G|[H:4][H:8]": 1,
    "C|55848adfc2195b655bf6c76066f90662f5ef31721227901655144e3cf18c9ca5": 1
  }
}

```

</details>