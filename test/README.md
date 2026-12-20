# 软件测试与离线评估

研究结果见 [89 题首次会话](../cases/README.md)。下列两类程序使用不同输入，回答不同问题。

| 用途 | 入口 | 输入与输出 |
| --- | --- | --- |
| 复核 Agent 研究 | [assess_cases.py](assess_cases.py) | 重放已归档的真实会话，按 [flash_targets.json](flash_targets.json) 复查终点，重算统计表 |
| Python 软件回归 | `test_*.py`、[fixtures](fixtures) | 固定结构和构造的请求，检查引擎、工具及接口约定 |
| 界面回归 | [前端目录](../workbench/frontend)下的 `test-*.mjs` | 临时服务和模拟响应，检查交互、绘图和记录读取 |
| 求解器验证 | [validate_dft.py](validate_dft.py) | 研究者指定计算输入，检查数值流程、记录与查回 |

## 软件回归

按[启动说明](../README.md#启动)准备 Python 依赖并构建前端。在仓库根目录运行以下命令。SciPy 用于额外几何测试。配置 `PAGENT_DFT_PYTHON` 后可与独立环境核对热力学量。

```powershell
python -m pip install scipy==1.18.0
python -m unittest discover -s test -v
cd workbench/frontend
npx --no-install playwright-core install chromium
npm test
```

测试覆盖拓扑编辑、端口、立体映射、无规取样、撤回、终点、资料查询、队列、预算和离线导出。界面回归使用本机浏览器。以上命令不发送付费模型请求。

如需单独验证求解器，先[配置计算环境](../dft/README.md#保存与执行)，从仓库根目录执行 `python test/validate_dft.py ../local-probes minimum`。这会在计算机上开始实算。输出目录位于仓库外，数值验证记录不进入案例。其他选项见 `python test/validate_dft.py --help`。复核自行导出的整套记录时须给出外部路径，例如 `python test/validate_dft.py ../local-export --verify`。

## 复核 Agent 研究

[研究协议](../cases/README.md#离线复核)给出执行步骤。运行 `python test/assess_cases.py` 无需执行上述软件测试。离线目标由 [flash_targets.py](flash_targets.py) 载入，运行中的模型无法读取。对同一反应物的有限结构可使用 [contact_distance.py](contact_distance.py) 单独测距。开放链的封端和构象回执可通过 [研究回放](../cases/agent.md#replay) 查看。
