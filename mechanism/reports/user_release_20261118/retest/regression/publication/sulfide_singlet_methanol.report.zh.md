# sulfide_singlet_methanol

案例验收：通过

# PAGenT · 反应机理候选

## 任务条件

- **目标产物**：`[S](=O)`

- **结构范围**：高分子局部结构

- **热反应**：允许

- **吸光上限**：0

- **离子过程**：受限离子通道

- **显式试剂**：`O=O × 1 ; CO × 1`

- **重复结构**：`[*:1]CCSCC[*:2]`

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
  "event": "32e64ce92a3286067dea273bcade5b571ebe21103842489ae9a963ae9e51593a",
  "rule": "polymer.materialize_real_continuation",
  "edits": [],
  "evidence": {
    "grade": "input_topology",
    "scope": "Expand real structure and/or activate known support to test a local rule; no reaction asserted."
  },
  "pending": [],
  "inventory": {
    "G|[H:16][O:17][C:18]([H:19])([H:20])[H:21]": 1,
    "O|[\"oxygen_electronic_state\",\"a1Delta_g\",\"[O:14]=[O:15]\"]": 1,
    "C|e41e85f742fb4324c859e274715120d6e235ef4738aa98e9845fe1e30173f33c": 1
  }
}

```

</details>

### 表示展开

真实结构的表示展开，不计化学步骤或能量台阶。

<details><summary>技术记录</summary>



```json

{
  "event": "91317df11ad7c64f50dd77b6eb7656d8ca4eeb5a59170a1a5808b6a723394c70",
  "rule": "polymer.activate_materialized_region",
  "edits": [],
  "evidence": {
    "grade": "input_topology",
    "scope": "Expand real structure and/or activate known support to test a local rule; no reaction asserted."
  },
  "pending": [],
  "inventory": {
    "G|[H:16][O:17][C:18]([H:19])([H:20])[H:21]": 1,
    "O|[\"oxygen_electronic_state\",\"a1Delta_g\",\"[O:14]=[O:15]\"]": 1,
    "C|6f17b8fd6a52cf40a0da8a11cd4e7b837280b1ea455ee5f34f030573cf50d2b6": 1
  }
}

```

</details>

### 表示展开

真实结构的表示展开，不计化学步骤或能量台阶。

<details><summary>技术记录</summary>



```json

{
  "event": "baa00bdbfcf63c3cf1661e971807a155df08dc5750f6581108eb77f8af96d98f",
  "rule": "polymer.materialize_real_continuation",
  "edits": [],
  "evidence": {
    "grade": "input_topology",
    "scope": "Expand real structure and/or activate known support to test a local rule; no reaction asserted."
  },
  "pending": [],
  "inventory": {
    "G|[H:16][O:17][C:18]([H:19])([H:20])[H:21]": 1,
    "O|[\"oxygen_electronic_state\",\"a1Delta_g\",\"[O:14]=[O:15]\"]": 1,
    "C|64c3e5d0243ae5dddb2656c705ff0953fb8219953bf82e2baa910a2187ad0845": 1
  }
}

```

</details>

### 步骤 1 · 单线态氧与硫醚加成

平均键能粗估：待定；吸光次数：0

O—O 双键变为单键；形成 S—O 键。

$$
\begin{gathered}\cdots{ - }\allowbreak \mathrm{S}{ - }\cdots \\ {}+ {}^{1}\mathrm{O}_{2} \\ \downarrow \\ \cdots{ - }\allowbreak \mathrm{S}^{+}\left(\mathrm{O}{ - }\allowbreak \mathrm{O}^{-}\right){ - }\cdots\end{gathered}
$$

省略号表示未反应链段，连接关系沿用结构图。反应中心及相关侧基完整展开，自由基和电荷显式保留。

<details><summary>技术记录</summary>



```json

