# pbat_methanolysis_AA

案例验收：通过

# PAGenT · 反应机理候选

## 任务条件

- **目标产物**：`[CX3](=[O])[O][CH3]`

- **结构范围**：高分子局部结构

- **热反应**：不启用

- **吸光上限**：0

- **离子过程**：受限离子通道

- **显式试剂**：`CO × 1 ; [OH3+] × 1 ; O × 1`

- **重复结构**：真实续链上下文，见结构数据

- **搜索深度**：12

- **状态展开上限**：100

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
  "event": "9bf494450620d09ca0998dcee4a5bbc42affff271b4ac3a6ab849b400d05956a",
  "rule": "proton_transfer_hetero",
  "edits": [
    {
      "atoms": [
        49,
        51
      ],
      "before": 1.0,
      "after": 0,
      "maps": [
        54,
        56
      ]
    },
    {
      "atoms": [
        28,
        51
      ],
      "before": 0,
      "after": 1,
      "maps": [
        29,
        56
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
    "G|[H:47][O:48][C:49]([H:50])([H:51])[H:52]": 1,
    "G|[H:57][O:58][H:59]": 1,
    "C|4cf94eb70b3fb3941f8ce922d413213c0e972111baf2045c2fa556ac76dea5b1": 1,
    "G|[H:53][O:54][H:55]": 1
  }
}

```

</details>

### 步骤 2 · 亲核加成羰基

平均键能粗估：待定；吸光次数：0

C—O 双键变为单键；形成 C—O 键。

$$
\begin{gathered}\cdots{ - }\allowbreak \mathrm{C}\left(=\mathrm{OH}^{+}\right){ - }\cdots \\ {}+ \mathrm{OH}{ - }\allowbreak \mathrm{CH}_{3} \\ \downarrow \\ \cdots{ - }\allowbreak \mathrm{C}\left(\mathrm{OH}\right)\left(\mathrm{OH}^{+}{ - }\allowbreak \mathrm{CH}_{3}\right){ - }\cdots\end{gathered}
$$

省略号表示未反应链段，连接关系沿用结构图。反应中心及相关侧基完整展开，自由基和电荷显式保留。

<details><summary>技术记录</summary>



```json

{
  "event": "da3db3f566a9557b6512b48e483526eed6e56538a7d5aacea91730807260679a",
  "rule": "carbonyl_nucleophilic_addition",
  "edits": [
    {
      "atoms": [
        27,
        28
      ],
      "before": 2.0,
      "after": 1,
      "maps": [
        28,
        29
      ]
    },
    {
      "atoms": [
        27,
        50
      ],
      "before": 0,
      "after": 1,
      "maps": [
        28,
        48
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
    "G|[H:57][O:58][H:59]": 1,
    "G|[H:53][O:54][H:55]": 1,
    "C|4898d685b73ad5d9dd0bb1090866a1073277a252822a4be9ea2d09cf5bed5cd4": 1
  }
}

```

</details>

### 步骤 3 · 亲核取代

平均键能粗估：待定；吸光次数：0

断开 C—O 键；形成 C—O 键。

$$
\begin{gathered}\cdots{ - }\allowbreak \mathrm{C}\left(\mathrm{OH}\right)\left(\mathrm{OH}^{+}{ - }\allowbreak \mathrm{CH}_{3}\right){ - }\allowbreak \mathrm{O}{ - }\allowbreak \mathrm{CH}_{2}{ - }\allowbreak \mathrm{CH}_{2}{ - }\allowbreak \mathrm{CH}_{2}{ - }\allowbreak \mathrm{CH}_{2}{ - }\allowbreak \mathrm{O}{ - }\cdots \\ \downarrow \\ \cdots{ - }\allowbreak \mathrm{C}\left(\mathrm{OH}\right)\left(\mathrm{OH}\right){ - }\allowbreak \mathrm{O}{ - }\allowbreak \mathrm{CH}_{2}{ - }\allowbreak \mathrm{CH}_{2}{ - }\allowbreak \mathrm{CH}_{2}{ - }\allowbreak \mathrm{CH}_{2}{ - }\allowbreak \mathrm{O}^{+}\left(\mathrm{CH}_{3}\right){ - }\cdots\end{gathered}
$$

省略号表示未反应链段，连接关系沿用结构图。反应中心及相关侧基完整展开，自由基和电荷显式保留。

<details><summary>技术记录</summary>



```json

{
  "event": "e73f972198ede1a5767d3eb5f371ef15c332ea1381328470e8d7468259130ae9",
  "rule": "sp3_nucleophilic_substitution",
  "edits": [
    {
      "atoms": [
        48,
        47
      ],
      "before": 1.0,
      "after": 0,
      "maps": [
        49,
        48
      ]
    },
    {
      "atoms": [
        48,
        10
      ],
      "before": 0,
      "after": 1,
      "maps": [
        49,
        11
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
    "G|[H:57][O:58][H:59]": 1,
    "G|[H:53][O:54][H:55]": 1,
    "C|ebe09ad89ec5b46fd41443c3926bc71976643db88f66546805bdf16b53513286": 1
  }
}

```

</details>

### 步骤 4 · E2 消除

平均键能粗估：待定；吸光次数：0

断开 C—O 键；断开 C—? 键；C—C 单键变为双键；形成 O—? 键。

$$
\begin{gathered}\cdots{ - }\allowbreak \mathrm{CH}_{2}{ - }\allowbreak \mathrm{CH}_{2}{ - }\allowbreak \mathrm{O}^{+}\left(\mathrm{CH}_{3}\right){ - }\cdots \\ {}+ \mathrm{OH}_{2} \\ \downarrow \\ \cdots{ - }\allowbreak \mathrm{CH}=\mathrm{CH}_{2} \\ {}+ \cdots{ - }\allowbreak \mathrm{O}{ - }\allowbreak \mathrm{CH}_{3} \\ {}+ \mathrm{OH}_{3}^{+}\end{gathered}
$$

省略号表示未反应链段，连接关系沿用结构图。反应中心及相关侧基完整展开，自由基和电荷显式保留。

<details><summary>技术记录</summary>



```json

{
  "event": "353bcddb58f635108cd6621702e5ba78139a405ffd4b743b0beb419e576ffd64",
  "rule": "beta_elimination_e2",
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
        8,
        2
      ],
      "before": 1.0,
      "after": 0,
      "maps": [
        9,
        3
      ]
    },
    {
      "atoms": [
        9,
        8
      ],
      "before": 1.0,
      "after": 2,
      "maps": [
        10,
        9
      ]
    },
    {
      "atoms": [
        56,
        2
      ],
      "before": 0,
      "after": 1,
      "maps": [
        54,
        3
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
    "G|[H:57][O:58][H:59]": 1,
    "C|9455e5cfcfbe95b926e99da9f78636f8034983ba46ff5448fe09486a56b382de": 1,
    "C|d58a49df46e39b33347e4fd60d4c4b5b3789df2dd558ef69f702f19a4cf519e1": 1,
    "G|[H:3][O+:54]([H:53])[H:55]": 1
  }
}

```

</details>