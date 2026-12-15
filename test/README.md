# 单模型工作台离线验证

按[启动说明](../README.md#quick-start)准备本地 Python 环境。从仓库根目录执行以下命令。它们不发送模型请求。

```sh
python -m unittest discover -s test -v
python scripts/replay_flash.py --protocol --out replay.json
python packaging/check_payload.py
```

- [单模型与证据工具](test_evidence.py)检查会话快照、工具边界、排队、去重与脚本化会话。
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
