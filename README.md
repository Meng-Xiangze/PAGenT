# PAGenT

**Polymer Ageing Genome / Generation Toolkits** · 高分子机理生成工作台

描述或画出高分子，给出反应条件和目标产物，即可搜索候选机理，逐步查看断键、成键和产物来源，并导出结构图与研究数据。界面和研究对话支持中文与英文。

## 安装与启动 · Quick start

从仓库根目录运行下面两行。第一行只需安装一次。以后用同一个 Python 运行第二行。测试环境使用 Python 3.14，网页界面已随库提供。

Install the dependencies once, then run the workbench:

```sh
python -m pip install -r mechanism/requirements.txt -e ./mechanism_agent -e ./workbench
python PAGenT.py
```

保留终端窗口。浏览器打开后，在 **模型设置 / Model settings** 中配置 DeepSeek，然后在首页输入：

> 研究 PMMA 无光无氧热解生成游离 MMA 的机理，找一条路径。

> Find one pathway from PMMA to free MMA by pyrolysis without light or oxygen.

在结果里点击步骤可查看实际改键和产物，点击 **导出 / Export** 即可保存图、数据或双语报告。也可先从首页的示例查看已有机理。

### 关闭后怎样继续？ · Reopening your research

- **关了浏览器** — 重新打开终端显示的网址，进入任务历史。Closing the browser leaves your search running.
- **想退出程序** — 在终端按 **Ctrl+C**，等它保存并退出。下次从原任务继续。Use Ctrl+C to save and stop.
- **页面显示连接已断开** — 再运行 `python PAGenT.py`，原页面会自动重连。Run the same command and leave the page open.
- **自定义端口或数据目录** — 建议使用绝对目录，例如 Windows 上的 `--data "C:/Users/you/Documents/PAGenT Research"`。相对目录以当前终端所在位置为基准；终端会显示可复制的完整重开命令。Use an absolute data directory, or copy the restart command shown in the terminal.

## 研究与复现 · Research and reproduction

- [工作台使用手册 · Workbench guide](workbench/README.md)
- [反应规则、搜索与 Python API · Mechanism kernel](mechanism/README.md)
- [自然语言研究任务 · Mechanism agent](mechanism_agent/README.md)
- [工作台验收与实测截图 · Workbench evaluation](workbench/reports/user-release/README.md)
- [不限时搜索的代表路径与案例集 · Academic case study](mechanism/reports/unlimited-study-20261118/)
- [原 120 秒批次及排序 · Earlier time-limited study](mechanism/reports/user_release_20261118/README.md)
- [早期冻结案例与逐步结果 · Historical benchmark](mechanism/reports/agent_release_20261117/README.zh.md)

PAGenT combines local chemical rules, explicit reactant inventories and expandable polymer structures. Each selected path records how a product forms and whether it is released from the chain. The name connects the polymer ageing **genome** with pathway **generation** and echoes “Polymer Agent.”

Meng, X.; Yang, R. *Polymer aging genome: from lifetime prediction to lifetime control.* Chinese Science Bulletin (2025). [Concept paper](https://doi.org/10.1360/CSB-2025-5626)
