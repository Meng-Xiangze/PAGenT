# 本机 DFT 求解器

[stationary.py](stationary.py) 是一个独立的计算程序。它只处理一个小模型，不读取会话、提示、文献库、API 设置或 SQLite 队列。[reaction.py](reaction.py) 生成鞍点初猜并追踪双向 IRC。移除这个目录后，物料池、规则检查、机理确认和资料工具仍可工作。待算任务会保留在本机。

## 安装与运行

在仓库根目录用单独环境安装[计算依赖](requirements.txt)。以下命令使用 Windows PowerShell。安装步骤需要访问包源。

```powershell
python -m venv .venv-dft
.\.venv-dft\Scripts\python.exe -m pip install -r dft/requirements.txt
$env:PAGENT_DFT_PYTHON = (Resolve-Path .\.venv-dft\Scripts\python.exe).Path
& $env:PAGENT_DFT_PYTHON -I -B dft/stationary.py --probe
```

探测可发现所需模块时输出 `stationary-v1`。Linux 和 macOS 使用虚拟环境下的 `bin/python`。设置好环境变量后再启动工作台。已有独立环境可直接指定其 Python 路径。没有指定时默认用主程序解释器。

工作台的“本地计算”和[命令行](../scripts/local_evidence.py)使用同一个队列。主环境运行 `python scripts/local_evidence.py work` 领取下一项。加 `--watch` 持续等待。默认一次一项，按空闲 CPU 和可用内存分配资源。可再设 `--threads`、`--memory`（MiB）和 `--seconds`。未启用自动运行时，模型可以自主提交并按编号查询，计算会等待手动启动。

## 热化学后处理

[热化学模块](thermochemistry.py)只使用驻点的元素顺序、优化坐标、总电荷、单点电子能与谐振频率。新计算在求解器退出前处理，旧计算可以运行以下命令补列。两者都使用独立的 PySCF 环境。指定工作台使用的同一数据目录，例如便携版的 `workspace`。

```powershell
$env:POLYMER_UI_DATA = (Resolve-Path .\workspace).Path
python scripts/local_evidence.py postprocess
```

命令只处理未补列的已完成计算，先从保存数据求出热力学量，写入前用 SQLite 备份到同目录的 `evidence.before-rrho-*.sqlite3`。事务只更新内容未变化的记录。重复执行跳过已补齐的任务。不会重新优化、重算 Hessian、访问模型或改动任务编号、时间、问题和队列顺序。缺少完整频率时中止写入。

