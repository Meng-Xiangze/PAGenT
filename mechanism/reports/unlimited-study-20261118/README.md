# 从给定物料找到一条可审阅的路径 · Search without a wall-time limit

[24 种基础模型的实际路径与逐步方程式](BASELINE_REPRESENTATIVES.zh.md) · [八个深入主题及模型](THEMES.md) · [本次运行设置](RUNTIME_SETTINGS.zh.md)

24 个基础模型各有一条命中既定端点、可从初始物料回放的代表路径。表内区分游离目标与仍连在主链上的端基，并标出需进一步判断的反应步骤。PMMA 的暗热解路径由链内 C—C 均裂和自由基 β 裂解构成，释放一分子 MMA。PBAT 的 AA、AT、TT 三个片段分别建模，三个案例中氢氧根都进攻酯的烷基侧，留下羧酸盐端。

The [case table](BASELINE_REPRESENTATIVES.zh.md) links to the atom-mapped result, endpoint assessment and equations for every baseline input. Of the 24 representative pathways, PMMA in the dark and polystyrene both release a free monomer after backbone homolysis and radical β-scission. Each result retains the rest of the material inventory. The PE oxidation candidate includes a short intramolecular hydrogen transfer from the same carbon that bears the peroxyl group. That step warrants separate review.

## 普通搜索与回归验收 · Reading the evidence

基础模型的验收搜索在首条符合原定端点和评价标准的路径处停止。另设普通搜索保留用户看到的排序，返回后再评价。PMMA 暗热解的普通搜索用 304 秒返回三条，第一条即为上述释放路线，后两条含先改键又改回的绕路。PMMA 光反应在基础测试中得到一条吸收一个光子的候选；普通搜索在扩展更多分支时遇到电子态校验错误，未写出结果。[运行记录](baseline-preview/pmma_light_ordinary.error.json)

The complete study design has 79 inputs. The 24 representative pathways above are available for review. The research sets contain 49 regression and control tasks, 24 ordinary searches and six paired challenges. Ordinary searches and long-running negative controls proceed independently. [Frozen inputs](case_inputs/manifest.json) · [Comparison method](COMPARISON_METHOD.md) · [Earlier study and coverage tables](../user_release_20261118/README.md)

本批次取消单案及整批墙钟时限，保留每案原有的反应深度、状态预算和束宽。负对照按已探索网络中是否出现禁用过程评价。
