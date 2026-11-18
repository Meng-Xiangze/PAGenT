# pu_acid_carbamic_fragment

案例验收：通过

# PAGenT · 反应机理候选

## 任务条件

- **目标产物**：`[O;+0;H1]-[CX4;H2]`

- **结构范围**：高分子局部结构

- **热反应**：不启用

- **吸光上限**：0

- **离子过程**：受限离子通道

- **显式试剂**：`[OH3+] × 1 ; O × 2`

- **重复结构**：`[*:1]OCCCCOC(=O)NCCNC(=O)[*:2]`

- **搜索深度**：14

- **状态展开上限**：3500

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
  "event": "019fae24e5a4ab950b60aebaaae78e1e5e3b7a0923b185d958ec665872fd3379",
  "rule": "proton_transfer_hetero",
  "edits": [
    {
      "atoms": [
        31,
        33
      ],
      "before": 1.0,
      "after": 0,
      "maps": [
        30,
        32
      ]
    },
    {
      "atoms": [
        26,
        33
      ],
      "before": 0,
      "after": 1,
      "maps": [
        27,
        32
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
      "reason": "uncancelled unknown real-bond terms: {'unparameterized:1:C,N': -4, 'unparameterized:1:H,N': -2}"
    }
  ],
  "inventory": {
    "G|[H:33][O:34][H:35]": 1,
    "G|[H:36][O:37][H:38]": 1,
    "C|6198209c05faea56c4e47abdc05c26410adca027a62cedb4285e9a498bb1da75": 1,
    "G|[H:29][O:30][H:31]": 1
  }
}

```

</details>

### 步骤 2 · 亲核加成羰基

平均键能粗估：待定；吸光次数：0

C—O 双键变为单键；形成 C—O 键。

$$
\begin{gathered}\cdots{ - }\allowbreak \mathrm{C}\left(=\mathrm{OH}^{+}\right){ - }\cdots \\ {}+ \mathrm{OH}_{2} \\ \downarrow \\ \cdots{ - }\allowbreak \mathrm{C}\left(\mathrm{OH}\right)\left(\mathrm{OH}_{2}^{+}\right){ - }\cdots\end{gathered}
$$

省略号表示未反应链段，连接关系沿用结构图。反应中心及相关侧基完整展开，自由基和电荷显式保留。

<details><summary>技术记录</summary>



```json

{
  "event": "8d4ba3ceeb55d0b4894ba769183e3d6a9c7b3d8323f17bc7febca242bbc25db3",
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
        32
      ],
      "before": 0,
      "after": 1,
      "maps": [
        26,
        30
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
    "G|[H:33][O:34][H:35]": 1,
    "G|[H:36][O:37][H:38]": 1,
    "C|30d00dba186510415709a86209a73ce02b31ef8e299250c3bebaad765b6c24df": 1
  }
}

```

</details>

### 步骤 3 · 质子转移

平均键能粗估：待定；吸光次数：0

断开 O—? 键；形成 O—? 键。

$$
\begin{gathered}\cdots{ - }\allowbreak \mathrm{O}{ - }\allowbreak \mathrm{C}\left(\mathrm{OH}\right)\left(\mathrm{OH}_{2}^{+}\right){ - }\cdots \\ \downarrow \\ \cdots{ - }\allowbreak \mathrm{OH}^{+}{ - }\allowbreak \mathrm{C}\left(\mathrm{OH}\right)\left(\mathrm{OH}\right){ - }\cdots\end{gathered}
$$

省略号表示未反应链段，连接关系沿用结构图。反应中心及相关侧基完整展开，自由基和电荷显式保留。

<details><summary>技术记录</summary>



```json

