# pbat_methanolysis_AT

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
  "event": "9978f5f372a584cc1d1dbbad2bd36a809fc96f8371f52b3bb20ee021c4b3528f",
  "rule": "proton_transfer_hetero",
  "edits": [
    {
      "atoms": [
        47,
        49
      ],
      "before": 1.0,
      "after": 0,
      "maps": [
        52,
        54
      ]
    },
    {
      "atoms": [
        36,
        49
      ],
      "before": 0,
      "after": 1,
      "maps": [
        37,
        54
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
    "G|[H:45][O:46][C:47]([H:48])([H:49])[H:50]": 1,
    "G|[H:55][O:56][H:57]": 1,
    "C|769acec5072aeb2e476798f94e12e9461e998007b90a7ab5431d43236c98ee6b": 1,
    "G|[H:51][O:52][H:53]": 1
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
  "event": "1980b854bb341e587f55847bbc777e5b8fa138093cc4c20360ddf20724464db9",
  "rule": "carbonyl_nucleophilic_addition",
  "edits": [
    {
      "atoms": [
        30,
        36
      ],
      "before": 2.0,
      "after": 1,
      "maps": [
        31,
        37
      ]
    },
    {
      "atoms": [
        30,
        48
      ],
      "before": 0,
      "after": 1,
      "maps": [
        31,
        46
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
    "G|[H:55][O:56][H:57]": 1,
    "G|[H:51][O:52][H:53]": 1,
    "C|b8c6c1905debc2ee222b1b0af20d9994bc5383875d285f0ae27fe95cefacc826": 1
  }
}

```

</details>

### 步骤 3 · 亲核取代

平均键能粗估：待定；吸光次数：0

断开 C—O 键；形成 C—O 键。

$$
\begin{gathered}\cdots{ - }\allowbreak \mathrm{O}{ - }\allowbreak \mathrm{CH}_{2}{ - }\allowbreak \mathrm{CH}_{2}{ - }\allowbreak \mathrm{CH}_{2}{ - }\allowbreak \mathrm{CH}_{2}{ - }\allowbreak \mathrm{O}{ - }\allowbreak \mathrm{C}\left(\mathrm{OH}\right)\left(\mathrm{OH}^{+}{ - }\allowbreak \mathrm{CH}_{3}\right){ - }\cdots \\ \downarrow \\ \cdots{ - }\allowbreak \mathrm{O}^{+}\left(\mathrm{CH}_{3}\right){ - }\allowbreak \mathrm{CH}_{2}{ - }\allowbreak \mathrm{CH}_{2}{ - }\allowbreak \mathrm{CH}_{2}{ - }\allowbreak \mathrm{CH}_{2}{ - }\allowbreak \mathrm{O}{ - }\allowbreak \mathrm{C}\left(\mathrm{OH}\right)\left(\mathrm{OH}\right){ - }\cdots\end{gathered}
$$

省略号表示未反应链段，连接关系沿用结构图。反应中心及相关侧基完整展开，自由基和电荷显式保留。

<details><summary>技术记录</summary>



```json

{
  "event": "3ffcd8cd6a748f0309d37d8d18f9c5ebc742e1aecf363f5c3bfad1b093a83b7d",
  "rule": "sp3_nucleophilic_substitution",
  "edits": [
    {
      "atoms": [
        46,
        45
      ],
      "before": 1.0,
      "after": 0,
      "maps": [
        47,
        46
      ]
    },
    {
      "atoms": [
        46,
        0
      ],
      "before": 0,
      "after": 1,
      "maps": [
        47,
        1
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
    "G|[H:55][O:56][H:57]": 1,
    "G|[H:51][O:52][H:53]": 1,
    "C|e696ffb8948c7cde3a1a267f35809fba569f426d0b2bf5f4b9c64e8b50183122": 1
  }
}

```

</details>

### 步骤 4 · E2 消除

平均键能粗估：待定；吸光次数：0

断开 C—O 键；断开 C—? 键；C—C 单键变为双键；形成 O—? 键。

$$
\begin{gathered}\cdots{ - }\allowbreak \mathrm{O}^{+}\left(\mathrm{CH}_{3}\right){ - }\allowbreak \mathrm{CH}_{2}{ - }\allowbreak \mathrm{CH}_{2}{ - }\cdots \\ {}+ \mathrm{OH}_{2} \\ \downarrow \\ \cdots{ - }\allowbreak \mathrm{CH}=\mathrm{CH}_{2} \\ {}+ \cdots{ - }\allowbreak \mathrm{O}{ - }\allowbreak \mathrm{CH}_{3} \\ {}+ \mathrm{OH}_{3}^{+}\end{gathered}
$$

省略号表示未反应链段，连接关系沿用结构图。反应中心及相关侧基完整展开，自由基和电荷显式保留。

<details><summary>技术记录</summary>



```json

{
  "event": "7b80df18d5cf62246aa5768a535b82b4a72fb64151b5a0c757071a1527738958",
  "rule": "beta_elimination_e2",
  "edits": [
    {
      "atoms": [
        6,
        0
      ],
      "before": 1.0,
      "after": 0,
      "maps": [
        7,
        1
      ]
    },
    {
      "atoms": [
        7,
        1
      ],
      "before": 1.0,
      "after": 0,
      "maps": [
        8,
        2
      ]
    },
    {
      "atoms": [
        6,
        7
      ],
      "before": 1.0,
      "after": 2,
      "maps": [
        7,
        8
      ]
    },
    {
      "atoms": [
        54,
        1
      ],
      "before": 0,
      "after": 1,
      "maps": [
        52,
        2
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
    "G|[H:55][O:56][H:57]": 1,
    "C|65d9e3fe97ad67ec705cbfdd632fe51fa778df0dabf2773de804e1b69c08fc3f": 1,
    "C|8a6a11c7671d7d4c9ce69e59bc6bcdfe5f11d0cdcfb58935ba9b169354d6f9fa": 1,
    "G|[H:2][O+:52]([H:51])[H:53]": 1
  }
}

```

</details>