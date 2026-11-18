# pb_triplet_control

案例验收：通过

# PAGenT · 反应机理候选

## 任务条件

- **目标产物**：`[C]-[O]-[O;H1]`

- **结构范围**：高分子局部结构

- **热反应**：允许

- **吸光上限**：0

- **离子过程**：受限离子通道

- **显式试剂**：`O=O × 1`

- **重复结构**：`[*:1]CC=CC[*:2]`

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
  "event": "4f973880ee10a28c1487a1c47725ddc970758678472f15de141f77a83391e6af",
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
  "event": "d059ace742e5693127f167b059c8d28870c5776d332811cf4235c81d9fb392dc",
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
  "event": "29a872d8b5044c5bd52df462f8e2f9329530129dd1e62896c5134bde30ee908d",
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
\begin{gathered}\cdots{ - }\allowbreak \mathrm{CH}=\mathrm{CH}{ - }\allowbreak \mathrm{CH}_{2}{ - }\cdots \\ \downarrow \\ \cdots{ - }\allowbreak \mathrm{CH}_{2}^{\bullet} \\ {}+ \cdots{ - }\allowbreak \mathrm{CH}=\mathrm{CH}^{\bullet}\end{gathered}
$$

省略号表示未反应链段，连接关系沿用结构图。反应中心及相关侧基完整展开，自由基和电荷显式保留。

<details><summary>技术记录</summary>



```json

{
  "event": "d059d80a709033907870a667d4ed702c95ffd4d76d2ebbeaa1212eda38ff61ee",
  "rule": "radical.sigma_homolysis",
  "edits": [
    {
      "atoms": [
        3,
        4
      ],
      "before": 1,
      "after": 0,
      "maps": [
        4,
        5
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
    "C|30e7ed47cc161d77eaadbc458c49101721384683aa25fc3868a10712fb3c2743": 1,
    "C|3f946b19c1b1ad7997f6099d34b4224d77f278fd21e232ba0cbd26e5156f3db4": 1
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
  "event": "32fa31dc0943f819e49700f51d84a9bdae37fa821564d1cbbf7fe02a5f8c67a5",
  "rule": "radical.triplet_O2_radical_capture",
  "edits": [
    {
      "atoms": [
        14,
        15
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
        1,
        15
      ],
      "before": 0,
      "after": 1,
      "maps": [
        5,
        12
      ]
    }
  ],
  "evidence": {
    "grade": "structural_template",
    "scope": "No polymer-specific transition state or rate is asserted."
  },
  "pending": [],
  "inventory": {
    "C|3f946b19c1b1ad7997f6099d34b4224d77f278fd21e232ba0cbd26e5156f3db4": 1,
    "C|4937386b67c60156a32b9ced138c87ce7256c7e7a9fe3a1e3904a1d87c55b3c4": 1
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
  "event": "13d05a8c812fbe469a6a73756e80533434cad7534bd2942e425381bfc629b186",
  "rule": "radical.H_atom_abstraction",
  "edits": [
    {
      "atoms": [
        1,
        0
      ],
      "before": 1,
      "after": 0,
      "maps": [
        5,
        2
      ]
    },
    {
      "atoms": [
        3,
        0
      ],
      "before": 0,
      "after": 1,
      "maps": [
        11,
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
    "C|3f946b19c1b1ad7997f6099d34b4224d77f278fd21e232ba0cbd26e5156f3db4": 1,
    "C|f200c2c2f87f83ecf86c319629a48db11ba90ed4dfd9a0357f8843120d8077dc": 1
  }
}

```

</details>