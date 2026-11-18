# diene_singlet_cycle

案例验收：通过

# PAGenT · 反应机理候选

## 任务条件

- **目标产物**：`[#6]1[#6]=[#6][#6]OO1`

- **结构范围**：高分子局部结构

- **热反应**：允许

- **吸光上限**：0

- **离子过程**：受限离子通道

- **显式试剂**：`O=O × 1`

- **重复结构**：`[*:1]CC=CC=CC[*:2]`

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
  "event": "c41af0d4eaf476f544426bfdfa5142e9092876f598d1ccabcfefb0eec1e81d98",
  "rule": "polymer.materialize_real_continuation",
  "edits": [],
  "evidence": {
    "grade": "input_topology",
    "scope": "Expand real structure and/or activate known support to test a local rule; no reaction asserted."
  },
  "pending": [],
  "inventory": {
    "O|[\"oxygen_electronic_state\",\"a1Delta_g\",\"[O:15]=[O:16]\"]": 1,
    "C|527007b333afafc0b8b1d9675717f46d581cb8b618fc485b2128c768e4096a5b": 1
  }
}

```

</details>

### 表示展开

真实结构的表示展开，不计化学步骤或能量台阶。

<details><summary>技术记录</summary>



```json

{
  "event": "188b78473dc34ba35b6e99ff987546a24b0062191131dcfa1a3d260b8356e345",
  "rule": "polymer.activate_materialized_region",
  "edits": [],
  "evidence": {
    "grade": "input_topology",
    "scope": "Expand real structure and/or activate known support to test a local rule; no reaction asserted."
  },
  "pending": [],
  "inventory": {
    "O|[\"oxygen_electronic_state\",\"a1Delta_g\",\"[O:15]=[O:16]\"]": 1,
    "C|1b27249c8b0f833f4bbcbac9c81f44b41f3a6f940bee9e029bb35e5502afca18": 1
  }
}

```

</details>

### 步骤 1 · 单线态氧与共轭二烯加成

平均键能粗估：+68.3 kJ mol⁻¹；吸光次数：0

C—C 双键变为单键；O—O 双键变为单键；形成 C—O 键。

$$
\begin{gathered}\cdots{ - }\allowbreak \mathrm{CH}=\mathrm{CH}{ - }\cdots \\ {}+ {}^{1}\mathrm{O}_{2} \\ \downarrow \\ \cdots{ - }\allowbreak \mathrm{CH}^{\bullet}{ - }\allowbreak \mathrm{CH}\left(\mathrm{O}{ - }\allowbreak \mathrm{O}^{\bullet}\right){ - }\cdots\end{gathered}
$$

省略号表示未反应链段，连接关系沿用结构图。反应中心及相关侧基完整展开，自由基和电荷显式保留。

<details><summary>技术记录</summary>



```json

{
  "event": "2e99b134cfa91504050c60f1c1d5bc63928bffed9804c45cd4e028c03da23725",
  "rule": "ros.singlet_O2_diene_diradical_addition",
  "edits": [
    {
      "atoms": [
        6,
        7
      ],
      "before": 2.0,
      "after": 1,
      "maps": [
        7,
        8
      ]
    },
    {
      "atoms": [
        30,
        31
      ],
      "before": 2.0,
      "after": 1,
      "maps": [
        15,
        16
      ]
    },
    {
      "atoms": [
        6,
        30
      ],
      "before": 0,
      "after": 1,
      "maps": [
        7,
        15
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
    "C|8a766573864eefe4db8933136b25de63d7560c36725c372cb9a6e3d29ac1635b": 1
  }
}

```

</details>

### 表示展开

真实结构的表示展开，不计化学步骤或能量台阶。

<details><summary>技术记录</summary>



```json

{
  "event": "130782dda9e8bc6923fe40404d62ad89f708b41781cf15f4fb1ae2c3968076c6",
  "rule": "polymer.materialize_real_continuation",
  "edits": [],
  "evidence": {
    "grade": "input_topology",
    "scope": "Expand real structure and/or activate known support to test a local rule; no reaction asserted."
  },
  "pending": [],
  "inventory": {
    "C|ba67d29aee5b611ea2439379e07304a482ed1d63e7076f12d91f7791e2b285b7": 1
  }
}

```

</details>

### 步骤 2 · 二烯过氧双自由基闭环

平均键能粗估：-261.0 kJ mol⁻¹；吸光次数：0

C—C 单键变为双键；C—C 双键变为单键；形成 O—C 键。

$$
\begin{gathered}\cdots{ - }\allowbreak \mathrm{CH}\left(\mathrm{O}{ - }\allowbreak \mathrm{O}^{\bullet}\right){ - }\allowbreak \mathrm{CH}^{\bullet}{ - }\allowbreak \mathrm{CH}=\mathrm{CH}{ - }\cdots \\ \downarrow \\ \cdots{ - }\allowbreak \mathrm{CH}{}^{\langle 1\rangle}{ - }\allowbreak \mathrm{CH}=\mathrm{CH}{ - }\allowbreak \mathrm{CH}\left(\mathrm{O}{ - }\allowbreak \mathrm{O}{}^{\langle 1\rangle}\right){ - }\cdots\end{gathered}
$$

省略号表示未反应链段，连接关系沿用结构图。反应中心及相关侧基完整展开，自由基和电荷显式保留。

<details><summary>技术记录</summary>



```json

{
  "event": "523eda56b518ef414d5b6a30e6947fbcd862fee51540431e7463b72d37d858bf",
  "rule": "ros.diene_peroxide_diradical_ring_closure",
  "edits": [
    {
      "atoms": [
        7,
        8
      ],
      "before": 1.0,
      "after": 2,
      "maps": [
        8,
        9
      ]
    },
    {
      "atoms": [
        8,
        9
      ],
      "before": 2.0,
      "after": 1,
      "maps": [
        9,
        10
      ]
    },
    {
      "atoms": [
        15,
        9
      ],
      "before": 0,
      "after": 1,
      "maps": [
        16,
        10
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
    "C|66dc2d133241f87dda87088fedf8ddb552db96dbc81522b1fa4c12c34008349d": 1
  }
}

```

</details>