# pmma_dark_mma

案例验收：通过

# PAGenT · 反应机理候选

## 任务条件

- **目标产物**：`C=C(C)C(=O)OC`

- **结构范围**：游离分子

- **热反应**：允许

- **吸光上限**：0

- **离子过程**：不启用

- **显式试剂**：无额外试剂

- **重复结构**：`[*:1]CC(C)(C(=O)OC)[*:2]`

- **搜索深度**：12

- **状态展开上限**：2500

- **本轮时间限制**：120 s

- **必经条件的位置**：位于目标生成依赖链上

- **无序必经结构**：无

- **有序必经结构**：无

停止原因：达到请求路径数

回放检查：通过

## 反应机理候选 1

### 步骤 1 · 单键均裂

平均键能粗估：+348.0 kJ mol⁻¹；吸光次数：0

断开 C—C 键；生成两个单自由基链段。

$$
\begin{gathered}\cdots{ - }\allowbreak \mathrm{C}\left(\mathrm{CH}_{3}\right)\left(\mathrm{C}\left(=\mathrm{O}\right){ - }\allowbreak \mathrm{O}{ - }\allowbreak \mathrm{CH}_{3}\right){ - }\allowbreak \mathrm{CH}_{2}{ - }\cdots \\ \downarrow \\ \cdots{ - }\allowbreak \mathrm{C}^{\bullet}\left(\mathrm{CH}_{3}\right)\left(\mathrm{C}\left(=\mathrm{O}\right){ - }\allowbreak \mathrm{O}{ - }\allowbreak \mathrm{CH}_{3}\right) \\ {}+ \cdots{ - }\allowbreak \mathrm{CH}_{2}^{\bullet}\end{gathered}
$$

省略号表示未反应链段，连接关系沿用结构图。反应中心及相关侧基完整展开，自由基和电荷显式保留。

<details><summary>技术记录</summary>



```json

{
  "event": "32f554b2ccfcdb4fbd1619609e59bf7668fa32b8356e46c972a6034abf31df5a",
  "rule": "radical.sigma_homolysis",
  "edits": [
    {
      "atoms": [
        15,
        22
      ],
      "before": 1,
      "after": 0,
      "maps": [
        16,
        23
      ]
    }
  ],
  "evidence": {
    "grade": "structural_template",
    "scope": "No polymer-specific transition state or rate is asserted."
  },
  "pending": [],
  "inventory": {
    "C|a6d01f9b3658f96d6cb25eed82d919567cc2a6a74b71d5fc462c14896c4363fe": 1,
    "C|b64faece3f83fcf8e1e20de65281f5644716394c4d4e1380d7f870384dbf4f20": 1
  }
}

```

</details>

### 表示展开

真实结构的表示展开，不计化学步骤或能量台阶。

<details><summary>技术记录</summary>



```json

{
  "event": "7f60a6f93fee788b2134e0e400252f28fd3814b224cd50e13e338634962fcd75",
  "rule": "polymer.materialize_real_continuation",
  "edits": [],
  "evidence": {
    "grade": "input_topology",
    "scope": "Expand real structure and/or activate known support to test a local rule; no reaction asserted."
  },
  "pending": [],
  "inventory": {
    "C|a6d01f9b3658f96d6cb25eed82d919567cc2a6a74b71d5fc462c14896c4363fe": 1,
    "C|fd6eb4115edc24219fe3c6157f8abd1a6206f84b49e9cd3f17c4b8d732ea4969": 1
  }
}

```

</details>

### 步骤 2 · β 裂解

平均键能粗估：+82.0 kJ mol⁻¹；吸光次数：0

C—C 单键变为双键；断开 C—C 键。

$$
\begin{gathered}\cdots{ - }\allowbreak \mathrm{CH}_{2}{ - }\allowbreak \mathrm{C}\left(\mathrm{CH}_{3}\right)\left(\mathrm{C}\left(=\mathrm{O}\right){ - }\allowbreak \mathrm{O}{ - }\allowbreak \mathrm{CH}_{3}\right){ - }\allowbreak \mathrm{CH}_{2}^{\bullet} \\ \downarrow \\ \cdots{ - }\allowbreak \mathrm{CH}_{2}^{\bullet} \\ {}+ \mathrm{CH}_{2}=\mathrm{C}\left(\mathrm{CH}_{3}\right){ - }\allowbreak \mathrm{C}\left(=\mathrm{O}\right){ - }\allowbreak \mathrm{O}{ - }\allowbreak \mathrm{CH}_{3}\end{gathered}
$$

省略号表示未反应链段，连接关系沿用结构图。反应中心及相关侧基完整展开，自由基和电荷显式保留。

<details><summary>技术记录</summary>



```json

{
  "event": "5fe9cd603e85a3ae5e306f7e4ae5980c775d80f981ed0f6be34d3a50832bf70b",
  "rule": "radical.beta_scission",
  "edits": [
    {
      "atoms": [
        0,
        10
      ],
      "before": 1,
      "after": 2,
      "maps": [
        16,
        38
      ]
    },
    {
      "atoms": [
        10,
        3
      ],
      "before": 1,
      "after": 0,
      "maps": [
        38,
        31
      ]
    }
  ],
  "evidence": {
    "grade": "structural_template",
    "scope": "No polymer-specific transition state or rate is asserted."
  },
  "pending": [],
  "inventory": {
    "C|a6d01f9b3658f96d6cb25eed82d919567cc2a6a74b71d5fc462c14896c4363fe": 1,
    "C|826796a667b815e583843f701608e2851927767cb1caf6170659373a99b35f84": 1,
    "G|[C:16]([H:29])([H:30])=[C:38]([C:39]([H:32])([H:33])[H:34])[C:40](=[O:41])[O:42][C:43]([H:35])([H:36])[H:37]": 1
  }
}

```

</details>