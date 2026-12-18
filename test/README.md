# 单模型工作台离线验证

按[启动说明](../README.md#quick-start)准备本地 Python 环境。从仓库根目录执行以下命令。它们不发送模型请求。

```sh
python -m unittest discover -s test -v
python scripts/replay_flash.py --protocol --out replay.json
python scripts/replay_flash.py --protocol --with-repeats --out repeat-replay.json
python packaging/check_payload.py
```

- [模型接口](test_protocol.py)用内存里的 HTTP 响应驱动实际 SDK，覆盖流式分片和截断、调用编号冲突、同批写入、停止、进程中断后继续和换题。也检查笔记试算、规则草稿和另外两种接口的调用次数。所有请求都由本地测试桩接收。
- [会话回归](test_session.py)检查待定步、打断与撤回、路径确认失效、工具权限、物料记录、调用上限和计算恢复。15、63、89 号的旧提议用于检查桥环信息是否仍被记录。
- [终点和图注](test_pathway.py)检查断键原子身份、补料和扩链、未达标报告、过期决定、产物配位及新旧会话的图注来源。
- 环内路径用独立结构检查环大小、环外支链、连接两个环的非环键、反应方原子来源和游离片段。建池与反应阶段的提示、工具可见性以及跨阶段调用编号冲突由接口测试覆盖。
- [重复单元和续链](test_continuations.py)检查切口对齐、无规链已知和未知邻居、网络共用单元、补料、展开、撤回及错误连接。回放选项 `--with-repeats` 只用[测试材料表](flash_repeats.smi)匹配起始结构。
- [多端周期网络扩链](test_network_expansion.py)逐次核对单元、键及开放端口，覆盖多方向汇合、真实断键、跨片段重连、独立网络、旧存档、撤回及新原子参与反应。
- [统计材料](test_sampling.py)覆盖无规共聚物和交联网络、等价配比、改变规模、多主链、闭环和稀疏交联。对同一批单元比较不同访问顺序下的原子、键、开放端口和撤回重建后的整图。历史回放未使用这个输入字段。
- [发行包验证](../packaging/check_workbench.py)由 `check_payload.py` 从隔离目录运行，移走整个求解器目录，用脚本驱动实际工作台，验证首轮研究与规则编辑，检查没有导入量化后端或旧搜索器。
- [单模型与证据工具](test_evidence.py)检查会话快照、工具边界、排队、去重与脚本化会话。
- [驻点复核](test_stationary.py)用可控频谱核对弱虚频复核次数、高阶鞍点拒收和 IRC 端点两侧下坡入口。实际 PySCF 性能须另测。长链终点回归检查原子和键次序、末端断键及匹配超限。超限返回未核实，禁止用截断的匹配集判断新增或消失。
- [环内显式键级](test_pool_ring_orders.py)检查输入结构、重排及后续反应的原子和键级。
- [工作台资料与队列](test_research_library.py)检查新配置和已保存配置、短表与完整库、手动执行、旧摘要与撤回。
- [回放脚本](../scripts/replay_flash.py)按两组历史保留动作重建状态和检查撤回。`--protocol` 进一步用预存动作驱动真实会话接口。对照[原题目标](flash_targets.json)的结果见[离线报告](../docs/barrier-db-notes/flash-evidence.md#89-例离线验证)。回放不能评估新模型的自主选路能力。

## 前端

在 `workbench/frontend` 下安装锁定依赖，准备与 playwright-core 匹配的 Chromium，再构建和运行。浏览器用隔离的模拟接口，测试不访问真实用户数据。

```sh
npm ci
npx playwright-core install chromium
npm run build
npm test
node test-verified-prefix.mjs
node test-clean-mechanism-ui.mjs
```

## 手工检查三维显示

在工作台的“计算资料”里打开自算 L1，选 C2 和 O7，切换初始结构、极小点。两次读数应为 2.863 Å 和 1.393 Å。拖动或缩放不应改变读数。该项测试使用已保存的坐标，无需重新计算。