采用刚性转子与谐振子近似（RRHO），温度 298.15 K，压力 100000 Pa（1 bar），[理想气体标准态](https://goldbook.iupac.org/terms/view/S05925)。显式传入 [IUPAC 推荐的标准压力](https://goldbook.iupac.org/terms/view/S05921)。复合物作为一个气相物种，分离分子分别取同一标准态。没有 1 mol/L 校正、溶剂项或构象系综平均。

- 频率以 cm⁻¹ 存盘，按 [PySCF 的频率与热化学实现](https://pyscf.org/_modules/pyscf/hessian/thermo.html)还原为原子单位后计算。极小点全取实频，鞍点排除唯一虚频。沿虚频方向尝试过的中间结构只保留在优化轨迹中。
- 每个分子的 U 含电子能、平动、转动和含零点能的振动项。H = U + RT，G = H − TS，均以 Eh 记录并已计入一次零点能。旋转对称数按优化构型识别，在独立子进程中临时将 PySCF 对称性容差设为 0.01，数值和每个驻点的对称数均随记录保存。
- 保留全部实频，未做低频截断。软振动可能使 G 对构型和频率很敏感。界面标出低于 100 cm⁻¹ 的最低实频，该阈值只用于显示。反应条目的原始电子能垒、加零点能的能垒与驻点热力学总量分别保存。

## 进程边界

1. [提交端](../mechanism_agent/polymer_mechanism_agent/calculations.py)限定计算输入。主程序按方法、协议和规范化输入去重，保留各个问题。
2. 队列管理程序在临时目录生成 `job.json`，只传入 `protocol`、`method` 和 `calculation`。启动 `stationary.py 线程数 内存MiB`，分别限制运行时长、进程内存和 PySCF 内存预算。
3. 求解器向同一目录写 `result.json`，失败以非零状态退出。管理程序核对协议和方法后保存结果。计算失败、完成或暂时不可用都不会改变已确认的机理。

`stationary-v1` 限气相闭壳层单重态、含氢 3 到 18 个原子、总电荷 0 或 ±1。方法为 RKS B3LYP/def2-SVP，积分格点级别 3。SMILES 对应一次构象的极小点检查。近鞍点坐标需显式给出氢和电荷，收敛后还需核对唯一虚频、振动方向和两侧极小点。两侧电子能差本身不能证明对应某条反应。结果标记为“自算”，不自动发布到文献短表。

[证据工具、输入格式和适用范围](../docs/barrier-db-notes/flash-evidence.md#本地入口)

## 从基元反应自动补算

`reaction-irc-v2` 使用气相闭壳层单重态 RKS B3LYP-D3(BJ)/def2-SVP，PySCF 格点级别 2，D3 不含三体项。几何优化、梯度、频率和双向 IRC 使用同一方法。工作台开启“自动计算”或者命令行运行 `work --watch` 后，模型只需要决定是否提交，算完由本机程序核验和入库。关闭自动计算时仍可提交并手动运行。计算不会重新唤醒模型、消耗额外 API 请求或修改机理。

查询时使用 `{"action":"read","rule_id":"primitive.cyclic_4center"}`。返回本机最近 12 条通过检查的同基元反应。按任务 ID 可单独查回。这里的 `template` 和 `question` 只作附注。基元只表示拓扑类别，比较仍取决于反应物、反应方向、电子态、介质和参照。

- 在研究中可用 `{"action":"compute","step":1}` 提交已确认的第 1 步。只读该步实际参与的分子。两种反应输入都可以省略 `template` 和 `question`。省略名称时，界面显示从两端分子图生成的反应式。
- 对聚合物可另提独立封端模型，显式写出化学环境。它在隔离的物料池调用同一套基元，角色编号沿用 `check_steps`。模型不提供产物、过渡态坐标或能量。以下请求可保存为 `reaction.json` 后执行 `python scripts/local_evidence.py submit reaction.json`。

```json
{
  "action": "compute",
  "template": "羰基直接水合",
  "question": "甲醛和一分子水直接加成的正逆向电子能垒是多少？",
  "mapped_smiles": "[CH2:1]=[O:2].[OH2:3]",
  "rule_id": "primitive.cyclic_4center",
  "atom_roles": {"v1": 3, "v2": 1, "v3": 2, "v4": "H@3"}
}
```

### 入库条件

1. 限 3–18 原子（含氢），各原子中性、无未配对电子、无开放端口、两端至少一端连通。首版需两侧编号原子集合和隐式氢归属一致，转移氢须能在两端逐个对应。只核对键图，不区分立体异构体。模型需要自己选择有代表性的封端结构。
2. 联合规范化两端的键图，去掉原物料池编号。用一个连通端生成三维构象，再用两端的键长和键角估计鞍点初猜。只试一个初猜。要求 SCF 和优化收敛，残余梯度分量最大值 ≤ 0.00045 Eh/bohr，恰好一个虚频且幅值 ≥ 50 cm⁻¹。虚频沿所有变键的伸缩方向须与反应一致，允许整个振型反号。
3. [geomeTRIC 双向 IRC](https://geometric.readthedocs.io/en/latest/irc.html) 从同一鞍点沿振型两侧分别收敛。再优化后，两端均须低于鞍点，非线性体系各有 3N−6 个正频率。按坐标独立重建键图，复核优化前后及目标两侧的每条键、键级和氢归属。按原子图指认反应方向，IRC 软件的 forward 不一定指化学正向。
4. 若某端首次优化后恰有一个虚频，沿归一化振型正负两向分别位移一次，最大原子位移 0.18 Å，重新优化并计算频率。原驻点要低于反应鞍点。两次结果都要低于该驻点、全部实频，且与原驻点和 IRC 末端保持同一逐原子键图。用其中电子能较低的构型作参照，保留原驻点、振型、所选方向和另一构型。多个虚频、零频或任一方向未通过均拒收，不递归重试。此类记录标明端点经过再优化，不能宣称 IRC 直接到达所选极小点，也不能证明路径唯一或没有其他鞍点。
5. 多分子端另将各分子分别建模并同级优化、验频，按原子编号核对完整分区和键图。线性分子要求 3N−5 个正频率。主列以优化后两端为参照，多分子端按复合物计。分离态参照只替换多分子端，使用同一方法独立优化的分子总量之和。未做基组重叠误差校正。
6. 全部通过后将 `entry` 与原始结果写入同一条 SQLite 记录。模型只拿到基元反应和数值摘要，读不到提问历史和坐标。文献区和系统短表不自动增补。旧版 v1 的结果仍可读，协议号参与去重，提交 v2 不会复用 v1 结果。

这套门槛会漏掉某些异步协同反应、柔软体系、其他构象或分子间过程。未找到鞍点、虚频不符、无法指认端点都属于未知，不能记为零能垒。开壳层、光化学、离子和无鞍点扫描不在本协议内。

### 查询时的两套参照

[差值计算](../mechanism_agent/polymer_mechanism_agent/calculations.py)只读已核验反应的驻点表。模型、工作台和命令行共用查询结果。原始计算记录按原精度保存，查询时从 Eh 直接求差，乘 2625.49964 转为 kJ/mol 后保留两位小数。对每一种 X，正向能垒为 X(TS) − X(反应物)，逆向能垒为 X(TS) − X(产物)，反应量为 X(产物) − X(反应物)。三者分别计算，避免用已舍入的能垒互减。

| X | 查询结果中 `entry` 下的字段 | 定义 |
|---|---|---|
| E | `electronic_only_kJ_mol` | 单点电子能 |
| U | `internal_energy_kJ_mol` | 内能 |
| H | `enthalpy_kJ_mol` | 焓 |
| G | `gibbs_free_energy_kJ_mol` | 吉布斯自由能 |
| E₀ | `with_unscaled_zpe_kJ_mol` | 电子能加未缩放零点能 |

各字段中的 `optimized_endpoints` 按优化后的反应物和产物计算。`complex_side` 标明哪一端是复合物。只有分离分子齐全且该列有值时，才返回 `separated_molecules` 以及 `complex_minus_separated`（复合物减分离分子之和）。同种分子出现两次就计两次。两套参照分别给出 `forward`、`reverse`、`products_minus_reactants`。若多分子端是产物，只有逆向能垒和反应量受参照切换影响。

### 首次本机校准（v1）

[甲醛直接水合原始记录](../docs/barrier-db-notes/self-computed/25af40aa3b3bce16fdda.json)只含独立小反应的输入图、初猜、驻点、振型、两端核验和结果。无整条机理或案例标签。计算基于 PySCF 2.15.1、geomeTRIC 1.1.1 和 dftd3 1.7.0。

| 量 | 结果 |
|---|---:|
| 鞍点唯一虚频 | 1694.1i cm⁻¹ |
| 甲醛与水复合物的最低频率 | 76.3 cm⁻¹ |
| 甲二醇的最低频率 | 391.1 cm⁻¹ |
| 正向电子能垒 | 143.42 kJ/mol |
| 逆向电子能垒 | 197.71 kJ/mol |
| 甲二醇减入口复合物 | −54.29 kJ/mol |
| 加未缩放零点能的正向能垒 | 141.29 kJ/mol |
| 加未缩放零点能的逆向能垒 | 178.77 kJ/mol |

`energies` 记录各驻点在优化构型上的单点电子能 SPE、U、H、G、ZPE、ZPE_SCALE 和校正后总能 E₀，能量均用 Eh。单点与优化同级。零点能由所有正频率之和乘 hc/2 计算，排除鞍点虚频。因子 1.0000 表示未缩放，未采用针对红外基频拟合的系数。[明尼苏达大学的因子表](https://comp.chem.umn.edu/freqscale/version3b2.htm)区分 ZPE、谐振频率和基频三种用途。

原始运行只报告电子能和零点校正，之后从已存坐标和频率补入 U、H、G。此记录未计算分离态能量、溶剂效应或速率。数值只用于这两个气相极小点之间的比较。该记录用于离线回归，空白工作区不会自动把它加载为模型提示或已算任务。

### Flash low 首次水合试验（v1）

同一小反应用了 5 次 DeepSeek Flash low 请求，只开放 `evidence` 工具。第一次提交时未给规则编号、原子角色、坐标或能量。模型自己写对四中心基元与原子角色，命中本机刚完成的计算，并按 ID 读回两项能垒。它随后把两处氢的成断键和反应能符号解释反了。现在由程序按化学方向分别给出成键、断键、键级变化和 `products_minus_reactants_kJ_mol`。

后两次请求中，模型按正确的基元查库，但附带了问题和反应模板，旧接口拒绝了查询。更新后离线重放原始调用，按基元和按 ID 均返回同一条记录。新版字段的文字解读准确性尚未复测。此次只测指定任务的提交和读取，未测自由探索中是否会主动提出补算。
