# 会话边界

[session.py](polymer_mechanism_agent/session.py) 管理会话、工具回执与状态提交。[facade.py](polymer_mechanism_agent/facade.py) 提供当前阶段可用的工具。GUI、串行盲测和离线回放共用该入口。

1. 模型把原题中的材料、目标和环境分开写入 `define_structure`。未明确的选择放在建模假设里。明确为水溶液时声明 `medium=water`，后续计算继承这个条件。
2. 读取建池后实际的结构和编号。模型通过 `check_steps` 提议一个拓扑基元，读到暂定产物后用 `decide_rearrangement` 决定电子重排。两步按同一反应记账。
3. 出错可撤回。已提交反应会锁住原始输入。实际结构变化由引擎回执生成，保留步骤与所有尝试分开统计。
4. `confirm_path` 绑定路径标识、当前物料和声明的目标。只有确实写成结构条件的要求会接受图匹配。模型未声明的意图无法靠通过核验来补证。无法完成可用 `report_infeasible` 说明限制。

**补算**　模型通过 `evidence` 查回、登记缺口，或提交必要的小原型。[jobs.py](polymer_mechanism_agent/jobs.py) 在操作持久化后派发。选择等待时，直到结果或失败写回才请求下一次模型回复。主动停止后的会话保留进度。计算完成本身不会重启对话。

**输入隔离**　盲测禁用外部搜索和自定义规则。正常研究与绘图助手使用不同的工具集合。只有绘图助手可以暂停等待人工决定。固定的专家笔记与短表在会话开始时快照。它们不会随每次回执重复插入或以审查员身份否决步骤。

**命令行**　按[根目录说明](../README.md)安装依赖。若希望使用命令名，另运行 `python -m pip install -e ./mechanism_agent`。`polymer-mechanism-agent setup` 配置服务，`ask` 提交研究，`resume` 从已有 `--session` 继续。请求模型会产生供应商费用。私有会话含完整工具记录，应留在个人工作区。
