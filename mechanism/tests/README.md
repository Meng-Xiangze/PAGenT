# 机理检查

这些脚本直接导入 `mechanism/disk_backend` 和 `mechanism_api` 的当前源码，在内存里检查反应结果。不读取冻结源码副本。

从仓库根目录运行：

```sh
python -m pytest mechanism/tests/test_pathways.py
python mechanism/tests/check_kernel.py
```

第一条覆盖四条学术路径：PMMA 暗态释放游离 MMA、聚丁二烯与单线态氧、同一预算下的三重态氧对照，以及相邻自由基进入普通态后配对成甲醛。预期 **4 passed**。

第二条运行续链上下文、反应条件、目标排序、切片续搜和同位素标记氧通道检查。预期打印 `PASS kernel, conditions, queries and checkpoint checks`。
