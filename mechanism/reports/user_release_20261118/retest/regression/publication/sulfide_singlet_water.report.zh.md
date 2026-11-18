# sulfide_singlet_water

案例验收：通过

# PAGenT · 反应机理候选

## 任务条件

- **目标产物**：`[S](=O)`

- **结构范围**：高分子局部结构

- **热反应**：允许

- **吸光上限**：0

- **离子过程**：受限离子通道

- **显式试剂**：`O=O × 1 ; O × 1`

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
  "event": "574af059680379a3df948f669b88c8df2af8502c0f0b24d2e93158f9017466ca",
  "rule": "polymer.materialize_real_continuation",
  "edits": [],
  "evidence": {
    "grade": "input_topology",
    "scope": "Expand real structure and/or activate known support to test a local rule; no reaction asserted."
  },
  "pending": [],
  "inventory": {
    "G|[H:16][O:17][H:18]": 1,
    "O|[\"oxygen_electronic_state\",\"a1Delta_g\",\"[O:14]=[O:15]\"]": 1,
    "C|b3e148fc3ab38026d32743f5e11d7a1e7233da7ea660c8adcd58f066e47a56a1": 1
  }
}

```

</details>

### 表示展开

真实结构的表示展开，不计化学步骤或能量台阶。

<details><summary>技术记录</summary>



```json

{
  "event": "de03a1259772272394502735a6549aa4ae7e595d9660ea7e8ffe202e5ab3e445",
  "rule": "polymer.activate_materialized_region",
  "edits": [],
  "evidence": {
    "grade": "input_topology",
    "scope": "Expand real structure and/or activate known support to test a local rule; no reaction asserted."
  },
  "pending": [],
  "inventory": {
    "G|[H:16][O:17][H:18]": 1,
    "O|[\"oxygen_electronic_state\",\"a1Delta_g\",\"[O:14]=[O:15]\"]": 1,
    "C|78af37ac61ddfd16d41ae294084fbeb35f0bf1fe2f94b962dc87bf419e45619d": 1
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
  "event": "7503b2c364d6dbdfe43abda5e8e36582675421bb41d8d1269e54e09c308f9df9",
  "rule": "ros.singlet_O2_sulfide_persulfoxide_addition",
  "edits": [
    {
      "atoms": [
        29,
        28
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
        29
      ],
      "before": 0,
      "after": 1,
      "maps": [
        25,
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
      "reason": "uncancelled unknown real-bond terms: {'unparameterized:1:C,S': -4}"
    }
  ],
  "inventory": {
    "G|[H:16][O:17][H:18]": 1,
    "C|cfdf68e849136943de3571999003d22d928572b8782acc61878e9070d0912e02": 1
  }
}

```

</details>

### 步骤 2 · 过硫氧化物向硫中心转氧

平均键能粗估：待定；吸光次数：0

断开 O—O 键；S—O 单键变为双键；形成 S—O 键。

$$
\begin{gathered}\cdots{ - }\allowbreak \mathrm{S}{ - }\allowbreak \mathrm{CH}_{2}{ - }\allowbreak \mathrm{CH}_{2}{ - }\allowbreak \mathrm{CH}_{2}{ - }\allowbreak \mathrm{CH}_{2}{ - }\allowbreak \mathrm{S}^{+}\left(\mathrm{O}{ - }\allowbreak \mathrm{O}^{-}\right){ - }\cdots \\ \downarrow \\ \cdots{ - }\allowbreak \mathrm{S}\left(=\mathrm{O}\right){ - }\allowbreak \mathrm{CH}_{2}{ - }\allowbreak \mathrm{CH}_{2}{ - }\allowbreak \mathrm{CH}_{2}{ - }\allowbreak \mathrm{CH}_{2}{ - }\allowbreak \mathrm{S}\left(=\mathrm{O}\right){ - }\cdots\end{gathered}
$$

省略号表示未反应链段，连接关系沿用结构图。反应中心及相关侧基完整展开，自由基和电荷显式保留。

<details><summary>技术记录</summary>



```json

{
  "event": "09bd2944eeeab713050956c82d6ec0409d59c19d97efe51a1bdd9cfc5f517dde",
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
        25,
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
      "reason": "uncancelled unknown real-bond terms: {'unparameterized:1:C,S': 4, 'unparameterized:2:O,S': 2}"
    }
  ],
  "inventory": {
    "G|[H:16][O:17][H:18]": 1,
    "C|e9b56096501c7448ef9d28a9c220448767d29457ef3ff712e9fa3718ffbd091f": 1
  }
}

```

</details>