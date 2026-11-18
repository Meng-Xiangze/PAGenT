# brominated_sidechain_methoxide

案例验收：通过

# PAGenT · 反应机理候选

## 任务条件

- **目标产物**：`[#6]-[OX2]-[#6]`

- **结构范围**：高分子局部结构

- **热反应**：允许

- **吸光上限**：0

- **离子过程**：受限离子通道

- **显式试剂**：`C[O-] × 1`

- **重复结构**：`[*:1]CC(CBr)[*:2]`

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
  "event": "0b9d41a049c497c9cee303a55b1c7272e6d04a56ac687c71f1efc4aee5394cb5",
  "rule": "polymer.materialize_real_continuation",
  "edits": [],
  "evidence": {
    "grade": "input_topology",
    "scope": "Expand real structure and/or activate known support to test a local rule; no reaction asserted."
  },
  "pending": [],
  "inventory": {
    "G|[H:10][C:11]([H:12])([H:13])[O-:14]": 1,
    "C|e958acf49cc95544fff549b134eb4540e4bdb21fa6a34a0cca27b3ee760b261b": 1
  }
}

```

</details>

### 步骤 1 · 亲核取代

平均键能粗估：待定；吸光次数：0

断开 C—Br 键；形成 C—O 键。

$$
\begin{gathered}\cdots{ - }\allowbreak \mathrm{CH}\left(\mathrm{CH}_{2}{ - }\allowbreak \mathrm{Br}\right){ - }\cdots \\ {}+ \mathrm{CH}_{3}{ - }\allowbreak \mathrm{O}^{-} \\ \downarrow \\ \cdots{ - }\allowbreak \mathrm{CH}\left(\mathrm{CH}_{2}{ - }\allowbreak \mathrm{O}{ - }\allowbreak \mathrm{CH}_{3}\right){ - }\cdots \\ {}+ \mathrm{Br}^{-}\end{gathered}
$$

省略号表示未反应链段，连接关系沿用结构图。反应中心及相关侧基完整展开，自由基和电荷显式保留。

<details><summary>技术记录</summary>



```json

{
  "event": "28a36cf82e839a2c233e8108fd9481f5f623068b3a10402d98ac3c6f5098efda",
  "rule": "sp3_nucleophilic_substitution",
  "edits": [
    {
      "atoms": [
        2,
        3
      ],
      "before": 1.0,
      "after": 0,
      "maps": [
        3,
        4
      ]
    },
    {
      "atoms": [
        2,
        33
      ],
      "before": 0,
      "after": 1,
      "maps": [
        3,
        14
      ]
    }
  ],
  "evidence": {
    "grade": "pending",
    "scope": "Geometry, surface, barrier and nonbonded environment are not established."
  },
  "pending": [
    {
      "reason": "ionic thermochemistry not parameterized"
    },
    {
      "reason": "ionic thermochemistry not parameterized"
    },
    {
      "reason": "uncancelled unknown real-bond terms: {'unparameterized:1:Br,C': -1}"
    }
  ],
  "inventory": {
    "C|09f5995e6ed4bf31835b935f728303ca0df3f4f575e21edcef504e54d0bcf03c": 1,
    "G|[Br-:4]": 1
  }
}

```

</details>