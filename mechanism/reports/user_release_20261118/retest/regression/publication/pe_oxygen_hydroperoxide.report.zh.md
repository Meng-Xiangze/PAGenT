# pe_oxygen_hydroperoxide

案例验收：通过

# PAGenT · 反应机理候选

## 任务条件

- **目标产物**：`[#6]-[O]-[O;H1]`

- **结构范围**：高分子局部结构

- **热反应**：允许

- **吸光上限**：0

- **离子过程**：不启用

- **显式试剂**：`O=O × 1 ; O=O × 1`

- **重复结构**：`[*:1]CC[*:2]`

- **搜索深度**：10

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
  "event": "d716793ce1b5e6713e8d557a591a438500af92fd1b59753923f18186dcfbcd4e",
  "rule": "polymer.materialize_real_continuation",
  "edits": [],
  "evidence": {
    "grade": "input_topology",
    "scope": "Expand real structure and/or activate known support to test a local rule; no reaction asserted."
  },
  "pending": [],
  "inventory": {
    "O|[\"oxygen_electronic_state\",\"X3Sigma_g-\",\"[O:7]=[O:8]\"]": 1,
    "O|[\"oxygen_electronic_state\",\"X3Sigma_g-\",\"[O:9]=[O:10]\"]": 1,
    "C|96049e4e775a1da343e3b015abb4d1630c3ab2e90d0d1fa67a571f9d3b10afa3": 1
  }
}

```

</details>

### 步骤 1 · 单键均裂

平均键能粗估：+348.0 kJ mol⁻¹；吸光次数：0

断开 C—C 键；生成两个单自由基链段。

$$
\begin{gathered}\cdots{ - }\allowbreak \mathrm{CH}_{2}{ - }\allowbreak \mathrm{CH}_{2}{ - }\cdots \\ \downarrow \\ \cdots{ - }\allowbreak \mathrm{CH}_{2}^{\bullet} \\ {}+ \cdots{ - }\allowbreak \mathrm{CH}_{2}^{\bullet}\end{gathered}
$$

省略号表示未反应链段，连接关系沿用结构图。反应中心及相关侧基完整展开，自由基和电荷显式保留。

<details><summary>技术记录</summary>



```json

{
  "event": "26ce857be9d24dadb89a5a8d623baf6bc9f0d3ac40b55fa6a9ced708d0427f0e",
  "rule": "radical.sigma_homolysis",
  "edits": [
    {
      "atoms": [
        0,
        1
      ],
      "before": 1,
      "after": 0,
      "maps": [
        1,
        2
      ]
    }
  ],
  "evidence": {
    "grade": "structural_template",
    "scope": "No polymer-specific transition state or rate is asserted."
  },
  "pending": [],
  "inventory": {
    "O|[\"oxygen_electronic_state\",\"X3Sigma_g-\",\"[O:7]=[O:8]\"]": 1,
    "O|[\"oxygen_electronic_state\",\"X3Sigma_g-\",\"[O:9]=[O:10]\"]": 1,
    "C|5231fdcbd4338331372da26f769897c867ef621fcd04dc212197c3a46473f125": 1,
    "C|5a557b870f688558abcb125a2d34f8e524b9bbe378f930110a1f1d823fc3e679": 1
  }
}

```

</details>

### 步骤 2 · 三重态氧捕获

平均键能粗估：-103.0 kJ mol⁻¹；吸光次数：0

O—O 双键变为单键；形成 C—O 键。

$$
\begin{gathered}\cdots{ - }\allowbreak \mathrm{CH}_{2}^{\bullet} \\ {}+ {}^{3}\mathrm{O}_{2} \\ \downarrow \\ \cdots{ - }\allowbreak \mathrm{CH}_{2}{ - }\allowbreak \mathrm{O}{ - }\allowbreak \mathrm{O}^{\bullet}\end{gathered}
$$

省略号表示未反应链段，连接关系沿用结构图。反应中心及相关侧基完整展开，自由基和电荷显式保留。

<details><summary>技术记录</summary>



```json

{
  "event": "458aa9542691b8b580795e89214e83575c7527d08500fefb2dd92b404934966c",
  "rule": "radical.triplet_O2_radical_capture",
  "edits": [
    {
      "atoms": [
        10,
        11
      ],
      "before": 2,
      "after": 1,
      "maps": [
        7,
        8
      ]
    },
    {
      "atoms": [
        0,
        11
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
    "grade": "structural_template",
    "scope": "No polymer-specific transition state or rate is asserted."
  },
  "pending": [],
  "inventory": {
    "O|[\"oxygen_electronic_state\",\"X3Sigma_g-\",\"[O:9]=[O:10]\"]": 1,
    "C|5231fdcbd4338331372da26f769897c867ef621fcd04dc212197c3a46473f125": 1,
    "C|0104d01817b808b9e7a0773e43cd5afbbb31fb099709b2c87c758541995c4339": 1
  }
}

```

</details>

### 步骤 3 · 氢原子转移

平均键能粗估：+47.0 kJ mol⁻¹；吸光次数：0

断开 C—? 键；形成 O—? 键。

$$
\begin{gathered}\cdots{ - }\allowbreak \mathrm{CH}_{2}{ - }\allowbreak \mathrm{O}{ - }\allowbreak \mathrm{O}^{\bullet} \\ \downarrow \\ \cdots{ - }\allowbreak \mathrm{CH}^{\bullet}\left(\mathrm{O}{ - }\allowbreak \mathrm{OH}\right)\end{gathered}
$$

省略号表示未反应链段，连接关系沿用结构图。反应中心及相关侧基完整展开，自由基和电荷显式保留。

<details><summary>技术记录</summary>



```json

{
  "event": "4af89e0b014e427531c3eb9ffefa4072881e15e80e8d51dfc98bc2f502c82cfe",
  "rule": "radical.H_atom_abstraction",
  "edits": [
    {
      "atoms": [
        0,
        1
      ],
      "before": 1,
      "after": 0,
      "maps": [
        1,
        3
      ]
    },
    {
      "atoms": [
        3,
        1
      ],
      "before": 0,
      "after": 1,
      "maps": [
        7,
        3
      ]
    }
  ],
  "evidence": {
    "grade": "structural_template",
    "scope": "No polymer-specific transition state or rate is asserted."
  },
  "pending": [],
  "inventory": {
    "O|[\"oxygen_electronic_state\",\"X3Sigma_g-\",\"[O:9]=[O:10]\"]": 1,
    "C|5231fdcbd4338331372da26f769897c867ef621fcd04dc212197c3a46473f125": 1,
    "C|7bb55a44ff1504a8408de9940f6a8d2a7497455c57bceb12b88239b7dcee95ac": 1
  }
}

```

</details>