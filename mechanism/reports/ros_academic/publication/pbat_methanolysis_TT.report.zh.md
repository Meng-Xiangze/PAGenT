# pbat_methanolysis_TT

案例验收：通过

# PAGenT · 反应机理候选

## 任务条件

- **目标产物**：[CX3](=[O])[O][CH3]

- **结构范围**：高分子局部结构

- **热反应**：不启用

- **吸光上限**：0

- **离子过程**：受限离子通道

- **显式试剂**：CO × 1 ; [OH3+] × 1 ; O × 1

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
  "event": "6513c58a86dce56f9c6f6a54f34b0c3b555623a485ac43d4d06f328a5795960e",
  "rule": "proton_transfer_hetero",
  "edits": [
    {
      "atoms": [
        45,
        47
      ],
      "before": 1.0,
      "after": 0,
      "maps": [
        50,
        52
      ]
    },
    {
      "atoms": [
        26,
        47
      ],
      "before": 0,
      "after": 1,
      "maps": [
        27,
        52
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
    "G|[H:43][O:44][C:45]([H:46])([H:47])[H:48]": 1,
    "G|[H:53][O:54][H:55]": 1,
    "C|793b22d798b735ea66f8f7e9fe99a41472d2ba2f9048780353f0c06f2c8f4ec8": 1,
    "G|[H:49][O:50][H:51]": 1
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
  "event": "6826358690cf7491a7f2fc927f9bd8e430564d870cc30be06adae3b1aa2cf435",
  "rule": "carbonyl_nucleophilic_addition",
  "edits": [
    {
      "atoms": [
        25,
        26
      ],
      "before": 2.0,
      "after": 1,
      "maps": [
        26,
        27
      ]
    },
    {
      "atoms": [
        25,
        46
      ],
      "before": 0,
      "after": 1,
      "maps": [
        26,
        44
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
    "G|[H:53][O:54][H:55]": 1,
    "G|[H:49][O:50][H:51]": 1,
    "C|18ad88973448cb7358df49841aff2e923c2878fd806ae5f38bd04d6d25b2d040": 1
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
  "event": "7052c20cfa0dafed02fa5d1a33acab0b02f2c6ebb90911a1e3039a5dce10f06e",
  "rule": "sp3_nucleophilic_substitution",
  "edits": [
    {
      "atoms": [
        44,
        43
      ],
      "before": 1.0,
      "after": 0,
      "maps": [
        45,
        44
      ]
    },
    {
      "atoms": [
        44,
        10
      ],
      "before": 0,
      "after": 1,
      "maps": [
        45,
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
    "G|[H:53][O:54][H:55]": 1,
    "G|[H:49][O:50][H:51]": 1,
    "C|5faf96f8a04afb1a571638daf04946a544d18db859c125b2202e8b9143983619": 1
  }
}

```

</details>

### 步骤 4 · E2 elimination

平均键能粗估：待定；吸光次数：0

断开 C—O 键；断开 C—? 键；C—C 单键变为双键；形成 O—? 键。

$$
\begin{gathered}\cdots{ - }\allowbreak \mathrm{CH}_{2}{ - }\allowbreak \mathrm{CH}_{2}{ - }\allowbreak \mathrm{O}^{+}\left(\mathrm{CH}_{3}\right){ - }\cdots \\ {}+ \mathrm{OH}_{2} \\ \downarrow \\ \cdots{ - }\allowbreak \mathrm{CH}=\mathrm{CH}_{2} \\ {}+ \cdots{ - }\allowbreak \mathrm{O}{ - }\allowbreak \mathrm{CH}_{3} \\ {}+ \mathrm{OH}_{3}^{+}\end{gathered}
$$

省略号表示未反应链段，连接关系沿用结构图。反应中心及相关侧基完整展开，自由基和电荷显式保留。

<details><summary>技术记录</summary>



```json

{
  "event": "ac5fdfeb971d5dd675ffdf35ec018715d6df9e6894c73f126a24cdf430f10fd2",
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
        52,
        2
      ],
      "before": 0,
      "after": 1,
      "maps": [
        50,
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
    "G|[H:53][O:54][H:55]": 1,
    "C|c1d98c87e00b9fb9d9c90574dec0b303e1f656b3ad1b0c9c781789eb662e7b6a": 1,
    "C|ff356c8864c95bb85927247e178ebbfe187bff86d6407f3734313da14d551748": 1,
    "G|[H:3][O+:50]([H:49])[H:51]": 1
  }
}

```

</details>