# pvc_thermal_hcl

案例验收：通过

# PAGenT · 反应机理候选

## 任务条件

- **目标产物**：Cl

- **结构范围**：游离分子

- **热反应**：允许

- **吸光上限**：0

- **离子过程**：不启用

- **显式试剂**：无额外试剂

- **重复结构**：[*:1]CC(Cl)[*:2]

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
  "event": "5a12843d0efc09a09316119d2e9cbd9e49c8abcaa8f142478c490a3e3ebf45ce",
  "rule": "polymer.materialize_real_continuation",
  "edits": [],
  "evidence": {
    "grade": "input_topology",
    "scope": "Expand real structure and/or activate known support to test a local rule; no reaction asserted."
  },
  "pending": [],
  "inventory": {
    "C|90deccada41496013ce623a85efd3987079ccd22eef3fe8ca5300e2d579c4a42": 1
  }
}

```

</details>

### 步骤 1 · neutral beta-HCl elimination

平均键能粗估：+55.0 kJ mol⁻¹；吸光次数：0

C—C 单键变为双键；断开 C—? 键；断开 C—Cl 键；形成 Cl—? 键。

$$
\begin{gathered}\cdots{ - }\allowbreak \mathrm{CH}_{2}{ - }\allowbreak \mathrm{CH}\left(\mathrm{Cl}\right){ - }\cdots \\ \downarrow \\ \cdots{ - }\allowbreak \mathrm{CH}=\mathrm{CH}{ - }\cdots \\ {}+ \mathrm{ClH}\end{gathered}
$$

省略号表示未反应链段，连接关系沿用结构图。反应中心及相关侧基完整展开，自由基和电荷显式保留。

<details><summary>技术记录</summary>



```json

{
  "event": "87a176ce8824a10ff64fcde9d9de9c8c31c08b574453d8829c905573a9759ea6",
  "rule": "concerted.neutral_beta-HCl_elimination",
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
        3
      ],
      "before": 1,
      "after": 0,
      "maps": [
        1,
        4
      ]
    },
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
    },
    {
      "atoms": [
        2,
        3
      ],
      "before": 0,
      "after": 1,
      "maps": [
        3,
        4
      ]
    }
  ],
  "evidence": {
    "grade": "pending",
    "scope": "Graph template only; same formal net change may proceed via other surfaces or a stepwise mechanism."
  },
  "pending": [],
  "inventory": {
    "C|a25cdb842f055c41edab45832bad54fff39342d3f2027ac6d910cbc1c0609db1": 1,
    "G|[Cl:3][H:4]": 1
  }
}

```

</details>