# pe_thermal_alkene

案例验收：通过

# PAGenT · 反应机理候选

## 任务条件

- **目标产物**：[#6]=[#6]

- **结构范围**：高分子局部结构

- **热反应**：允许

- **吸光上限**：0

- **离子过程**：不启用

- **显式试剂**：无额外试剂

- **重复结构**：[*:1]CC[*:2]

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
  "event": "1f0e23e4e2ece906ca182e83959d7ba9b68e32c3e52365200a4b336ae90d0fb3",
  "rule": "polymer.materialize_real_continuation",
  "edits": [],
  "evidence": {
    "grade": "input_topology",
    "scope": "Expand real structure and/or activate known support to test a local rule; no reaction asserted."
  },
  "pending": [],
  "inventory": {
    "C|7b3cd6e184126f81de8c4f0c74d059a94f9f451b1771fc4b45c9a389ae0a43c3": 1
  }
}

```

</details>

### 步骤 1 · 单键均裂

平均键能粗估：+348.0 kJ mol⁻¹；吸光次数：0

断开 C—C 键；生成两个单自由基链段。

$$
\begin{gathered}\cdots{ - }\allowbreak \mathrm{CH}_{2}{ - }\allowbreak \mathrm{CH}_{2}{ - }\cdots \\ \downarrow \\ \cdots{ - }\allowbreak \mathrm{CH}_{2}^{\bullet} \\ {}+ \cdots{ - }\allowbreak \mathrm{CH}_{2}^{\bullet}\end{gathered}
$$

省略号表示未反应链段，连接关系沿用结构图。反应中心及相关侧基完整展开，自由基和电荷显式保留。

<details><summary>技术记录</summary>



```json

{
  "event": "02c73905307110018274fd445d759875321f00fe3c1c12fee5fa2c501342646e",
  "rule": "radical.sigma_homolysis",
  "edits": [
    {
      "atoms": [
        0,
        1
      ],
      "before": 1,
      "after": 0,
      "maps": [
        1,
        2
      ]
    }
  ],
  "evidence": {
    "grade": "structural_template",
    "scope": "No polymer-specific transition state or rate is asserted."
  },
  "pending": [],
  "inventory": {
    "C|aedc06cdefa6a5f5dc6113bbce173ad6e7a3ee936746f87a31a8eac6d7f8887d": 1,
    "C|c6f361447bcc2d39d6781142bef18d57e2f7882eedbc55fa6564f3a87202acc0": 1
  }
}

```

</details>

### 表示展开

真实结构的表示展开，不计化学步骤或能量台阶。

<details><summary>技术记录</summary>



```json

{
  "event": "05bbf336082bdb9093136b0358283d1534c4533b58cea2521a95c5722e01b8db",
  "rule": "polymer.materialize_real_continuation",
  "edits": [],
  "evidence": {
    "grade": "input_topology",
    "scope": "Expand real structure and/or activate known support to test a local rule; no reaction asserted."
  },
  "pending": [],
  "inventory": {
    "C|c6f361447bcc2d39d6781142bef18d57e2f7882eedbc55fa6564f3a87202acc0": 1,
    "C|6216954d0bfd39cabe769a9dbbbaa2525ee71fe4f8869045032d4fb181ba392a": 1
  }
}

```

</details>

### 步骤 2 · radical disproportionation

平均键能粗估：-266.0 kJ mol⁻¹；吸光次数：0

断开 C—? 键；C—C 单键变为双键；形成 C—? 键。

$$
\begin{gathered}\cdots{ - }\allowbreak \mathrm{CH}_{2}{ - }\allowbreak \mathrm{CH}_{2}^{\bullet} \\ {}+ \cdots{ - }\allowbreak \mathrm{CH}_{2}^{\bullet} \\ \downarrow \\ \cdots{ - }\allowbreak \mathrm{CH}=\mathrm{CH}_{2} \\ {}+ \cdots{ - }\allowbreak \mathrm{CH}_{3}\end{gathered}
$$

省略号表示未反应链段，连接关系沿用结构图。反应中心及相关侧基完整展开，自由基和电荷显式保留。

<details><summary>技术记录</summary>



```json

{
  "event": "fc1437dccf10b5f317f83d3e3bac7d0cd1e6d9bb3647d1bee0fc325a82a99a74",
  "rule": "radical.radical_disproportionation",
  "edits": [
    {
      "atoms": [
        4,
        7
      ],
      "before": 1,
      "after": 0,
      "maps": [
        8,
        11
      ]
    },
    {
      "atoms": [
        0,
        4
      ],
      "before": 1,
      "after": 2,
      "maps": [
        1,
        8
      ]
    },
    {
      "atoms": [
        16,
        7
      ],
      "before": 0,
      "after": 1,
      "maps": [
        2,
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
    "C|1dd1452f8a8b46f330323dab13b9210505c2846cf25754ed896c7ebf0222bf25": 1,
    "C|5176bfc328925fc28253bdc3d2964b804538cce54facb0bdaca2840f4d70c683": 1
  }
}

```

</details>