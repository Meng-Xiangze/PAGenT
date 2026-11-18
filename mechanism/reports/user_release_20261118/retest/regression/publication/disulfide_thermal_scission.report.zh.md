# disulfide_thermal_scission

案例验收：通过

# PAGenT · 反应机理候选

## 任务条件

- **目标产物**：`[S;D1;H0]`

- **结构范围**：高分子局部结构

- **热反应**：允许

- **吸光上限**：0

- **离子过程**：不启用

- **显式试剂**：无额外试剂

- **重复结构**：`[*:1]CSSC[*:2]`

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
  "event": "1bae93d21c2fed8c1c2bde11d34d36fecb567da9f2600c063e6bc9da6ea73bd2",
  "rule": "polymer.materialize_real_continuation",
  "edits": [],
  "evidence": {
    "grade": "input_topology",
    "scope": "Expand real structure and/or activate known support to test a local rule; no reaction asserted."
  },
  "pending": [],
  "inventory": {
    "C|e988057c51faa6066de0b583399224af285de439b8adeb1d7c38bfab96aa346d": 1
  }
}

```

</details>

### 表示展开

真实结构的表示展开，不计化学步骤或能量台阶。

<details><summary>技术记录</summary>



```json

{
  "event": "4c26a4829e87aa0d47cbef14b5df9c8e4202b669e33df76d997bf675c8f767f3",
  "rule": "polymer.activate_materialized_region",
  "edits": [],
  "evidence": {
    "grade": "input_topology",
    "scope": "Expand real structure and/or activate known support to test a local rule; no reaction asserted."
  },
  "pending": [],
  "inventory": {
    "C|509aed6b3ce3f228be4f67255d8323df2d8f3c29ab5088b0ba862bb52d518a24": 1
  }
}

```

</details>

### 表示展开

真实结构的表示展开，不计化学步骤或能量台阶。

<details><summary>技术记录</summary>



```json

{
  "event": "a0385329ae6043777379d7636a0821ae53af8cceb8cc9dbd82cd68bc931496c9",
  "rule": "polymer.materialize_real_continuation",
  "edits": [],
  "evidence": {
    "grade": "input_topology",
    "scope": "Expand real structure and/or activate known support to test a local rule; no reaction asserted."
  },
  "pending": [],
  "inventory": {
    "C|fc7dae118d039b1e3f693ea23bdd697335522f971544a5e211d9151b4a1d0142": 1
  }
}

```

</details>

### 步骤 1 · 单键均裂

平均键能粗估：待定；吸光次数：0

断开 S—S 键；生成两个单自由基链段。

$$
\begin{gathered}\cdots{ - }\allowbreak \mathrm{S}{ - }\allowbreak \mathrm{S}{ - }\cdots \\ \downarrow \\ \cdots{ - }\allowbreak \mathrm{S}^{\bullet} \\ {}+ \cdots{ - }\allowbreak \mathrm{S}^{\bullet}\end{gathered}
$$

省略号表示未反应链段，连接关系沿用结构图。反应中心及相关侧基完整展开，自由基和电荷显式保留。

<details><summary>技术记录</summary>



```json

{
  "event": "56ad842240abe21ffb4b1c756f72fa2c5af2d8a0c534d5f966523d3a4fa949a3",
  "rule": "radical.sigma_homolysis",
  "edits": [
    {
      "atoms": [
        9,
        10
      ],
      "before": 1,
      "after": 0,
      "maps": [
        10,
        11
      ]
    }
  ],
  "evidence": {
    "grade": "structural_template",
    "scope": "No polymer-specific transition state or rate is asserted."
  },
  "pending": [
    {
      "reason": "uncancelled unknown real-bond terms: {'unparameterized:1:S,S': -1}"
    }
  ],
  "inventory": {
    "C|6f6e49ec2f7fe557aaf949cf621aaa8d9c2864b2018df3f80b975ddbd37ef019": 1,
    "C|735dd71facca7e7cd5959edf8f42a9644c5fdf6a7cf1433135f6c4b8e98b1af8": 1
  }
}

```

</details>