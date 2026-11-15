# 定性酸碱方向参考

`conditions.acid_base_reference` 默认 `none`；显式选择 `aqueous_qualitative` 才将有限局部水相酸性参考用于普通电子态的搜索筛选和完整产物态收尾检查。原始生成规则保留候选并记录 `proton_transfer_assessment`，未知位点保留 unknown。

区间是工程范围，非精确分子pKa，不转换为反应能或势垒，不计算非成键溶剂化。单烷基碳酸数据外推到芳基/聚合物的部分明确待定；强吸电子取代酚不强套简单酚参考。

- local：可记录瞬时酚氧负离子，并显示尚可继续的酸碱收尾。
- products/cycle：在采用该参考时，不把仍有支持的有利酸碱转移的混合物标为完成。
- 带电产物未被统一禁止。足够显式碱的通用小分子测试可保留酚氧负离子终点。

本次PC示例明确允许芳氧端的OH/O−两态，不强迫其负电荷。原固定酚氧目标输入保存在 examples/legacy_pc_phenoxide_original.json，仅供语义对照。

```powershell
python search_reaction_paths.py run --config examples/pc_hydrolysis_aqueous_prior.json --db work/pc.reference.checkpoint.json.gz --out work/pc.reference.result.json
python validation/check_acid_base_reference.py
python validation/check_acid_base_endpoint_policy.py
```

PC实际路径、原子映射、数据来源及结构外推范围见 reports/pc_acid_base_fix。旧检查点仍需匹配原源码，不可用新源码无声续跑。历史22项结果不因此自动升级为新参考条件下全部通过。
