# ptfe_thermal_tfe

案例验收：通过

# PAGenT · 反应机理候选

## 任务条件

- **目标产物**：C(=C(F)F)(F)F

- **结构范围**：游离分子

- **热反应**：允许

- **吸光上限**：0

- **离子过程**：不启用

- **显式试剂**：无额外试剂

- **重复结构**：[*:1]C(F)(F)C(F)(F)[*:2]

- **搜索深度**：12

- **状态展开上限**：3500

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
  "event": "0644eb838d3ca0d1d1b8eaf429af871b133aefae078f012e40a12e80c4bef5bd",
  "rule": "polymer.materialize_real_continuation",
  "edits": [],
  "evidence": {
    "grade": "input_topology",
    "scope": "Expand real structure and/or activate known support to test a local rule; no reaction asserted."
  },
  "pending": [],
  "inventory": {
    "C|71c201cc49adf1ebe616c8fc35319868be6c8fcfdcb7f7cb86c6ef52dcd879d1": 1
  }
}

```

</details>

### 步骤 1 · 单键均裂

平均键能粗估：+348.0 kJ mol⁻¹；吸光次数：0

断开 C—C 键；生成两个单自由基链段。

$$
\begin{gathered}\cdots{ - }\allowbreak \mathrm{C}\left(\mathrm{F}\right)\left(\mathrm{F}\right){ - }\allowbreak \mathrm{C}\left(\mathrm{F}\right)\left(\mathrm{F}\right){ - }\cdots \\ \downarrow \\ \cdots{ - }\allowbreak \mathrm{C}^{\bullet}\left(\mathrm{F}\right)\left(\mathrm{F}\right) \\ {}+ \cdots{ - }\allowbreak \mathrm{C}^{\bullet}\left(\mathrm{F}\right)\left(\mathrm{F}\right)\end{gathered}
$$

省略号表示未反应链段，连接关系沿用结构图。反应中心及相关侧基完整展开，自由基和电荷显式保留。

<details><summary>技术记录</summary>



```json

{
  "event": "39e46fe966fc947fa50c246190449311ee73ca31c1ca099098a1b8fcfddacfc6",
  "rule": "radical.sigma_homolysis",
  "edits": [
    {
      "atoms": [
        0,
        3
      ],
      "before": 1,
      "after": 0,
      "maps": [
        1,
        4
      ]
    }
  ],
  "evidence": {
    "grade": "structural_template",
    "scope": "No polymer-specific transition state or rate is asserted."
  },
  "pending": [],
  "inventory": {
    "C|6e4631e3af129beb9b28b956bba6bb93c9edccc60b404ed1806c7a30e0a09070": 1,
    "C|7e1b3ffd4e2a108839e43e69a39862dd550cd8ffa4b223b6f35e3f0bbf864397": 1
  }
}

```

</details>

### 表示展开

真实结构的表示展开，不计化学步骤或能量台阶。

<details><summary>技术记录</summary>



```json

{
  "event": "99988187c28a884bd88eeddfb37d752bb01de7904d01ae21c73512f7374484bf",
  "rule": "polymer.materialize_real_continuation",
  "edits": [],
  "evidence": {
    "grade": "input_topology",
    "scope": "Expand real structure and/or activate known support to test a local rule; no reaction asserted."
  },
  "pending": [],
  "inventory": {
    "C|6e4631e3af129beb9b28b956bba6bb93c9edccc60b404ed1806c7a30e0a09070": 1,
    "C|77ba53dd8673ca2927d40575d473a13f2635117429bd809d3e780396c2e562aa": 1
  }
}

```

</details>

### 步骤 2 · β 裂解

平均键能粗估：+82.0 kJ mol⁻¹；吸光次数：0

C—C 单键变为双键；断开 C—C 键。

$$
\begin{gathered}\cdots{ - }\allowbreak \mathrm{C}\left(\mathrm{F}\right)\left(\mathrm{F}\right){ - }\allowbreak \mathrm{C}\left(\mathrm{F}\right)\left(\mathrm{F}\right){ - }\allowbreak \mathrm{C}^{\bullet}\left(\mathrm{F}\right)\left(\mathrm{F}\right) \\ \downarrow \\ \cdots{ - }\allowbreak \mathrm{C}^{\bullet}\left(\mathrm{F}\right)\left(\mathrm{F}\right) \\ {}+ \mathrm{F}{ - }\allowbreak \mathrm{C}\left(\mathrm{F}\right)=\mathrm{C}\left(\mathrm{F}\right){ - }\allowbreak \mathrm{F}\end{gathered}
$$

省略号表示未反应链段，连接关系沿用结构图。反应中心及相关侧基完整展开，自由基和电荷显式保留。

<details><summary>技术记录</summary>



```json

{
  "event": "dcc9d8861b215a5717cda737c11d5885a8387e7e723a45da15e555adbb9fc19b",
  "rule": "radical.beta_scission",
  "edits": [
    {
      "atoms": [
        0,
        6
      ],
      "before": 1,
      "after": 2,
      "maps": [
        1,
        10
      ]
    },
    {
      "atoms": [
        6,
        3
      ],
      "before": 1,
      "after": 0,
      "maps": [
        10,
        7
      ]
    }
  ],
  "evidence": {
    "grade": "structural_template",
    "scope": "No polymer-specific transition state or rate is asserted."
  },
  "pending": [],
  "inventory": {
    "C|6e4631e3af129beb9b28b956bba6bb93c9edccc60b404ed1806c7a30e0a09070": 1,
    "C|45f79d09f6966e347515d9c3501184fb78da8b6a98c7d194754911e2cd734b10": 1,
    "G|[C:1]([F:2])([F:3])=[C:10]([F:11])[F:12]": 1
  }
}

```

</details>