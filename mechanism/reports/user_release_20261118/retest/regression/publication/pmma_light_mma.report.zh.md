# pmma_light_mma

案例验收：通过

# PAGenT · 反应机理候选

## 任务条件

- **目标产物**：`C=C(C)C(=O)OC`

- **结构范围**：游离分子

- **热反应**：允许

- **吸光上限**：1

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

### 步骤 1 · 羰基吸光激发

平均键能粗估：待定；吸光次数：1

吸收 1 个光子。

$$
\begin{gathered}\cdots{ - }\allowbreak \mathrm{C}\left(\mathrm{CH}_{3}\right)\left(\mathrm{C}\left(=\mathrm{O}\right){ - }\allowbreak \mathrm{O}{ - }\allowbreak \mathrm{CH}_{3}\right){ - }\cdots \\ \overset{h\nu}{\downarrow} \\ \cdots{ - }\allowbreak \mathrm{C}\left(\mathrm{CH}_{3}\right)\left(\mathrm{C}^{\bullet}\left(\mathrm{O}^{\bullet}\right){ - }\allowbreak \mathrm{O}{ - }\allowbreak \mathrm{CH}_{3}\right){ - }\cdots\end{gathered}
$$

省略号表示未反应链段，连接关系沿用结构图。反应中心及相关侧基完整展开，自由基和电荷显式保留。

<details><summary>技术记录</summary>



```json

{
  "event": "7046bd5bea3f080b1f6acc87bf1f801e0ef9af679ef725c7d103dbad4e3c35c7",
  "rule": "photo.absorption.carbonyl",
  "edits": [],
  "evidence": {
    "grade": "model_photophysics",
    "url": [
      "https://pubmed.ncbi.nlm.nih.gov/18154378/",
      "https://pubmed.ncbi.nlm.nih.gov/27539710/"
    ],
    "scope": "Formamide and ester model photophysics; polymer site and alpha-cleavage surface remain pending."
  },
  "pending": [
    {
      "side": "product",
      "token": "C|6ea6a8ac01351cc8776324d1b6253394f82f3fc2901becde729f568e2568bdbb",
      "reason": "electronic-state correction unavailable"
    }
  ],
  "inventory": {
    "C|6ea6a8ac01351cc8776324d1b6253394f82f3fc2901becde729f568e2568bdbb": 1
  }
}

```

</details>

### 步骤 2 · 激发态羰基 α 断键

平均键能粗估：待定；吸光次数：0

断开 C—O 键。

$$
\begin{gathered}\cdots{ - }\allowbreak \mathrm{C}\left(\mathrm{CH}_{3}\right)\left(\mathrm{C}^{\bullet}\left(\mathrm{O}^{\bullet}\right){ - }\allowbreak \mathrm{O}{ - }\allowbreak \mathrm{CH}_{3}\right){ - }\cdots \\ \downarrow \\ \cdots{ - }\allowbreak \mathrm{C}\left(\mathrm{CH}_{3}\right)\left(\mathrm{C}^{\bullet}=\mathrm{O}\right){ - }\cdots \\ {}+ \mathrm{CH}_{3}{ - }\allowbreak \mathrm{O}^{\bullet}\end{gathered}
$$

省略号表示未反应链段，连接关系沿用结构图。反应中心及相关侧基完整展开，自由基和电荷显式保留。

<details><summary>技术记录</summary>



```json

{
  "event": "665068173411dddc717603fabc039745a9f38d43ab62607a99222e136846615f",
  "rule": "photo.carbonyl_alpha_cleavage",
  "edits": [
    {
      "atoms": [
        24,
        26
      ],
      "before": 1,
      "after": 0,
      "maps": [
        25,
        27
      ]
    }
  ],
  "evidence": {
    "grade": "pending",
    "url": [
      "https://authors.library.caltech.edu/records/zm8m4-p1d02"
    ],
    "scope": "Ketone C-C model; C-O, amide and polymer-specific surfaces need validation."
  },
  "pending": [
    {
      "side": "reactant",
      "token": "C|6ea6a8ac01351cc8776324d1b6253394f82f3fc2901becde729f568e2568bdbb",
      "reason": "electronic-state correction unavailable"
    }
  ],
  "inventory": {
    "C|59ac52973f10a820510bf9ecf31637fc16c6c72c216bd1250af8dc91b8c499f5": 1,
    "G|[H:20][C:28]([H:21])([H:22])[O:27]": 1
  }
}

```

</details>

### 步骤 3 · β 裂解

平均键能粗估：+82.0 kJ mol⁻¹；吸光次数：0

C—C 单键变为双键；断开 C—C 键。

$$
\begin{gathered}\cdots{ - }\allowbreak \mathrm{C}\left(\mathrm{CH}_{3}\right)\left(\mathrm{C}^{\bullet}=\mathrm{O}\right){ - }\allowbreak \mathrm{CH}_{2}{ - }\cdots \\ \downarrow \\ \cdots{ - }\allowbreak \mathrm{C}\left(\mathrm{CH}_{3}\right)=\mathrm{C}=\mathrm{O} \\ {}+ \cdots{ - }\allowbreak \mathrm{CH}_{2}^{\bullet}\end{gathered}
$$

省略号表示未反应链段，连接关系沿用结构图。反应中心及相关侧基完整展开，自由基和电荷显式保留。

<details><summary>技术记录</summary>



```json

{
  "event": "7238787e9b0dec60120ec31226435852f79a835c327bb5cb1877a1d9ec6165de",
  "rule": "radical.beta_scission",
  "edits": [
    {
      "atoms": [
        21,
        19
      ],
      "before": 1,
      "after": 2,
      "maps": [
        25,
        23
      ]
    },
    {
      "atoms": [
        19,
        15
      ],
      "before": 1,
      "after": 0,
      "maps": [
        23,
        16
      ]
    }
  ],
  "evidence": {
    "grade": "structural_template",
    "scope": "No polymer-specific transition state or rate is asserted."
  },
  "pending": [],
  "inventory": {
    "G|[H:20][C:28]([H:21])([H:22])[O:27]": 1,
    "C|085785c1d0b7c4497f17eccdbfa3096f6ce326a7a370f8cd07a50d9cc659e3e1": 1,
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
    "G|[H:20][C:28]([H:21])([H:22])[O:27]": 1,
    "C|085785c1d0b7c4497f17eccdbfa3096f6ce326a7a370f8cd07a50d9cc659e3e1": 1,
    "C|fd6eb4115edc24219fe3c6157f8abd1a6206f84b49e9cd3f17c4b8d732ea4969": 1
  }
}

```

</details>

### 步骤 4 · β 裂解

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
    "G|[H:20][C:28]([H:21])([H:22])[O:27]": 1,
    "C|085785c1d0b7c4497f17eccdbfa3096f6ce326a7a370f8cd07a50d9cc659e3e1": 1,
    "C|826796a667b815e583843f701608e2851927767cb1caf6170659373a99b35f84": 1,
    "G|[C:16]([H:29])([H:30])=[C:38]([C:39]([H:32])([H:33])[H:34])[C:40](=[O:41])[O:42][C:43]([H:35])([H:36])[H:37]": 1
  }
}

```

</details>