{
  "event": "e40abdabd570ed727cc84d78f3d3b4ec32759326f0d5f563e1ac0c983c75f755",
  "rule": "proton_transfer_hetero",
  "edits": [
    {
      "atoms": [
        29,
        30
      ],
      "before": 1.0,
      "after": 0,
      "maps": [
        30,
        31
      ]
    },
    {
      "atoms": [
        24,
        30
      ],
      "before": 0,
      "after": 1,
      "maps": [
        25,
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
    "G|[H:33][O:34][H:35]": 1,
    "G|[H:36][O:37][H:38]": 1,
    "C|4a9c0e644d268f6e1bd9effbc0b2a25f32e5293f2607dc42de19fc7cc4f72e8f": 1
  }
}

```

</details>

### 步骤 4 · 四面体中间体消除

平均键能粗估：待定；吸光次数：0

C—O 单键变为双键；断开 C—O 键。

$$
\begin{gathered}\cdots{ - }\allowbreak \mathrm{OH}^{+}{ - }\allowbreak \mathrm{C}\left(\mathrm{OH}\right)\left(\mathrm{OH}\right){ - }\cdots \\ \downarrow \\ \cdots{ - }\allowbreak \mathrm{C}\left(=\mathrm{OH}^{+}\right){ - }\allowbreak \mathrm{OH} \\ {}+ \cdots{ - }\allowbreak \mathrm{OH}\end{gathered}
$$

省略号表示未反应链段，连接关系沿用结构图。反应中心及相关侧基完整展开，自由基和电荷显式保留。

<details><summary>技术记录</summary>



```json

{
  "event": "8b18ef78ca111c360b71d154a985c8c51fb98a5678054a951676f415edcf5ffa",
  "rule": "tetrahedral_carbonyl_elimination",
  "edits": [
    {
      "atoms": [
        25,
        29
      ],
      "before": 1.0,
      "after": 2,
      "maps": [
        26,
        30
      ]
    },
    {
      "atoms": [
        25,
        24
      ],
      "before": 1.0,
      "after": 0,
      "maps": [
        26,
        25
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
    "G|[H:33][O:34][H:35]": 1,
    "G|[H:36][O:37][H:38]": 1,
    "C|3313204b1a8c6dcd79ed31065c0e47f5263f375358af9d54d589f79e8cc07f99": 1,
    "C|6fd8700e3c5276985bdb35519d406df53fb8309b14f61da855565d838d6feb5e": 1
  }
}

```

</details>

### 步骤 5 · 质子转移

平均键能粗估：待定；吸光次数：0

C—O 单键变为双键；C—O 双键变为单键；断开 O—? 键；形成 ?—O 键。

$$
\begin{gathered}\cdots{ - }\allowbreak \mathrm{C}\left(=\mathrm{OH}^{+}\right){ - }\allowbreak \mathrm{OH} \\ {}+ \mathrm{OH}_{2} \\ \downarrow \\ \cdots{ - }\allowbreak \mathrm{C}\left(\mathrm{OH}\right)=\mathrm{O} \\ {}+ \mathrm{OH}_{3}^{+}\end{gathered}
$$

省略号表示未反应链段，连接关系沿用结构图。反应中心及相关侧基完整展开，自由基和电荷显式保留。

<details><summary>技术记录</summary>



```json

{
  "event": "e2ba2b828f106a3bf6266081781de4d776245ffa27f2513dddb008114fe61976",
  "rule": "proton_transfer_hetero",
  "edits": [
    {
      "atoms": [
        11,
        12
      ],
      "before": 1.0,
      "after": 2.0,
      "maps": [
        26,
        27
      ]
    },
    {
      "atoms": [
        11,
        15
      ],
      "before": 2.0,
      "after": 1.0,
      "maps": [
        26,
        30
      ]
    },
    {
      "atoms": [
        12,
        16
      ],
      "before": 1.0,
      "after": 0,
      "maps": [
        27,
        32
      ]
    },
    {
      "atoms": [
        16,
        19
      ],
      "before": 0,
      "after": 1.0,
      "maps": [
        32,
        34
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
      "reason": "uncancelled unknown real-bond terms: {'unparameterized:1:C,N': 4, 'unparameterized:1:H,N': 2}"
    }
  ],
  "inventory": {
    "G|[H:36][O:37][H:38]": 1,
    "C|6fd8700e3c5276985bdb35519d406df53fb8309b14f61da855565d838d6feb5e": 1,
    "C|21d7a0a1f0ceee89d8ae1de638e02f21452fc3f42222f09d382d541d970731ca": 1,
    "G|[H:32][O+:34]([H:33])[H:35]": 1
  }
}

```

</details>