# pb_triplet_control

案例验收：通过

# PAGenT · 反应机理候选

## 任务条件

- **目标产物**：[C]-[O]-[O;H1]

- **结构范围**：高分子局部结构

- **热反应**：允许

- **吸光上限**：0

- **离子过程**：受限离子通道

- **显式试剂**：O=O × 1

- **重复结构**：[*:1]CC=CC[*:2]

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
  "event": "1f6eb620e397145450458e33918a2526aadcb53396b845515727347edff8fedd",
  "rule": "polymer.materialize_real_continuation",
  "edits": [],
  "evidence": {
    "grade": "input_topology",
    "scope": "Expand real structure and/or activate known support to test a local rule; no reaction asserted."
  },
  "pending": [],
  "inventory": {
    "O|[\"oxygen_electronic_state\",\"X3Sigma_g-\",\"[O:11]=[O:12]\"]": 1,
    "C|4c155708996673674bafc78c686b6d982be6fcd8ff28127e8edbb9b6ca6c8406": 1
  }
}

```

</details>

### 表示展开

真实结构的表示展开，不计化学步骤或能量台阶。

<details><summary>技术记录</summary>



```json

{
  "event": "db0dfeab8f82dad119dd893e767e57a2a4386ad6d5348bf50af75941e024f4c0",
  "rule": "polymer.activate_materialized_region",
  "edits": [],
  "evidence": {
    "grade": "input_topology",
    "scope": "Expand real structure and/or activate known support to test a local rule; no reaction asserted."
  },
  "pending": [],
  "inventory": {
    "O|[\"oxygen_electronic_state\",\"X3Sigma_g-\",\"[O:11]=[O:12]\"]": 1,
    "C|ec79b41551ecf121daa2e97c0ecf8e8b6c992eb3c44d2ee0840b8dc3dc58f3cb": 1
  }
}

```

</details>

### 表示展开

真实结构的表示展开，不计化学步骤或能量台阶。

<details><summary>技术记录</summary>



```json

{
  "event": "73d79380f40fde9363867cf8dc015effed7eb73ad19aa7b75eca117fe15d6f5d",
  "rule": "polymer.materialize_real_continuation",
  "edits": [],
  "evidence": {
    "grade": "input_topology",
    "scope": "Expand real structure and/or activate known support to test a local rule; no reaction asserted."
  },
  "pending": [],
  "inventory": {
    "O|[\"oxygen_electronic_state\",\"X3Sigma_g-\",\"[O:11]=[O:12]\"]": 1,
    "C|28dfec53b1cb3aa9be4699c20a3c2dd929897c2e738ef0feac736be7a3586cf6": 1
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
  "event": "299921617da3434c4a12b6f3ae500a41e783f4d63de75bae93279b9bc4779b3f",
  "rule": "radical.sigma_homolysis",
  "edits": [
    {
      "atoms": [
        0,
        14
      ],
      "before": 1,
      "after": 0,
      "maps": [
        1,
        17
      ]
    }
  ],
  "evidence": {
    "grade": "structural_template",
    "scope": "No polymer-specific transition state or rate is asserted."
  },
  "pending": [],
  "inventory": {
    "O|[\"oxygen_electronic_state\",\"X3Sigma_g-\",\"[O:11]=[O:12]\"]": 1,
    "C|866f687f14f86759bfa6174a729a14d65f1a1ddb5b672cb234e4915078747015": 1,
    "C|bf4a73259deb501e7467f97a17cac6dfc6d266933e128bc9740abec61241c48b": 1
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
  "event": "25540c5090af893e92826b67e8f4b6dd53967bd34851ced9a9e667679fc24ca7",
  "rule": "radical.triplet_O2_radical_capture",
  "edits": [
    {
      "atoms": [
        11,
        12
      ],
      "before": 2,
      "after": 1,
      "maps": [
        11,
        12
      ]
    },
    {
      "atoms": [
        4,
        11
      ],
      "before": 0,
      "after": 1,
      "maps": [
        17,
        11
      ]
    }
  ],
  "evidence": {
    "grade": "structural_template",
    "scope": "No polymer-specific transition state or rate is asserted."
  },
  "pending": [],
  "inventory": {
    "C|bf4a73259deb501e7467f97a17cac6dfc6d266933e128bc9740abec61241c48b": 1,
    "C|f53f5568cc6a5e4727f45aa993ea5ef9b5c19fc2b1de072cb7c53901b0945933": 1
  }
}

```

</details>

### 步骤 3 · 氢原子转移

平均键能粗估：+47.0 kJ mol⁻¹；吸光次数：0

断开 C—? 键；形成 O—? 键。

$$
\begin{gathered}\cdots{ - }\allowbreak \mathrm{CH}=\mathrm{CH}{ - }\allowbreak \mathrm{CH}_{2}{ - }\allowbreak \mathrm{O}{ - }\allowbreak \mathrm{O}^{\bullet} \\ \downarrow \\ \cdots{ - }\allowbreak \mathrm{CH}=\mathrm{C}^{\bullet}\left(\mathrm{CH}_{2}{ - }\allowbreak \mathrm{O}{ - }\allowbreak \mathrm{OH}\right)\end{gathered}
$$

省略号表示未反应链段，连接关系沿用结构图。反应中心及相关侧基完整展开，自由基和电荷显式保留。

<details><summary>技术记录</summary>



```json

{
  "event": "5b67f87b7d1063c5e78d18d0959bde007abd8390d440b9c795040c4af7365267",
  "rule": "radical.H_atom_abstraction",
  "edits": [
    {
      "atoms": [
        5,
        10
      ],
      "before": 1,
      "after": 0,
      "maps": [
        16,
        21
      ]
    },
    {
      "atoms": [
        1,
        10
      ],
      "before": 0,
      "after": 1,
      "maps": [
        12,
        21
      ]
    }
  ],
  "evidence": {
    "grade": "structural_template",
    "scope": "No polymer-specific transition state or rate is asserted."
  },
  "pending": [],
  "inventory": {
    "C|bf4a73259deb501e7467f97a17cac6dfc6d266933e128bc9740abec61241c48b": 1,
    "C|dccabe61e1408ab241337e3e40ac1ce5f8e280672e2c464ff673b617febe01dc": 1
  }
}

```

</details>