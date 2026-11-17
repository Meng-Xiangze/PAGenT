# ps_thermal_styrene

案例验收：通过

# PAGenT · 反应机理候选

## 任务条件

- **目标产物**：C=Cc1ccccc1

- **结构范围**：游离分子

- **热反应**：允许

- **吸光上限**：0

- **离子过程**：不启用

- **显式试剂**：无额外试剂

- **重复结构**：[*:1]CC(c1ccccc1)[*:2]

- **搜索深度**：12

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
  "event": "9d3a9e737c7c960e5a5a77a1be95efa447e8e503ef5533f375b469346e79f205",
  "rule": "polymer.materialize_real_continuation",
  "edits": [],
  "evidence": {
    "grade": "input_topology",
    "scope": "Expand real structure and/or activate known support to test a local rule; no reaction asserted."
  },
  "pending": [],
  "inventory": {
    "C|0b826f5ffd45299f82a5aede765dc3b43002265c3a38c1745987b5b0395badf1": 1
  }
}

```

</details>

### 步骤 1 · 单键均裂

平均键能粗估：+348.0 kJ mol⁻¹；吸光次数：0

断开 C—C 键；生成两个单自由基链段。

$$
\begin{gathered}\cdots{ - }\allowbreak \mathrm{CH}_{2}{ - }\allowbreak \mathrm{CH}\left(\mathrm{C}{}^{\langle 1\rangle}:\mathrm{CH}:\mathrm{CH}:\mathrm{CH}:\mathrm{CH}:\mathrm{CH}{}^{\langle 1\rangle}\right){ - }\cdots \\ \downarrow \\ \cdots{ - }\allowbreak \mathrm{CH}^{\bullet}\left(\mathrm{C}{}^{\langle 1\rangle}:\mathrm{CH}:\mathrm{CH}:\mathrm{CH}:\mathrm{CH}:\mathrm{CH}{}^{\langle 1\rangle}\right) \\ {}+ \cdots{ - }\allowbreak \mathrm{CH}_{2}^{\bullet}\end{gathered}
$$

省略号表示未反应链段，连接关系沿用结构图。反应中心及相关侧基完整展开，自由基和电荷显式保留。

<details><summary>技术记录</summary>



```json

{
  "event": "85b5856adbc21501483c07ebd26ecdde19a350dc15291cdd8109b348e78dbacb",
  "rule": "radical.sigma_homolysis",
  "edits": [
    {
      "atoms": [
        0,
        8
      ],
      "before": 1,
      "after": 0,
      "maps": [
        1,
        9
      ]
    }
  ],
  "evidence": {
    "grade": "structural_template",
    "scope": "No polymer-specific transition state or rate is asserted."
  },
  "pending": [],
  "inventory": {
    "C|0f248d88f0ff27c78104dac3a2b592f4e926360bc39ad5fa79abb5029aa6ee1d": 1,
    "C|16f8ee3724e323381734e5228eea9e530839f8ce2bc5c6bdd18a8012cc8c4451": 1
  }
}

```

</details>

### 表示展开

真实结构的表示展开，不计化学步骤或能量台阶。

<details><summary>技术记录</summary>



```json

{
  "event": "66e23310a65b1ed41d63d311a8704278ed4fed0bafca25c28621718ac482ade5",
  "rule": "polymer.materialize_real_continuation",
  "edits": [],
  "evidence": {
    "grade": "input_topology",
    "scope": "Expand real structure and/or activate known support to test a local rule; no reaction asserted."
  },
  "pending": [],
  "inventory": {
    "C|0f248d88f0ff27c78104dac3a2b592f4e926360bc39ad5fa79abb5029aa6ee1d": 1,
    "C|68b177f2a3f22f18a812a0d1602ae538d70eccc09000c0c1a50a82baebbba1f3": 1
  }
}

```

</details>

### 步骤 2 · β 裂解

平均键能粗估：+82.0 kJ mol⁻¹；吸光次数：0

C—C 单键变为双键；断开 C—C 键。

$$
\begin{gathered}\cdots{ - }\allowbreak \mathrm{CH}_{2}{ - }\allowbreak \mathrm{CH}\left(\mathrm{C}{}^{\langle 1\rangle}:\mathrm{CH}:\mathrm{CH}:\mathrm{CH}:\mathrm{CH}:\mathrm{CH}{}^{\langle 1\rangle}\right){ - }\allowbreak \mathrm{CH}_{2}^{\bullet} \\ \downarrow \\ \cdots{ - }\allowbreak \mathrm{CH}_{2}^{\bullet} \\ {}+ \mathrm{CH}_{2}=\mathrm{CH}{ - }\allowbreak \mathrm{C}{}^{\langle 1\rangle}:\mathrm{CH}:\mathrm{CH}:\mathrm{CH}\left(:\mathrm{CH}:\mathrm{CH}{}^{\langle 1\rangle}\right)\end{gathered}
$$

省略号表示未反应链段，连接关系沿用结构图。反应中心及相关侧基完整展开，自由基和电荷显式保留。

<details><summary>技术记录</summary>



```json

{
  "event": "d7c33e16959ade08c94b0eec6fc2a54c188af23276c2d9a77cfc7b64f12e0d5c",
  "rule": "radical.beta_scission",
  "edits": [
    {
      "atoms": [
        0,
        11
      ],
      "before": 1,
      "after": 2,
      "maps": [
        1,
        25
      ]
    },
    {
      "atoms": [
        11,
        3
      ],
      "before": 1,
      "after": 0,
      "maps": [
        25,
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
    "C|0f248d88f0ff27c78104dac3a2b592f4e926360bc39ad5fa79abb5029aa6ee1d": 1,
    "C|0a00a1aae3ce42fc9c832c8665351f0f8424c6563a0a800eb146501d745e60df": 1,
    "G|[C:1]([H:2])([H:16])=[C:25]([H:19])[c:26]1[c:27]([H:20])[c:28]([H:21])[c:29]([H:22])[c:30]([H:23])[c:31]1[H:24]": 1
  }
}

```

</details>