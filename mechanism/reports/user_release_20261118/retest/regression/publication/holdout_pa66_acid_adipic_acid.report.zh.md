# holdout_pa66_acid_adipic_acid

案例验收：通过

# PAGenT · 反应机理候选

## 任务条件

- **目标产物**：`[CX3](=[OX1])[O;+0;H1]`

- **结构范围**：高分子局部结构

- **热反应**：允许

- **吸光上限**：0

- **离子过程**：受限离子通道

- **显式试剂**：`[OH3+] × 1 ; O × 3`

- **重复结构**：`[*:1]NCCCCCCNC(=O)CCCCC(=O)[*:2]`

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
  "event": "99e7b28742bf8dc352122dbd0d3122116b40bb06e8b62c9459ba0a1c90441c7d",
  "rule": "proton_transfer_hetero",
  "edits": [
    {
      "atoms": [
        41,
        42
      ],
      "before": 1.0,
      "after": 0,
      "maps": [
        40,
        41
      ]
    },
    {
      "atoms": [
        1,
        42
      ],
      "before": 0,
      "after": 1,
      "maps": [
        2,
        41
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
      "reason": "uncancelled unknown real-bond terms: {'unparameterized:1:H,N': -2, 'unparameterized:1:C,N': -3}"
    }
  ],
  "inventory": {
    "G|[H:43][O:44][H:45]": 1,
    "G|[H:46][O:47][H:48]": 1,
    "G|[H:49][O:50][H:51]": 1,
    "C|9a21eb7029b34770581beeda968967cfe172bda5cd581f8a5b3fd871094d9a96": 1,
    "G|[H:39][O:40][H:42]": 1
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
  "event": "dae752fe9229bd7b4d6739d2a4c7b0df15a0ac45ff8aa76adb79755a61287c4e",
  "rule": "carbonyl_nucleophilic_addition",
  "edits": [
    {
      "atoms": [
        37,
        1
      ],
      "before": 2.0,
      "after": 1,
      "maps": [
        38,
        2
      ]
    },
    {
      "atoms": [
        37,
        42
      ],
      "before": 0,
      "after": 1,
      "maps": [
        38,
        40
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
    "G|[H:43][O:44][H:45]": 1,
    "G|[H:46][O:47][H:48]": 1,
    "G|[H:49][O:50][H:51]": 1,
    "C|46a1df7ca7ce1d051d68e4f8446c1b42a18956af97eda8ac15c8bd3d4bf4d51c": 1
  }
}

```

</details>

### 步骤 3 · 质子转移

平均键能粗估：待定；吸光次数：0

断开 O—? 键；形成 N—? 键。

$$
\begin{gathered}\cdots{ - }\allowbreak \mathrm{NH}{ - }\allowbreak \mathrm{C}\left(\mathrm{OH}\right)\left(\mathrm{OH}_{2}^{+}\right){ - }\cdots \\ \downarrow \\ \cdots{ - }\allowbreak \mathrm{NH}_{2}^{+}{ - }\allowbreak \mathrm{C}\left(\mathrm{OH}\right)\left(\mathrm{OH}\right){ - }\cdots\end{gathered}
$$

省略号表示未反应链段，连接关系沿用结构图。反应中心及相关侧基完整展开，自由基和电荷显式保留。

<details><summary>技术记录</summary>



```json

{
  "event": "53c60b958870195fd25219cb2b32bbf3abd238e47ff4bdb744026ea628db4677",
  "rule": "proton_transfer_hetero",
  "edits": [
    {
      "atoms": [
        39,
        38
      ],
      "before": 1.0,
      "after": 0,
      "maps": [
        40,
        39
      ]
    },
    {
      "atoms": [
        36,
        38
      ],
      "before": 0,
      "after": 1,
      "maps": [
        37,
        39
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
    "G|[H:43][O:44][H:45]": 1,
    "G|[H:46][O:47][H:48]": 1,
    "G|[H:49][O:50][H:51]": 1,
    "C|9cbc478b827b275b80b95a895e5ba913d35953f62982c01260dcdb57188249e1": 1
  }
}

```

</details>

### 步骤 4 · 四面体中间体消除

平均键能粗估：待定；吸光次数：0

C—O 单键变为双键；断开 C—N 键。

$$
\begin{gathered}\cdots{ - }\allowbreak \mathrm{NH}_{2}^{+}{ - }\allowbreak \mathrm{C}\left(\mathrm{OH}\right)\left(\mathrm{OH}\right){ - }\cdots \\ \downarrow \\ \cdots{ - }\allowbreak \mathrm{NH}_{2} \\ {}+ \cdots{ - }\allowbreak \mathrm{C}\left(=\mathrm{OH}^{+}\right){ - }\allowbreak \mathrm{OH}\end{gathered}
$$

省略号表示未反应链段，连接关系沿用结构图。反应中心及相关侧基完整展开，自由基和电荷显式保留。

<details><summary>技术记录</summary>



```json

{
  "event": "a7cdbdcae31bd148255e166ee8bc7332c9ef28dc9e1bb625198832e48480fedf",
  "rule": "tetrahedral_carbonyl_elimination",
  "edits": [
    {
      "atoms": [
        37,
        39
      ],
      "before": 1.0,
      "after": 2,
      "maps": [
        38,
        40
      ]
    },
    {
      "atoms": [
        37,
        36
      ],
      "before": 1.0,
      "after": 0,
      "maps": [
        38,
        37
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
      "reason": "uncancelled unknown real-bond terms: {'unparameterized:1:H,N': 3, 'unparameterized:1:C,N': 2}"
    }
  ],
  "inventory": {
    "G|[H:43][O:44][H:45]": 1,
    "G|[H:46][O:47][H:48]": 1,
    "G|[H:49][O:50][H:51]": 1,
    "C|2278681b75fd0f55a2fb6378fb27283436b25bc818f57dc1b9644a1ad9ab2711": 1,
    "C|5925cd70b23f3a3d30d7eaa29ff914b673e43bcbc660c18acf6a16e705dd7e51": 1
  }
}

```

</details>

### 步骤 5 · 质子转移

平均键能粗估：待定；吸光次数：0

形成 N—? 键；O—C 单键变为双键；断开 O—? 键；C—O 双键变为单键。

$$
\begin{gathered}\cdots{ - }\allowbreak \mathrm{NH}_{2} \\ {}+ \cdots{ - }\allowbreak \mathrm{C}\left(=\mathrm{OH}^{+}\right){ - }\allowbreak \mathrm{OH} \\ \downarrow \\ \cdots{ - }\allowbreak \mathrm{NH}_{3}^{+} \\ {}+ \cdots{ - }\allowbreak \mathrm{C}\left(\mathrm{OH}\right)=\mathrm{O}\end{gathered}
$$

省略号表示未反应链段，连接关系沿用结构图。反应中心及相关侧基完整展开，自由基和电荷显式保留。

<details><summary>技术记录</summary>



```json

{
  "event": "2280442ca2d2ca6ea984d47047f8ec2a42d612c915e5f6d89ddfb3b1dd52ff92",
  "rule": "proton_transfer_hetero",
  "edits": [
    {
      "atoms": [
        21,
        41
      ],
      "before": 0,
      "after": 1.0,
      "maps": [
        37,
        41
      ]
    },
    {
      "atoms": [
        24,
        39
      ],
      "before": 1.0,
      "after": 2.0,
      "maps": [
        2,
        38
      ]
    },
    {
      "atoms": [
        24,
        41
      ],
      "before": 1.0,
      "after": 0,
      "maps": [
        2,
        41
      ]
    },
    {
      "atoms": [
        39,
        40
      ],
      "before": 2.0,
      "after": 1.0,
      "maps": [
        38,
        40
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
      "reason": "uncancelled unknown real-bond terms: {'unparameterized:1:H,N': -3, 'unparameterized:1:C,N': -2}"
    }
  ],
  "inventory": {
    "G|[H:43][O:44][H:45]": 1,
    "G|[H:46][O:47][H:48]": 1,
    "G|[H:49][O:50][H:51]": 1,
    "C|12419430dbd38ea11ea44cd91685892a3250dddfe4eeb310d9211f299826bc99": 1,
    "C|e60297fac39ff26bb4c672723e0f6d7e76fd50f3be1749483a7bb0b8b3311fba": 1
  }
}

```

</details>