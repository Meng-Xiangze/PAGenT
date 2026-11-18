# pb_singlet_ene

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
  "event": "9e8e1b2e85b0a390cb194974cafc1232423485457c5e2888d2f42abbb99c52dd",
  "rule": "polymer.materialize_real_continuation",
  "edits": [],
  "evidence": {
    "grade": "input_topology",
    "scope": "Expand real structure and/or activate known support to test a local rule; no reaction asserted."
  },
  "pending": [],
  "inventory": {
    "O|[\"oxygen_electronic_state\",\"a1Delta_g\",\"[O:11]=[O:12]\"]": 1,
    "C|3061a3a6efd490f22306ea546a9c3570eb11abced9463a256d72c25aa0f2de98": 1
  }
}

```

</details>

### 表示展开

真实结构的表示展开，不计化学步骤或能量台阶。

<details><summary>技术记录</summary>



```json

{
  "event": "04f72cb452e3a4592fd6649feefba67fd6a806551e59d228d7a9098149332b51",
  "rule": "polymer.activate_materialized_region",
  "edits": [],
  "evidence": {
    "grade": "input_topology",
    "scope": "Expand real structure and/or activate known support to test a local rule; no reaction asserted."
  },
  "pending": [],
  "inventory": {
    "O|[\"oxygen_electronic_state\",\"a1Delta_g\",\"[O:11]=[O:12]\"]": 1,
    "C|bd2196ed0f0980cfc50dffbb14e9a7d9577b43055145cda9143bde0b3e73cc35": 1
  }
}

```

</details>

### 表示展开

真实结构的表示展开，不计化学步骤或能量台阶。

<details><summary>技术记录</summary>



```json

{
  "event": "6349da4ed15beef0a37f5b6bdeff77ec38be110616bc1b143479d64e5c2e58a9",
  "rule": "polymer.materialize_real_continuation",
  "edits": [],
  "evidence": {
    "grade": "input_topology",
    "scope": "Expand real structure and/or activate known support to test a local rule; no reaction asserted."
  },
  "pending": [],
  "inventory": {
    "O|[\"oxygen_electronic_state\",\"a1Delta_g\",\"[O:11]=[O:12]\"]": 1,
    "C|ac44c1bad392740e0c6e4d68ea09970cb0c23a3ec55c6784771d54138e389013": 1
  }
}

```

</details>

### 步骤 1 · 单线态氧烯反应（净过程）

平均键能粗估：-150.7 kJ mol⁻¹；吸光次数：0

C—C 双键变为单键；C—C 单键变为双键；断开 C—? 键；形成 C—O 键；O—O 双键变为单键；形成 O—? 键。

$$
\begin{gathered}\cdots{ - }\allowbreak \mathrm{CH}_{2}{ - }\allowbreak \mathrm{CH}=\mathrm{CH}{ - }\cdots \\ {}+ {}^{1}\mathrm{O}_{2} \\ \downarrow \\ \cdots{ - }\allowbreak \mathrm{CH}=\mathrm{CH}{ - }\allowbreak \mathrm{CH}\left(\mathrm{O}{ - }\allowbreak \mathrm{OH}\right){ - }\cdots\end{gathered}
$$

省略号表示未反应链段，连接关系沿用结构图。反应中心及相关侧基完整展开，自由基和电荷显式保留。

<details><summary>技术记录</summary>



```json

{
  "event": "5594f88c875e4ec2aae0a22dafb370b0c0c2123eda7af7fedfef52ff08889ad2",
  "rule": "singlet_oxygen.singlet_O2_ene_hydroperoxide_candidate",
  "edits": [
    {
      "atoms": [
        3,
        2
      ],
      "before": 2,
      "after": 1,
      "maps": [
        4,
        3
      ]
    },
    {
      "atoms": [
        2,
        0
      ],
      "before": 1,
      "after": 2,
      "maps": [
        3,
        1
      ]
    },
    {
      "atoms": [
        0,
        5
      ],
      "before": 1,
      "after": 0,
      "maps": [
        1,
        6
      ]
    },
    {
      "atoms": [
        3,
        32
      ],
      "before": 0,
      "after": 1,
      "maps": [
        4,
        11
      ]
    },
    {
      "atoms": [
        32,
        33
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
        33,
        5
      ],
      "before": 0,
      "after": 1,
      "maps": [
        12,
        6
      ]
    }
  ],
  "evidence": {
    "grade": "model_experiment_and_quantum",
    "doi": [
      "10.1021/ja027225p"
    ],
    "scope": "Simple-alkene isotope experiments/computation; substrate-specific TS count and geometry pending."
  },
  "pending": [],
  "inventory": {
    "C|eb0f3926bba2432e59aed27dd40b535b4a1d4a0fae23617996b32d26d87a17b0": 1
  }
}

```

</details>