{
  "event": "cb9be60376f152ea2b57623706c81f58523a0d28a454f887af7d0f41a9410f9d",
  "rule": "ros.singlet_O2_sulfide_persulfoxide_addition",
  "edits": [
    {
      "atoms": [
        42,
        41
      ],
      "before": 2.0,
      "after": 1,
      "maps": [
        15,
        14
      ]
    },
    {
      "atoms": [
        19,
        42
      ],
      "before": 0,
      "after": 1,
      "maps": [
        28,
        15
      ]
    }
  ],
  "evidence": {
    "grade": "model_quantum_chemistry",
    "doi": [
      "10.1021/ja973782d"
    ],
    "scope": "Dimethyl sulfide + singlet O2: weakly bound dipolar persulfoxide; named charge-separated local exception."
  },
  "pending": [
    {
      "reason": "no parameterizable covalent resonance drawing"
    },
    {
      "reason": "uncancelled unknown real-bond terms: {'unparameterized:1:C,S': -6}"
    }
  ],
  "inventory": {
    "G|[H:16][O:17][C:18]([H:19])([H:20])[H:21]": 1,
    "C|51b95785c0ec8d2dc4b1bb0aa9b55c78fa846a1c60f12ecf9803904694862bf9": 1
  }
}

```

</details>

### 步骤 2 · 过硫氧化物向硫中心转氧

平均键能粗估：待定；吸光次数：0

断开 O—O 键；S—O 单键变为双键；形成 S—O 键。

$$
\begin{gathered}\cdots{ - }\allowbreak \mathrm{S}^{+}\left(\mathrm{O}{ - }\allowbreak \mathrm{O}^{-}\right){ - }\allowbreak \mathrm{CH}_{2}{ - }\allowbreak \mathrm{CH}_{2}{ - }\allowbreak \mathrm{CH}_{2}{ - }\allowbreak \mathrm{CH}_{2}{ - }\allowbreak \mathrm{S}{ - }\cdots \\ \downarrow \\ \cdots{ - }\allowbreak \mathrm{S}\left(=\mathrm{O}\right){ - }\allowbreak \mathrm{CH}_{2}{ - }\allowbreak \mathrm{CH}_{2}{ - }\allowbreak \mathrm{CH}_{2}{ - }\allowbreak \mathrm{CH}_{2}{ - }\allowbreak \mathrm{S}\left(=\mathrm{O}\right){ - }\cdots\end{gathered}
$$

省略号表示未反应链段，连接关系沿用结构图。反应中心及相关侧基完整展开，自由基和电荷显式保留。

<details><summary>技术记录</summary>



```json

{
  "event": "e426b85e93d2a7cca7d801b1c10ee4df13e8f525675ed29c2e27e5d234ced78a",
  "rule": "ros.persulfoxide_outer_oxygen_transfer",
  "edits": [
    {
      "atoms": [
        14,
        13
      ],
      "before": 1.0,
      "after": 0,
      "maps": [
        15,
        14
      ]
    },
    {
      "atoms": [
        21,
        14
      ],
      "before": 1.0,
      "after": 2,
      "maps": [
        28,
        15
      ]
    },
    {
      "atoms": [
        6,
        13
      ],
      "before": 0,
      "after": 2,
      "maps": [
        7,
        14
      ]
    }
  ],
  "evidence": {
    "grade": "model_quantum_chemistry",
    "doi": [
      "10.1021/ja973782d"
    ],
    "scope": "Computed TS1/TS2 transfers outer oxygen to dimethyl sulfide/sulfoxide; intrachain geometry not computed."
  },
  "pending": [
    {
      "reason": "no parameterizable covalent resonance drawing"
    },
    {
      "reason": "uncancelled unknown real-bond terms: {'unparameterized:1:C,S': 6, 'unparameterized:2:O,S': 2}"
    }
  ],
  "inventory": {
    "G|[H:16][O:17][C:18]([H:19])([H:20])[H:21]": 1,
    "C|ca5a8c1f306188f63896ef58e59faa611d7834f1c4ec50052b74e363ebf9d32a": 1
  }
}

```

</details>