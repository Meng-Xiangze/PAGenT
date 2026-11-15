# 终点配置

`endpoint.level` 可选 `local`（默认兼容模式）、`products`、`cycle`。局部目标出现不等于产物态或催化循环完成；network 模式仍按预算展开。

- `product_states`：与任务 target 同格式的选择器，要求命中已编辑的映射局部；`count` 默认 1，按匹配的组分数量计数，不按同一组分内官能团个数计数。
- `forbidden_product_states`：相关已编辑局部中不能残留的显式状态；默认空，不自动要求中性。请按任务填写，不能把酸碱环境下合理的离子一概禁止。
- `catalysts`：需跟踪的物种选择器；分别报告实际参与、是否在目标依赖链、最终数量及原始供给数量。products 模式可接受旁观试剂，但不标作完成催化循环。cycle 模式要求指定试剂已供给、在目标依赖链上参与，且末态数量恢复。允许等价质子/溶剂交换，不要求原 H 原路返回。

这些选择器只约束终态与排序，不加入搜索种子或指定中间体。它们不证明酸碱平衡、pKa、能垒或催化加速。默认 local 任务只能声称局部命中。

本次复现：

```powershell
python search_reaction_paths.py run --config examples/pla_acid_lactic_acid_cycle.json --db work/pla.endpoint.gz --out work/pla.endpoint.json
python search_reaction_paths.py run --config examples/pu_acid_carbamic_fragment_products.json --db work/pu.endpoint.gz --out work/pu.endpoint.json
python validation/check_endpoint_revision.py
```

PLA 产物态和循环终点均找到五步路线；PU 产物态找到三步路线，酸为旁观物。该记录为上一版：PU 严格循环现已修正，在相同预算下约 4.6 秒、5 个展开状态完成。见 reports/pu_cycle_fix。完整路径见 reports/endpoint_revision。


闭环队列资格修正：催化参与本身不足以获得收尾优先级；所有要求的产物重原子结构必须已具备。未断链的醚/酯不能冒充只差去质子化的醇/酸。精确端点验收仍独立执行。当前 PLA 四步与 PU 五步实际路径见 reports/pla_sort_fix。
