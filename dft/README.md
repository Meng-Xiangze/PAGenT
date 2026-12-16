# 本机 DFT 求解器

[stationary.py](stationary.py) 是一个独立的计算程序。它只处理一个小模型，不读取会话、提示、文献库、API 设置或 SQLite 队列。移除这个目录后，物料池、规则检查、机理确认和资料工具仍可工作。待算任务会保留在本机。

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

## 进程边界

1. [提交端](../mechanism_agent/polymer_mechanism_agent/calculations.py)限定计算输入。主程序按方法、协议和规范化输入去重，保留各个问题。
2. 队列管理程序在临时目录生成 `job.json`，只传入 `protocol`、`method` 和 `calculation`。启动 `stationary.py 线程数 内存MiB`，分别限制运行时长、进程内存和 PySCF 内存预算。
3. 求解器向同一目录写 `result.json`，失败以非零状态退出。管理程序核对协议和方法后保存结果。计算失败、完成或暂时不可用都不会改变已确认的机理。

`stationary-v1` 限气相闭壳层单重态、含氢 3 到 18 个原子、总电荷 0 或 ±1。方法为 RKS B3LYP/def2-SVP，积分格点级别 3。SMILES 对应一次构象的极小点检查。近鞍点坐标需显式给出氢和电荷，收敛后还需核对唯一虚频、振动方向和两侧极小点。两侧电子能差本身不能证明对应某条反应。结果标记为“自算”，不自动发布到文献短表。

[证据工具、输入格式和适用范围](../docs/barrier-db-notes/flash-evidence.md#本地入口)
