# sulfide_branched_holdout

案例验收：通过

# PAGenT · 反应机理候选

## 任务条件

- **目标产物**：[S](=O)

- **结构范围**：高分子局部结构

- **热反应**：允许

- **吸光上限**：0

- **离子过程**：受限离子通道

- **显式试剂**：O=O × 1 ; O × 1

- **重复结构**：[*:1]CC(CSCC)SCC[*:2]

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
  "event": "da7b02b10284d39144f7558b0fa2cbc966dd872943ce2e4f0d606b069b9553da",
  "rule": "polymer.materialize_real_continuation",
  "edits": [],
  "evidence": {
    "grade": "input_topology",
    "scope": "Expand real structure and/or activate known support to test a local rule; no reaction asserted."
  },
  "pending": [],
  "inventory": {
    "G|[H:26][O:27][H:28]": 1,
    "O|[\"oxygen_electronic_state\",\"a1Delta_g\",\"[O:24]=[O:25]\"]": 1,
    "C|9c9624e5abb4ae636bf477dbd818dc71da40d39270e6332672cb5079f2db1192": 1
  }
}

```

</details>

### 表示展开

真实结构的表示展开，不计化学步骤或能量台阶。

<details><summary>技术记录</summary>



```json

{
  "event": "be4f9d3cb845abb635002c8b28635dbe65b4b4a7417f35b8af185d2fda4d5d6b",
  "rule": "polymer.activate_materialized_region",
  "edits": [],
  "evidence": {
    "grade": "input_topology",
    "scope": "Expand real structure and/or activate known support to test a local rule; no reaction asserted."
  },
  "pending": [],
  "inventory": {
    "G|[H:26][O:27][H:28]": 1,
    "O|[\"oxygen_electronic_state\",\"a1Delta_g\",\"[O:24]=[O:25]\"]": 1,
    "C|6ccdfb38be4e7a7b0db59f7d46765f46afd07f4870b3062b1c2ca3fc4d8bc273": 1
  }
}

```

</details>

### 表示展开

真实结构的表示展开，不计化学步骤或能量台阶。

<details><summary>技术记录</summary>



```json

{
  "event": "2ee254a984b988a1cf2648d0857a928b39e88f5af77fe60cf36bf426df150b87",
  "rule": "polymer.materialize_real_continuation",
  "edits": [],
  "evidence": {
    "grade": "input_topology",
    "scope": "Expand real structure and/or activate known support to test a local rule; no reaction asserted."
  },
  "pending": [],
  "inventory": {
    "G|[H:26][O:27][H:28]": 1,
    "O|[\"oxygen_electronic_state\",\"a1Delta_g\",\"[O:24]=[O:25]\"]": 1,
    "C|6365e95f3d1308dc681a7f72951b2d5a27cf96159b58fb60e69909785d22251c": 1
  }
}

```

</details>

### 步骤 1 · 单线态氧与硫醚加成

平均键能粗估：待定；吸光次数：0

O—O 双键变为单键；形成 S—O 键。

$$
\begin{gathered}\cdots{ - }\allowbreak \mathrm{CH}\left(\mathrm{CH}_{2}{ - }\allowbreak \mathrm{S}{ - }\allowbreak \mathrm{CH}_{2}{ - }\allowbreak \mathrm{CH}_{3}\right){ - }\cdots \\ {}+ {}^{1}\mathrm{O}_{2} \\ \downarrow \\ \cdots{ - }\allowbreak \mathrm{CH}\left(\mathrm{CH}_{2}{ - }\allowbreak \mathrm{S}^{+}\left(\mathrm{O}{ - }\allowbreak \mathrm{O}^{-}\right){ - }\allowbreak \mathrm{CH}_{2}{ - }\allowbreak \mathrm{CH}_{3}\right){ - }\cdots\end{gathered}
$$

省略号表示未反应链段，连接关系沿用结构图。反应中心及相关侧基完整展开，自由基和电荷显式保留。

<details><summary>技术记录</summary>



```json

{
  "event": "cb8e3cf3bc858c0aa89f43b2ce83af6244a6e23340e5aae3251f27ad67539b77",
  "rule": "ros.singlet_O2_sulfide_persulfoxide_addition",
  "edits": [
    {
      "atoms": [
        71,
        72
      ],
      "before": 2.0,
      "after": 1,
      "maps": [
        24,
        25
      ]
    },
    {
      "atoms": [
        17,
        71
      ],
      "before": 0,
      "after": 1,
      "maps": [
        18,
        24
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
      "reason": "uncancelled unknown real-bond terms: {'unparameterized:1:C,S': -12}"
    }
  ],
  "inventory": {
    "G|[H:26][O:27][H:28]": 1,
    "C|f67ca44401f9c170ac90d32399c27a229b3010717c881265f9fabe4dc9a98721": 1
  }
}

```

</details>

### 步骤 2 · 过硫氧化物向硫中心转氧

平均键能粗估：待定；吸光次数：0

断开 O—O 键；S—O 单键变为双键；形成 S—O 键。

$$
\begin{gathered}\cdots{ - }\allowbreak \mathrm{CH}\left(\mathrm{CH}_{2}{ - }\allowbreak \mathrm{S}^{+}\left(\mathrm{O}{ - }\allowbreak \mathrm{O}^{-}\right){ - }\allowbreak \mathrm{CH}_{2}{ - }\allowbreak \mathrm{CH}_{3}\right){ - }\allowbreak \mathrm{S}{ - }\cdots \\ \downarrow \\ \cdots{ - }\allowbreak \mathrm{CH}\left(\mathrm{CH}_{2}{ - }\allowbreak \mathrm{S}\left(=\mathrm{O}\right){ - }\allowbreak \mathrm{CH}_{2}{ - }\allowbreak \mathrm{CH}_{3}\right){ - }\allowbreak \mathrm{S}\left(=\mathrm{O}\right){ - }\cdots\end{gathered}
$$

省略号表示未反应链段，连接关系沿用结构图。反应中心及相关侧基完整展开，自由基和电荷显式保留。

<details><summary>技术记录</summary>



```json

{
  "event": "e12920ff67124dca3e96fbe75ec7a80ed1b8aa284440633629424ec2e19ac213",
  "rule": "ros.persulfoxide_outer_oxygen_transfer",
  "edits": [
    {
      "atoms": [
        23,
        24
      ],
      "before": 1.0,
      "after": 0,
      "maps": [
        24,
        25
      ]
    },
    {
      "atoms": [
        17,
        23
      ],
      "before": 1.0,
      "after": 2,
      "maps": [
        18,
        24
      ]
    },
    {
      "atoms": [
        20,
        24
      ],
      "before": 0,
      "after": 2,
      "maps": [
        21,
        25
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
      "reason": "uncancelled unknown real-bond terms: {'unparameterized:1:C,S': 12, 'unparameterized:2:O,S': 2}"
    }
  ],
  "inventory": {
    "G|[H:26][O:27][H:28]": 1,
    "C|b1921c8e5bbfc6dd8c9bfb1918ffa66d19b537947132a60d6ade64cb6439075a": 1
  }
}

```

</details>