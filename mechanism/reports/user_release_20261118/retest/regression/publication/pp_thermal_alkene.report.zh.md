# pp_thermal_alkene

案例验收：通过

# PAGenT · 反应机理候选

## 任务条件

- **目标产物**：`[#6]=[#6]`

- **结构范围**：高分子局部结构

- **热反应**：允许

- **吸光上限**：0

- **离子过程**：不启用

- **显式试剂**：无额外试剂

- **重复结构**：`[*:1]CC(C)[*:2]`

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
  "event": "09a3d1115b1f649136dd97bea4fe31c93bf858f72e5cdebe2e3f06e9c401e3f5",
  "rule": "polymer.materialize_real_continuation",
  "edits": [],
  "evidence": {
    "grade": "input_topology",
    "scope": "Expand real structure and/or activate known support to test a local rule; no reaction asserted."
  },
  "pending": [],
  "inventory": {
    "C|2186a0d3406e7280f596155253eccd05fbfd1c02a7bcb49ef650118cd783e388": 1
  }
}

```

</details>

### 表示展开

真实结构的表示展开，不计化学步骤或能量台阶。

<details><summary>技术记录</summary>



```json

{
  "event": "eb89b0e18a0d56502d158405c0651228a6af326cb6ccc0ca10d7c57f5d0f63b2",
  "rule": "polymer.activate_materialized_region",
  "edits": [],
  "evidence": {
    "grade": "input_topology",
    "scope": "Expand real structure and/or activate known support to test a local rule; no reaction asserted."
  },
  "pending": [],
  "inventory": {
    "C|3573b85e7a7c21c975252c2b64434cd9a75f338133ad73c6b2a7053723e56abd": 1
  }
}

```

</details>

### 步骤 1 · 单键均裂

平均键能粗估：+348.0 kJ mol⁻¹；吸光次数：0

断开 C—C 键；生成两个单自由基组分。

$$
\begin{gathered}\cdots{ - }\allowbreak \mathrm{CH}\left(\mathrm{CH}_{3}\right){ - }\cdots \\ \downarrow \\ \cdots{ - }\allowbreak \mathrm{CH}^{\bullet}{ - }\cdots \\ {}+ \mathrm{CH}_{3}^{\bullet}\end{gathered}
$$

省略号表示未反应链段，连接关系沿用结构图。反应中心及相关侧基完整展开，自由基和电荷显式保留。

<details><summary>技术记录</summary>



```json

{
  "event": "bd24561e023b8935a1df42571de8f98743f671147d0f09ae0efda730fdcb27d8",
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
    "C|932a5e7fd71ca6b5b508b464fa3c73c9c8c403285a0a0d7cc35bc4b3e115f59e": 1,
    "G|[C:3]([H:7])([H:8])[H:9]": 1
  }
}

```

</details>

### 表示展开

真实结构的表示展开，不计化学步骤或能量台阶。

<details><summary>技术记录</summary>



```json

{
  "event": "6615b3698b4d63b5f904463de3eef24b3e7b75824a9a348f7abb51a88d9aaed1",
  "rule": "polymer.materialize_real_continuation",
  "edits": [],
  "evidence": {
    "grade": "input_topology",
    "scope": "Expand real structure and/or activate known support to test a local rule; no reaction asserted."
  },
  "pending": [],
  "inventory": {
    "G|[C:3]([H:7])([H:8])[H:9]": 1,
    "C|dbe5a09590c286e7868ddd17e2ed26a06292057df77de256b3ea6e66964121f4": 1
  }
}

```

</details>

### 步骤 2 · β 裂解

平均键能粗估：+82.0 kJ mol⁻¹；吸光次数：0

C—C 单键变为双键；断开 C—C 键。

$$
\begin{gathered}\cdots{ - }\allowbreak \mathrm{CH}^{\bullet}{ - }\allowbreak \mathrm{CH}_{2}{ - }\allowbreak \mathrm{CH}\left(\mathrm{CH}_{3}\right){ - }\cdots \\ \downarrow \\ \cdots{ - }\allowbreak \mathrm{CH}^{\bullet}\left(\mathrm{CH}_{3}\right) \\ {}+ \cdots{ - }\allowbreak \mathrm{CH}=\mathrm{CH}_{2}\end{gathered}
$$

省略号表示未反应链段，连接关系沿用结构图。反应中心及相关侧基完整展开，自由基和电荷显式保留。

<details><summary>技术记录</summary>



```json

{
  "event": "fa7cc52289ac70f73bdd0d7d9498a7e962526bcb151f0307917018ff7370d9ed",
  "rule": "radical.beta_scission",
  "edits": [
    {
      "atoms": [
        1,
        0
      ],
      "before": 1,
      "after": 2,
      "maps": [
        2,
        1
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
        11
      ]
    }
  ],
  "evidence": {
    "grade": "structural_template",
    "scope": "No polymer-specific transition state or rate is asserted."
  },
  "pending": [],
  "inventory": {
    "G|[C:3]([H:7])([H:8])[H:9]": 1,
    "C|716a8add7ca8bc0bf724d6cd6f76ba1650ac4ba5f52a54e8ee232ac831f68f52": 1,
    "C|cf447650475060232e8c163cd6b81f55336d2aa0e45ece1da1c437552cdcea1f": 1
  }
}

```

</details>