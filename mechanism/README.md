# Polymer Pathway Toolkit — 机理生成内核

面向高分子真实续链、共聚和网络上下文的有限规则机理候选生成工具。默认在内存中搜索；可以指定任意目标、无序/有序中间体，也可以不指定目标展开网络。初始物料中不加入参考中间体。

## 运行

本轮使用 Python 3.14；依赖版本见 requirements.txt。从本目录运行：

```bash
python -m pip install -r requirements.txt
python search_reaction_paths.py capabilities
python search_reaction_paths.py run --config examples/pmma_light_mma.json --db work/pmma.checkpoint.json.gz --out work/pmma.result.json
python search_reaction_paths.py verify work/pmma.result.json
python search_reaction_paths.py resume work/pmma.checkpoint.json.gz --budget 8000 --stop-after-paths 3 --out work/pmma.more.json
python search_reaction_paths.py export work/pmma.result.json --kind qm --out work/qm_requests.json
```

最后一条只导出量化计算输入数据，不执行 PySCF 或 DFT。检查点包含实际前沿、库存、电子态和续链上下文；同版本可继续，源码/规则版本变化时拒绝静默恢复。

Python API：

```python
from mechanism_api import run_task, resume_task, verify_result, query_capabilities
result = run_task(job)             # 默认 memory
more = resume_task(result['checkpoint'])
verified = verify_result(result)
```

任务 JSON 的 mode 可选 paths/network。target 使用 smiles 或 smarts；scope=molecule 要求完整游离产物，polymer_fragment 要求仍连接续链口的局部结构。constraints.via/ordered 默认为空，scope 可区分 appearance 与 target_dependency。examples 提供实际验证输入。

## 化学与表示

支持 C/H/O/N/S/F/Cl/Br/Si 的有限局部规则，含自由基、受限离子、显式反应性水/醇/胺、光和不同电子态氧气。吸光、电子态转换、转移、断键分开记录。已有自由基和 O2 不直接吸光；普通闭壳层羰基激发显式表示为双自由基。每连通物种最多两个形式未配对电子，CO 保留专门表示例外。

高分子状态保存实际图、活动区、固定区、续链口和外部实例。扩窗重新引入真实原子并保留化学编辑；占位口不属于物料，也不补氢。PBAT 按 AA/AT/TT 三种局部连接环境分别建模，不以端基封帽替代无限链。

平均键能只作粗估；零值保留，离子/未知激发态/表外键标待定，不能当作势垒。局部反应就绪状态、反应族和表示成本只影响队列排序，不是能量。没有势能面依据的通道仍标候选/待定。

## 验证与结果

```bash
python validation/check_kernel.py
python validation/run_typical_acceptance.py
```

典型体系固定每次搜索 120 秒，整轮上限一小时，不自动续预算。最终统计、实际条件、逐步能量与光子数见 reports。验证参考只评估结果，不传入生成器作中间体种子。

原始大网络和可继续检查点保存在运行时 outputs 中；发布报告保留可独立核验的代表路径。发现路径不等于证明其占优，未命中也不能排除机制。共享回环拓扑只是网络验证的一类局部代理，不代表任意复杂交联结构都已验证。

SQLite、批处理和旧版代码保留为显式兼容/实验入口，不属于本轮内存主线的验收承诺。无动力学、性能或寿命模块；无非成键溶剂化模型；金属/配位体系后置。后续 DFT 和可视化读取既有事件/结构导出格式。
