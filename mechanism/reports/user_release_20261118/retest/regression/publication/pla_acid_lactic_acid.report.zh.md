# pla_acid_lactic_acid

案例验收：通过

# PAGenT · 反应机理候选

## 任务条件

- **目标产物**：`[CX3](=[OX1])[O;+0;H1]`

- **结构范围**：高分子局部结构

- **热反应**：不启用

- **吸光上限**：0

- **离子过程**：受限离子通道

- **显式试剂**：`[OH3+] × 1 ; O × 3`

- **重复结构**：`[*:1]OC(C)C(=O)[*:2]`

- **搜索深度**：16

- **状态展开上限**：4000

- **本轮时间限制**：120 s

- **必经条件的位置**：位于目标生成依赖链上

- **无序必经结构**：无

- **有序必经结构**：无

停止原因：达到请求路径数

回放检查：通过

## 反应机理候选 1

### 步骤 1 · 质子转移

平均键能粗估：待定；吸光次数：0

断开 O—? 键；形成 O—? 键。

$$
\begin{gathered}\cdots{ - }\allowbreak \mathrm{C}\left(=\mathrm{O}\right){ - }\cdots \\ {}+ \mathrm{OH}_{3}^{+} \\ \downarrow \\ \cdots{ - }\allowbreak \mathrm{C}\left(=\mathrm{OH}^{+}\right){ - }\cdots \\ {}+ \mathrm{OH}_{2}\end{gathered}
$$

省略号表示未反应链段，连接关系沿用结构图。反应中心及相关侧基完整展开，自由基和电荷显式保留。

<details><summary>技术记录</summary>



```json

{
  "event": "dcff86664fc3cd751b4347642dc142672bdf44a4c2b9be32c485bfda083150aa",
  "rule": "proton_transfer_hetero",
  "edits": [
    {
      "atoms": [
        30,
        32
      ],
      "before": 1.0,
      "after": 0,
      "maps": [
        29,
        31
      ]
    },
    {
      "atoms": [
        22,
        32
      ],
      "before": 0,
      "after": 1,
      "maps": [
        23,
        31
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
    }
  ],
  "inventory": {
    "G|[H:32][O:33][H:34]": 1,
    "G|[H:35][O:36][H:37]": 1,
    "G|[H:38][O:39][H:40]": 1,
    "C|297e123271b71359e57ff88da78aaef6d1002718fabbfe64137c4934969ee011": 1,
    "G|[H:28][O:29][H:30]": 1
  }
}

```

</details>

### 步骤 2 · 亲核取代

平均键能粗估：待定；吸光次数：0

断开 O—C 键；O—C 单键变为双键；形成 C—O 键；C—O 双键变为单键。

$$
\begin{gathered}\cdots{ - }\allowbreak \mathrm{CH}\left(\mathrm{CH}_{3}\right){ - }\allowbreak \mathrm{O}{ - }\allowbreak \mathrm{C}\left(=\mathrm{OH}^{+}\right){ - }\cdots \\ {}+ \mathrm{OH}_{2} \\ \downarrow \\ \cdots{ - }\allowbreak \mathrm{C}\left(\mathrm{OH}\right)=\mathrm{O} \\ {}+ \cdots{ - }\allowbreak \mathrm{CH}\left(\mathrm{OH}_{2}^{+}\right){ - }\allowbreak \mathrm{CH}_{3}\end{gathered}
$$

省略号表示未反应链段，连接关系沿用结构图。反应中心及相关侧基完整展开，自由基和电荷显式保留。

<details><summary>技术记录</summary>



```json

{
  "event": "9c27e4f4640005af00be2eb7ad31021f9d7b7e7c6b05eb878812fad42b87c084",
  "rule": "sp3_nucleophilic_substitution",
  "edits": [
    {
      "atoms": [
        9,
        10
      ],
      "before": 1.0,
      "after": 0,
      "maps": [
        10,
        11
      ]
    },
    {
      "atoms": [
        9,
        21
      ],
      "before": 1.0,
      "after": 2.0,
      "maps": [
        10,
        22
      ]
    },
    {
      "atoms": [
        10,
        31
      ],
      "before": 0,
      "after": 1.0,
      "maps": [
        11,
        29
      ]
    },
    {
      "atoms": [
        21,
        22
      ],
      "before": 2.0,
      "after": 1.0,
      "maps": [
        22,
        23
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
    }
  ],
  "inventory": {
    "G|[H:32][O:33][H:34]": 1,
    "G|[H:35][O:36][H:37]": 1,
    "G|[H:38][O:39][H:40]": 1,
    "C|45da5c304a6139109cdf1784e9f76cb446fd753c3d5466f8dfd3ba90d29e9c34": 1,
    "C|d14bd5953de75444a379b5f4918fabaccaae09342e74dbb08fc51e1c4d81eb2f": 1
  }
}

```

</details>

### 步骤 3 · 质子转移

平均键能粗估：待定；吸光次数：0

断开 O—? 键；形成 O—? 键。

$$
\begin{gathered}\cdots{ - }\allowbreak \mathrm{OH}_{2}^{+} \\ {}+ \mathrm{OH}_{2} \\ \downarrow \\ \cdots{ - }\allowbreak \mathrm{OH} \\ {}+ \mathrm{OH}_{3}^{+}\end{gathered}
$$

省略号表示未反应链段，连接关系沿用结构图。反应中心及相关侧基完整展开，自由基和电荷显式保留。

<details><summary>技术记录</summary>



```json

{
  "event": "3e75968b353e1986604e504d0926e828f27728c8f65dab82f109f351509b84fd",
  "rule": "proton_transfer_hetero",
  "edits": [
    {
      "atoms": [
        18,
        17
      ],
      "before": 1.0,
      "after": 0,
      "maps": [
        29,
        28
      ]
    },
    {
      "atoms": [
        22,
        17
      ],
      "before": 0,
      "after": 1,
      "maps": [
        33,
        28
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
    }
  ],
  "inventory": {
    "G|[H:35][O:36][H:37]": 1,
    "G|[H:38][O:39][H:40]": 1,
    "C|45da5c304a6139109cdf1784e9f76cb446fd753c3d5466f8dfd3ba90d29e9c34": 1,
    "C|bd1980db266674260ac2757cf75e266c720f6fb14ff3e9ebb4ea49508e57a4bf": 1,
    "G|[H:28][O+:33]([H:32])[H:34]": 1
  }
}

```

</details>