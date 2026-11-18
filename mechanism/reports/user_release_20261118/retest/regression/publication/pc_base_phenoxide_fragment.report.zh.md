# pc_base_phenoxide_fragment

案例验收：通过

# PAGenT · 反应机理候选

## 任务条件

- **目标产物**：`[O+0H1X2,O-1X1]-[c]`

- **结构范围**：高分子局部结构

- **热反应**：不启用

- **吸光上限**：0

- **离子过程**：受限离子通道

- **显式试剂**：`[OH-] × 1 ; O × 1`

- **重复结构**：`[*:1]Oc1ccc(C(C)(C)c2ccc(OC(=O)[*:2])cc2)cc1`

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
  "event": "7b5287be1243ed57bce50a9a4fdca0ad3c987cebc3cabdf69bd96904dd7f1701",
  "rule": "polymer.materialize_real_continuation",
  "edits": [],
  "evidence": {
    "grade": "input_topology",
    "scope": "Expand real structure and/or activate known support to test a local rule; no reaction asserted."
  },
  "pending": [],
  "inventory": {
    "G|[H:34][O-:35]": 1,
    "G|[H:36][O:37][H:38]": 1,
    "C|ae155d2007a70577062494adfdd16b59b26e6c0765b2f9d90856507d57a77ab7": 1
  }
}

```

</details>

### 步骤 1 · 亲核加成羰基

平均键能粗估：待定；吸光次数：0

C—O 双键变为单键；形成 C—O 键。

$$
\begin{gathered}\cdots{ - }\allowbreak \mathrm{C}\left(=\mathrm{O}\right){ - }\cdots \\ {}+ \mathrm{OH}^{-} \\ \downarrow \\ \cdots{ - }\allowbreak \mathrm{C}\left(\mathrm{O}^{-}\right)\left(\mathrm{OH}\right){ - }\cdots\end{gathered}
$$

省略号表示未反应链段，连接关系沿用结构图。反应中心及相关侧基完整展开，自由基和电荷显式保留。

<details><summary>技术记录</summary>



```json

{
  "event": "7eb236fbfb2855dcd94dbac4193715cec2f54678efb41b16a2e3337ee6a0582f",
  "rule": "carbonyl_nucleophilic_addition",
  "edits": [
    {
      "atoms": [
        5,
        6
      ],
      "before": 2.0,
      "after": 1,
      "maps": [
        6,
        7
      ]
    },
    {
      "atoms": [
        5,
        69
      ],
      "before": 0,
      "after": 1,
      "maps": [
        6,
        35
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
    "G|[H:36][O:37][H:38]": 1,
    "C|f6f55f1a9e925e753f5ea2b894d01b9d1a7366e9edd41ff5bb92bc8e6d3f299f": 1
  }
}

```

</details>

### 步骤 2 · 四面体中间体消除

平均键能粗估：待定；吸光次数：0

C—O 单键变为双键；断开 C—O 键。

$$
\begin{gathered}\cdots{ - }\allowbreak \mathrm{O}{ - }\allowbreak \mathrm{C}\left(\mathrm{O}^{-}\right)\left(\mathrm{OH}\right){ - }\cdots \\ \downarrow \\ \cdots{ - }\allowbreak \mathrm{O}^{-} \\ {}+ \cdots{ - }\allowbreak \mathrm{C}\left(\mathrm{OH}\right)=\mathrm{O}\end{gathered}
$$

省略号表示未反应链段，连接关系沿用结构图。反应中心及相关侧基完整展开，自由基和电荷显式保留。

<details><summary>技术记录</summary>



```json

{
  "event": "780fc173aec24f1d6401116e9be9fea04e226e264c889cad6de25a539ab60014",
  "rule": "tetrahedral_carbonyl_elimination",
  "edits": [
    {
      "atoms": [
        5,
        6
      ],
      "before": 1.0,
      "after": 2,
      "maps": [
        6,
        7
      ]
    },
    {
      "atoms": [
        5,
        4
      ],
      "before": 1.0,
      "after": 0,
      "maps": [
        6,
        5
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
    "G|[H:36][O:37][H:38]": 1,
    "C|50f3651e3e7296f1ba0e69754f2609e08268f939a15d78b89803000324f87a91": 1,
    "C|d6983f307ced6a73d19b2940f165a82cf5eac71c33f9779cbd17cbb908b3de21": 1
  }
}

```

</details>

### 步骤 3 · 质子转移

平均键能粗估：待定；吸光次数：0

断开 O—? 键；形成 O—? 键。

$$
\begin{gathered}\cdots{ - }\allowbreak \mathrm{O}^{-} \\ {}+ \cdots{ - }\allowbreak \mathrm{OH} \\ \downarrow \\ \cdots{ - }\allowbreak \mathrm{OH} \\ {}+ \cdots{ - }\allowbreak \mathrm{O}^{-}\end{gathered}
$$

省略号表示未反应链段，连接关系沿用结构图。反应中心及相关侧基完整展开，自由基和电荷显式保留。

<details><summary>技术记录</summary>



```json

{
  "event": "5b1a82a5d8a730124755f2dbe50ee43216ecb8074a5e92ccf1c2fe37edbea684",
  "rule": "proton_transfer_hetero",
  "edits": [
    {
      "atoms": [
        35,
        34
      ],
      "before": 1.0,
      "after": 0,
      "maps": [
        35,
        34
      ]
    },
    {
      "atoms": [
        4,
        34
      ],
      "before": 0,
      "after": 1,
      "maps": [
        5,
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
    }
  ],
  "inventory": {
    "G|[H:36][O:37][H:38]": 1,
    "C|1d90e0c5b0e94da4e4421f4aa302d61a44ca09531954cecd82c33de3645b1642": 1,
    "C|fc5a56c88b924c3aea4bc99beab80f2bf88c07ff66cee5ce08cf5cb8e582a4a7": 1
  }
}

```

</details>