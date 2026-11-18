# holdout_shared_crosslink_cycle

案例验收：通过

# PAGenT · 反应机理候选

## 任务条件

- **目标产物**：`C=C`

- **结构范围**：游离分子

- **热反应**：允许

- **吸光上限**：0

- **离子过程**：不启用

- **显式试剂**：无额外试剂

- **重复结构**：真实续链上下文，见结构数据

- **搜索深度**：6

- **状态展开上限**：100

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
  "event": "95482f91bf2a68b3ee40c3cd6eb8decbf89fec7eeeabb6ca895312927c5040d8",
  "rule": "polymer.materialize_real_continuation",
  "edits": [],
  "evidence": {
    "grade": "input_topology",
    "scope": "Expand real structure and/or activate known support to test a local rule; no reaction asserted."
  },
  "pending": [],
  "inventory": {
    "C|bc1a822adf56128cd5d4c2fcdf323429710b8936c8ed2c4d1e78498686b0db4c": 1
  }
}

```

</details>

### 步骤 1 · 单键均裂

平均键能粗估：+348.0 kJ mol⁻¹；吸光次数：0

断开 C—C 键。

$$
\begin{gathered}\mathrm{CH}_{2}{}^{\langle 1\rangle}{ - }\allowbreak \mathrm{CH}_{2}{ - }\allowbreak \mathrm{CH}_{2}{ - }\allowbreak \mathrm{CH}_{2}\left(\mathrm{CH}_{2}{ - }\allowbreak \mathrm{CH}_{2}{}^{\langle 1\rangle}\right) \\ \downarrow \\ \mathrm{CH}_{2}^{\bullet}{ - }\allowbreak \mathrm{CH}_{2}{ - }\allowbreak \mathrm{CH}_{2}{ - }\allowbreak \mathrm{CH}_{2}{ - }\allowbreak \mathrm{CH}_{2}{ - }\allowbreak \mathrm{CH}_{2}^{\bullet}\end{gathered}
$$

省略号表示未反应链段，连接关系沿用结构图。反应中心及相关侧基完整展开，自由基和电荷显式保留。

<details><summary>技术记录</summary>



```json

{
  "event": "ec5cde1cb1d4aaf3dac117fac056b1ebf663b6c53e8b6c56dc64280b8bdae1b5",
  "rule": "radical.sigma_homolysis",
  "edits": [
    {
      "atoms": [
        1,
        2
      ],
      "before": 1,
      "after": 0,
      "maps": [
        2,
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
    "G|[C:1]([C:2]([H:9])[H:10])([H:7])([H:8])[C:20]([H:17])([H:18])[C:19]([C:4]([C:3]([H:11])[H:12])([H:13])[H:14])([H:15])[H:16]": 1
  }
}

```

</details>

### 步骤 2 · β 裂解

平均键能粗估：+82.0 kJ mol⁻¹；吸光次数：0

C—C 单键变为双键；断开 C—C 键。

$$
\begin{gathered}\mathrm{CH}_{2}^{\bullet}{ - }\allowbreak \mathrm{CH}_{2}{ - }\allowbreak \mathrm{CH}_{2}{ - }\allowbreak \mathrm{CH}_{2}{ - }\allowbreak \mathrm{CH}_{2}{ - }\allowbreak \mathrm{CH}_{2}^{\bullet} \\ \downarrow \\ \mathrm{CH}_{2}=\mathrm{CH}_{2} \\ {}+ \mathrm{CH}_{2}^{\bullet}{ - }\allowbreak \mathrm{CH}_{2}{ - }\allowbreak \mathrm{CH}_{2}{ - }\allowbreak \mathrm{CH}_{2}^{\bullet}\end{gathered}
$$

省略号表示未反应链段，连接关系沿用结构图。反应中心及相关侧基完整展开，自由基和电荷显式保留。

<details><summary>技术记录</summary>



```json

{
  "event": "0a6ff090c1294ed7f550e333a9798298096dc564afea66550b5dd9844dc25620",
  "rule": "legacy.beta_scission",
  "edits": [
    {
      "atoms": [
        0,
        1
      ],
      "before": 1,
      "after": 2,
      "maps": [
        1,
        2
      ]
    },
    {
      "atoms": [
        0,
        6
      ],
      "before": 1,
      "after": 0,
      "maps": [
        1,
        20
      ]
    }
  ],
  "evidence": {
    "grade": "legacy_structural_template",
    "scope": "See recorded rule and its specific evidence limits."
  },
  "pending": [],
  "inventory": {
    "G|[C:1](=[C:2]([H:9])[H:10])([H:7])[H:8]": 1,
    "G|[C:3]([C:4]([H:13])([H:14])[C:19]([H:15])([H:16])[C:20]([H:17])[H:18])([H:11])[H:12]": 1
  }
}

```

</details>