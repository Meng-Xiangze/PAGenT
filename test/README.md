# 验证

按[启动说明](../README.md#启动)安装主程序并构建界面。以下测试不消耗模型额度。SciPy 用于额外的几何测试。指定 `PAGENT_DFT_PYTHON` 后，还能和独立环境核对热力学总量。

```powershell
python -m pip install scipy==1.18.0
python -m unittest discover -s test -v
cd workbench/frontend
npx --no-install playwright-core install chromium
npm test
```

测试涵盖拓扑编辑、序列和端口、立体映射、取样与撤回、终点和首答、资料查询、队列、预算与离线导出。`fixtures` 只提供小型离线输入。`flash_targets.json` 只在离线测试和研究结束后的独立复核中使用。评估目标可能比原题窄，命中或缺失都要结合原题核对。它们不进入工作台、批跑或模型上下文。

用 `python test/assess_cases.py --details` 离线复核[已发布的首答](../cases/README.md)。程序验证执行快照并报告声明目标与离线条件的命中情况。可在同一份源码和数据上直接执行，无需取回其他版本。

`test_fragments.py` 使用临时工作区核对分支终点、片段连接、立体关系、氢迁移、构象测距和预览撤回。`test_study.py` 还检查预览、选择提交、导出与离线回放。它们不启动 DFT 求解器。

用 `python test/contact_distance.py <record.json> <步号> <原子编号1> <原子编号2>` 可复核归档路径中同一有限反应物的距离。命令与工作台共用采样代码，打印实际方法和样本数。归档图若有开放端口，需在原会话用 `inspect` 保留完整的端口和封端信息。参见[测距证据边界](../dft/README.md#怎样读距离)。

## 独立数值核验

复核仓库内的原始计算只需 `python test/validate_dft.py --verify`。要重新做全套数值计算，先按 [DFT 设置](../dft/README.md#保存与执行) 指定解释器。在根目录运行，输出选新的仓库外目录。真实 CPU 计算可能耗时较长。无 PySCF 时仍可运行一般回归和已发布记录的离线复核。

```powershell
python test/validate_dft.py ../numeric
python test/validate_dft.py ../numeric --export ../numeric-public
python test/validate_dft.py ../numeric-public --verify
```

| 名称 | 核查内容 |
| --- | --- |
| minimum、radical | 单物种极小点，含双重态 |
| cis、trans | 顺、反 1,2-二氟乙烯。用声明的双键构型核对各自的优化坐标 |
| singlet、doublet | 甲醛与氨、羟基自由基与水。过渡态、双向 IRC 与分离参照 |
| ion、bicarbonate | 水相氯交换与分子内氢转移。多组分与单组分参照、溶剂梯度和频率 |
| addition、hydration | 单一成键距离扫描。核对电子能曲线、连接关系与结论边界 |

每项使用独立空库，走正式队列、验证、入库和查回。可只选部分名称。求解失败会留下诊断并返回非零退出码。各原型用于验证数值流程，结果不会自动合并到证据库。盲测演练和复核见[案例协议](../cases/README.md)。
