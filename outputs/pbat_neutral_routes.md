# PBAT候选路径：搜索结果与逐步核对

A为己二酸结构，T为对苯二甲酸结构，B为丁二醇连接段。AA、AT、TT为不同局部序列，不赋组成比例。
数据为带保护外侧甲酯封端的有限模型；没有设定必经中间体，没有跑DFT。氧气起始库存两分子。
当前状态规则不生成链内电荷分离结构。中性CO的独立二原子三键Lewis编码属于图表示，化学物种保持中性。
旧规则的丁二醇碳五步路径（pbat_AT_BDO_dark_balanced.json记录0）含O⁺=C⁻，按当前约束撤回；历史原始文件保留。
下列旧搜索记录先按当前状态规则筛选其完整原始序列，再对展示的路径逐步回放；旧搜索的数量不代表使用当前规则重新搜索的数量。
展示时优先避免边界待展开、小环及单原子碎片，再比较步骤数；这是展示排序，不是动力学结论。
逐条先删除完整化学状态精确回环，再从目标CO₂按分子 token 反向追踪并正向回放，剔除无助于目标的旁支。保留同一连通分子上的变化，故这是保守的分子级依赖，不证明原子级因果或全网络最优。
下述吸光次数是**所列因果子路径的次数**，不是全网络最少次数；每条另列原始及去回环后的次数。
“O₂参与次数”统计消耗事件，净消耗同时考虑生成O₂；净消耗0不必然等于完全未参与。
每步ΔH为近似键能模型值，非活化势垒、量子产率或实测光子能量。芳环／共轭稳定修正缺失时，数值仅为形式估算。
光谱参考波段和吸收概率：待定；本次未查光谱数据，不能由键能反推出吸收波长。
O₂按三重态开放壳层处理；只允许非自由基、闭壳层分子吸光。羰基激发记作局域双自由基，未区分其单重态／三重态或计算自旋跃迁。
SMILES中只保留最终CO₂来源碳的原子映射号，如 `[C:13]`；O₂中的原始氧未单独编号，不能据此区分两个O₂分子。
羰基激发的初始局域C/O双自由基和其后出现的共振表达属于同一状态，不另外计一步或一次吸光。

## 搜索来源

- `pbat_AA_carbonyl_revised.json`（旧规则历史搜索）：carbonyl：原记录60条、排除0条/65状态；束宽4、深度7、预算65、局部候选上限32。
- `pbat_AA_paths.json`（旧规则历史搜索）：carbonyl：原记录6条、排除0条/37状态, BDO：原记录1条、排除1条/70状态；束宽4、深度10、预算70、局部候选上限32。
- `pbat_AT_BDO_dark_balanced.json`（旧规则历史搜索）：BDO：原记录5条、排除5条/71状态；束宽14、深度6、预算80、局部候选上限32。
- `pbat_AT_BDO_neutral_paths.json`（当前状态规则）：BDO：原记录4条、排除0条/71状态；束宽14、深度6、预算80、局部候选上限32。
  该搜索进程启动时尚未载入之后新增的CO氧转移规则；逐步回放使用当前源码，不能把此搜索视为已覆盖该新增反应族。
- `pbat_AT_BDO_refined.json`（旧规则历史搜索）：BDO：原记录0条、排除0条/60状态；束宽6、深度9、预算60、局部候选上限32。
- `pbat_AT_diverse_paths.json`（旧规则历史搜索）：BDO：原记录0条、排除0条/100状态；束宽6、深度10、预算100、局部候选上限32。
- `pbat_AT_paths.json`（旧规则历史搜索）：carbonyl：原记录6条、排除0条/41状态, BDO：原记录1条、排除1条/80状态, adipate：原记录0条、排除0条/80状态, aryl：原记录10条、排除0条/80状态；束宽4、深度10、预算80、局部候选上限32。
- `pbat_TT_carbonyl_revised.json`（旧规则历史搜索）：carbonyl：原记录22条、排除0条/35状态；束宽4、深度5、预算35、局部候选上限32。
- `pbat_TT_paths.json`（旧规则历史搜索）：carbonyl：原记录5条、排除0条/31状态, BDO：原记录0条、排除0条/45状态, aryl：原记录0条、排除0条/45状态；束宽3、深度9、预算45、局部候选上限32。

## 1. AA 羰基：暗反应、无O₂参与

来源 `pbat_AA_carbonyl_revised.json` / `carbonyl`，记录 0；状态：规则候选；势垒和动力学待比较。
吸光 **0次**；O₂参与 **0次**、净消耗 **0个**；净键能估算 **+211 kJ/mol**。
CO₂来源：[{"C_map": 13, "C_role": "inner_A_carbonyl", "O_maps": [14, 22]}]。
所列生成序列中 O₂ 未参与。
原记录 2步/0次吸光；去回环后 2步/0次；因果子路径 2步/0次，对应原步号 [1, 2]。
待审查：起始为热均裂，未估算活化势垒。

局部图式：$R$、$Q$仅代表该已生成结构中羰基两侧的剩余片段。

1. $R{-}C(=O){-}O{-}Q\rightarrow R^{\bullet}+{}^{\bullet}C(=O){-}O{-}Q$
2. ${}^{\bullet}C(=O){-}O{-}Q\rightarrow CO_2+Q^{\bullet}$


逐步映射记录：

1.（原步1）`COC(=O)CCCCC(=O)OCCCCO[C:13](=O)CCCCC(=O)OC → [CH2]CCCC(=O)OC + COC(=O)CCCCC(=O)OCCCCO[C:13]=O`  
   sigma homolysis；ΔH≈+348 kJ/mol；不吸光。
2.（原步2）`COC(=O)CCCCC(=O)OCCCCO[C:13]=O → O=[C:13]=O + [CH2]CCCOC(=O)CCCCC(=O)OC`  
   beta scission；ΔH≈-137 kJ/mol；不吸光。

## 2. AA 羰基：吸光、无O₂参与

来源 `pbat_AA_carbonyl_revised.json` / `carbonyl`，记录 8；状态：规则候选；势垒和动力学待比较。
吸光 **1次**；O₂参与 **0次**、净消耗 **0个**；净键能估算 **+211 kJ/mol**。
CO₂来源：[{"C_map": 13, "C_role": "inner_A_carbonyl", "O_maps": [14, 22]}]。
第 1 步的初始吸光位点（元素、映射号、结构角色）：[{"element": "C", "map": 13, "role": "inner_A_carbonyl"}, {"element": "O", "map": 14, "role": "inner_A_carbonyl_oxygen"}]。
所列生成序列中 O₂ 未参与。
原记录 3步/1次吸光；去回环后 3步/1次；因果子路径 3步/1次，对应原步号 [1, 2, 3]。

局部图式：$R$、$Q$仅代表该已生成结构中羰基两侧的剩余片段。

1. $R{-}C(=O){-}O{-}Q+h\nu\rightarrow R{-}C^{\bullet}(O^{\bullet}){-}O{-}Q$
2. $R{-}C^{\bullet}(O^{\bullet}){-}O{-}Q\rightarrow R^{\bullet}+{}^{\bullet}C(=O){-}O{-}Q$
3. ${}^{\bullet}C(=O){-}O{-}Q\rightarrow CO_2+Q^{\bullet}$


逐步映射记录：

1.（原步1）`COC(=O)CCCCC(=O)OCCCCO[C:13](=O)CCCCC(=O)OC → COC(=O)CCCCC(=O)OCCCCO[C:13]([O])CCCCC(=O)OC`  
   carbonyl diradical excitation；ΔH≈+387 kJ/mol；**吸光1次**。
   吸光后初始局域双自由基画法：`COC(=O)CCCCC(=O)OCCCCO[C:13]([O])CCCCC(=O)OC`；后续可用共振等价画法。
2.（原步2）`COC(=O)CCCCC(=O)OCCCCO[C:13]([O])CCCCC(=O)OC → [CH2]CCCC(=O)OC + COC(=O)CCCCC(=O)OCCCCO[C:13]=O`  
   beta scission；ΔH≈-39 kJ/mol；不吸光。
3.（原步3）`COC(=O)CCCCC(=O)OCCCCO[C:13]=O → O=[C:13]=O + [CH2]CCCOC(=O)CCCCC(=O)OC`  
   beta scission；ΔH≈-137 kJ/mol；不吸光。

## 3. AA 羰基：O₂的氧进入CO₂

来源 `pbat_AA_paths.json` / `carbonyl`，记录 4；状态：规则候选；势垒和动力学待比较。
吸光 **0次**；O₂参与 **1次**、净消耗 **1个**；净键能估算 **-7 kJ/mol**。
CO₂来源：[{"C_map": 13, "C_role": "inner_A_carbonyl", "O_maps": [0, 14]}]。
O₂ 参与所列前体反应，且其氧进入 CO₂。
原记录 5步/0次吸光；去回环后 5步/0次；因果子路径 5步/0次，对应原步号 [1, 2, 3, 4, 5]。
待审查：起始为热均裂，未估算活化势垒。

局部图式：$R$、$Q$仅代表该已生成结构中羰基两侧的剩余片段。

1. $R{-}C(=O){-}O{-}Q\rightarrow R^{\bullet}+{}^{\bullet}C(=O){-}O{-}Q$
2. ${}^{\bullet}C(=O){-}O{-}Q+O_2\rightarrow{}^{\bullet}O{-}O{-}C(=O){-}O{-}Q$
3. $R^{\bullet}+{}^{\bullet}O{-}O{-}C(=O){-}O{-}Q\rightarrow R{-}O{-}O{-}C(=O){-}O{-}Q$
4. $R{-}O{-}O{-}C(=O){-}O{-}Q\rightarrow R{-}O^{\bullet}+{}^{\bullet}O{-}C(=O){-}O{-}Q$
5. ${}^{\bullet}O{-}C(=O){-}O{-}Q\rightarrow CO_2+{}^{\bullet}O{-}Q$


逐步映射记录：

1.（原步1）`COC(=O)CCCCC(=O)OCCCCO[C:13](=O)CCCCC(=O)OC → [CH2]CCCC(=O)OC + COC(=O)CCCCC(=O)OCCCCO[C:13]=O`  
   sigma homolysis；ΔH≈+348 kJ/mol；不吸光。
2.（原步2）`O=O + COC(=O)CCCCC(=O)OCCCCO[C:13]=O → COC(=O)CCCCC(=O)OCCCCO[C:13](=O)O[O]`  
   radical addition to pi bond；ΔH≈-103 kJ/mol；不吸光。
3.（原步3）`[CH2]CCCC(=O)OC + COC(=O)CCCCC(=O)OCCCCO[C:13](=O)O[O] → COC(=O)CCCCOO[C:13](=O)OCCCCOC(=O)CCCCC(=O)OC`  
   radical recombination；ΔH≈-261 kJ/mol；不吸光。
4.（原步4）`COC(=O)CCCCOO[C:13](=O)OCCCCOC(=O)CCCCC(=O)OC → COC(=O)CCCC[O] + COC(=O)CCCCC(=O)OCCCCO[C:13]([O])=O`  
   sigma homolysis；ΔH≈+146 kJ/mol；不吸光。
5.（原步5）`COC(=O)CCCCC(=O)OCCCCO[C:13]([O])=O → O=[C:13]=O + COC(=O)CCCCC(=O)OCCCC[O]`  
   beta scission；ΔH≈-137 kJ/mol；不吸光。

## 4. AA 羰基：暗反应，O₂参与前体反应但未供氧

来源 `pbat_AA_carbonyl_revised.json` / `carbonyl`，记录 4；状态：规则候选；势垒和动力学待比较。
吸光 **0次**；O₂参与 **1次**、净消耗 **1个**；净键能估算 **+152 kJ/mol**。
CO₂来源：[{"C_map": 13, "C_role": "inner_A_carbonyl", "O_maps": [14, 22]}]。
O₂ 参与所列目标前体的分子级依赖链，CO₂ 的两个氧均来自初始聚合物片段；具体作用见步骤。
原记录 3步/0次吸光；去回环后 3步/0次；因果子路径 3步/0次，对应原步号 [1, 2, 3]。

局部图式：$R$、$Q$仅代表该已生成结构中羰基两侧的剩余片段。

1. $R{-}C(=O){-}O{-}CH_2{-}CH_2{-}Q\rightarrow R{-}C(=O)OH+CH_2{=}CH{-}Q$
2. $R{-}C(=O)OH\rightarrow R^{\bullet}+{}^{\bullet}C(=O)OH$
3. ${}^{\bullet}C(=O)OH+O_2\rightarrow CO_2+HO_2^{\bullet}$


逐步映射记录：

1.（原步1）`COC(=O)CCCCC(=O)OCCCCO[C:13](=O)CCCCC(=O)OC → C=CCCOC(=O)CCCCC(=O)OC + COC(=O)CCCC[C:13](=O)O`  
   closed-shell six-center elimination；ΔH≈+42 kJ/mol；不吸光。
2.（原步2）`COC(=O)CCCC[C:13](=O)O → [CH2]CCCC(=O)OC + O=[C:13]O`  
   sigma homolysis；ΔH≈+348 kJ/mol；不吸光。
3.（原步3）`O=O + O=[C:13]O → O=[C:13]=O + [O]O`  
   disproportionation / open-shell pi H acceptor；ΔH≈-238 kJ/mol；不吸光。

## 5. AA 羰基：吸光，O₂参与前体反应但未供氧

来源 `pbat_AA_carbonyl_revised.json` / `carbonyl`，记录 29；状态：规则候选；势垒和动力学待比较。
吸光 **1次**；O₂参与 **1次**、净消耗 **1个**；净键能估算 **+152 kJ/mol**。
CO₂来源：[{"C_map": 13, "C_role": "inner_A_carbonyl", "O_maps": [14, 22]}]。
第 2 步的初始吸光位点（元素、映射号、结构角色）：[{"element": "C", "map": 13, "role": "inner_A_carbonyl"}, {"element": "O", "map": 22, "role": "BDO_right_ester_oxygen"}]。
O₂ 参与所列目标前体的分子级依赖链，CO₂ 的两个氧均来自初始聚合物片段；具体作用见步骤。
原记录 5步/2次吸光；去回环后 5步/2次；因果子路径 4步/1次，对应原步号 [1, 3, 4, 5]。
剔除原步号 [2]（其中吸光1次、O₂消耗事件0次）；这些步骤未进入所列 CO₂ 的分子级依赖链。

局部图式：$R$、$Q$仅代表该已生成结构中羰基两侧的剩余片段。

1. $R{-}C(=O){-}O{-}CH_2{-}CH_2{-}Q\rightarrow R{-}C(=O)OH+CH_2{=}CH{-}Q$
2. $R{-}C(=O)OH+h\nu\rightarrow R{-}C^{\bullet}(O^{\bullet})OH$
3. $R{-}C^{\bullet}(O^{\bullet})OH\rightarrow R^{\bullet}+{}^{\bullet}C(=O)OH$
4. ${}^{\bullet}C(=O)OH+O_2\rightarrow CO_2+HO_2^{\bullet}$


逐步映射记录：

1.（原步1）`COC(=O)CCCCC(=O)OCCCCO[C:13](=O)CCCCC(=O)OC → C=CCCOC(=O)CCCCC(=O)OC + COC(=O)CCCC[C:13](=O)O`  
   closed-shell six-center elimination；ΔH≈+42 kJ/mol；不吸光。
2.（原步3）`COC(=O)CCCC[C:13](=O)O → COC(=O)CCCC[C:13]([O])O`  
   carbonyl diradical excitation；ΔH≈+387 kJ/mol；**吸光1次**。
   吸光后初始局域双自由基画法：`COC(=O)CCCC[C:13]([O])O`；后续可用共振等价画法。
3.（原步4）`COC(=O)CCCC[C:13]([O])O → [CH2]CCCC(=O)OC + O=[C:13]O`  
   beta scission；ΔH≈-39 kJ/mol；不吸光。
4.（原步5）`O=O + O=[C:13]O → O=[C:13]=O + [O]O`  
   disproportionation / open-shell pi H acceptor；ΔH≈-238 kJ/mol；不吸光。

## 6. AT A侧羰基：吸光参考

来源 `pbat_AT_paths.json` / `carbonyl`，记录 2；状态：规则候选；势垒和动力学待比较。
吸光 **1次**；O₂参与 **0次**、净消耗 **0个**；净键能估算 **+211 kJ/mol**。
CO₂来源：[{"C_map": 3, "C_role": "inner_A_carbonyl", "O_maps": [4, 23]}]。
第 1 步的初始吸光位点（元素、映射号、结构角色）：[{"element": "C", "map": 3, "role": "inner_A_carbonyl"}, {"element": "O", "map": 4, "role": "inner_A_carbonyl_oxygen"}]。
所列生成序列中 O₂ 未参与。
原记录 3步/1次吸光；去回环后 3步/1次；因果子路径 3步/1次，对应原步号 [1, 2, 3]。

局部图式：$R$、$Q$仅代表该已生成结构中羰基两侧的剩余片段。

1. $R{-}C(=O){-}O{-}Q+h\nu\rightarrow R{-}C^{\bullet}(O^{\bullet}){-}O{-}Q$
2. $R{-}C^{\bullet}(O^{\bullet}){-}O{-}Q\rightarrow R^{\bullet}+{}^{\bullet}C(=O){-}O{-}Q$
3. ${}^{\bullet}C(=O){-}O{-}Q\rightarrow CO_2+Q^{\bullet}$


逐步映射记录：

1.（原步1）`COC(=O)CCCC[C:3](=O)OCCCCOC(=O)c1ccc(C(=O)OC)cc1 → COC(=O)CCCC[C:3]([O])OCCCCOC(=O)c1ccc(C(=O)OC)cc1`  
   carbonyl diradical excitation；ΔH≈+387 kJ/mol；**吸光1次**。
   吸光后初始局域双自由基画法：`COC(=O)CCCC[C:3]([O])OCCCCOC(=O)c1ccc(C(=O)OC)cc1`；后续可用共振等价画法。
2.（原步2）`COC(=O)CCCC[C:3]([O])OCCCCOC(=O)c1ccc(C(=O)OC)cc1 → [CH2]CCCC(=O)OC + COC(=O)c1ccc(C(=O)OCCCCO[C:3]=O)cc1`  
   beta scission；ΔH≈-39 kJ/mol；不吸光。
3.（原步3）`COC(=O)c1ccc(C(=O)OCCCCO[C:3]=O)cc1 → O=[C:3]=O + [CH2]CCCOC(=O)c1ccc(C(=O)OC)cc1`  
   beta scission；ΔH≈-137 kJ/mol；不吸光。

## 7. TT T侧羰基：暗反应参考

来源 `pbat_TT_carbonyl_revised.json` / `carbonyl`，记录 0；状态：规则候选；势垒和动力学待比较。
吸光 **0次**；O₂参与 **0次**、净消耗 **0个**；净键能估算 **+211 kJ/mol**。
CO₂来源：[{"C_map": 3, "C_role": "inner_T_carbonyl", "O_maps": [4, 25]}]。
所列生成序列中 O₂ 未参与。
原记录 2步/0次吸光；去回环后 2步/0次；因果子路径 2步/0次，对应原步号 [1, 2]。
待审查：芳香／共轭稳定化修正缺失；起始为热均裂，未估算活化势垒。

局部图式：$R$、$Q$仅代表该已生成结构中羰基两侧的剩余片段。

1. $R{-}C(=O){-}O{-}Q\rightarrow R^{\bullet}+{}^{\bullet}C(=O){-}O{-}Q$
2. ${}^{\bullet}C(=O){-}O{-}Q\rightarrow CO_2+Q^{\bullet}$


逐步映射记录：

1.（原步1）`COC(=O)c1ccc(C(=O)OCCCCO[C:3](=O)c2ccc(C(=O)OC)cc2)cc1 → [CH2]CCCOC(=O)c1ccc(C(=O)OC)cc1 + COC(=O)c1ccc([C:3]([O])=O)cc1`  
   sigma homolysis；ΔH≈+358 kJ/mol；不吸光。
2.（原步2）`COC(=O)c1ccc([C:3]([O])=O)cc1 → O=[C:3]=O + COC(=O)c1cc[c]cc1`  
   beta scission；ΔH≈-147 kJ/mol；不吸光。
   芳香／共轭能修正待定；此数值不能用于证明该步优先。

## 8. TT T侧羰基：吸光参考

来源 `pbat_TT_carbonyl_revised.json` / `carbonyl`，记录 5；状态：规则候选；势垒和动力学待比较。
吸光 **1次**；O₂参与 **0次**、净消耗 **0个**；净键能估算 **+211 kJ/mol**。
CO₂来源：[{"C_map": 3, "C_role": "inner_T_carbonyl", "O_maps": [4, 25]}]。
第 1 步的初始吸光位点（元素、映射号、结构角色）：[{"element": "C", "map": 1, "role": "outer_T_carbonyl"}, {"element": "O", "map": 2, "role": "outer_T_carbonyl_oxygen"}]。
**初始吸光羰基与 CO₂ 来源碳不同；后续关联涉及反应与共振，不能把目标碳写成直接吸光。**
所列生成序列中 O₂ 未参与。
原记录 3步/1次吸光；去回环后 3步/1次；因果子路径 3步/1次，对应原步号 [1, 2, 3]。
待审查：芳香／共轭稳定化修正缺失。

逐步映射记录：

1.（原步1）`COC(=O)c1ccc(C(=O)OCCCCO[C:3](=O)c2ccc(C(=O)OC)cc2)cc1 → COC(=O)C1=C[CH]C(=[C:3]([O])OCCCCOC(=O)c2ccc(C(=O)OC)cc2)C=C1`  
   carbonyl diradical excitation；ΔH≈+266 kJ/mol；**吸光1次**。
   吸光后初始局域双自由基画法：`CO[C]([O])c1ccc([C:3](=O)OCCCCOC(=O)c2ccc(C(=O)OC)cc2)cc1`；后续可用共振等价画法。
   芳香／共轭能修正待定；此数值不能用于证明该步优先。
2.（原步2）`COC(=O)C1=C[CH]C(=[C:3]([O])OCCCCOC(=O)c2ccc(C(=O)OC)cc2)C=C1 → COC(=O)c1ccc(C(=O)OCCCCO[C:3]=O)cc1 + COC(=O)c1cc[c]cc1`  
   beta scission；ΔH≈+82 kJ/mol；不吸光。
3.（原步3）`COC(=O)c1ccc(C(=O)OCCCCO[C:3]=O)cc1 → O=[C:3]=O + [CH2]CCCOC(=O)c1ccc(C(=O)OC)cc1`  
   beta scission；ΔH≈-137 kJ/mol；不吸光。

## 9. 丁二醇主链碳：探索性候选

来源 `pbat_AT_BDO_neutral_paths.json` / `BDO`，记录 0；状态：规则候选；势垒和动力学待比较。
吸光 **0次**；O₂参与 **1次**、净消耗 **1个**；净键能估算 **-86 kJ/mol**。
CO₂来源：[{"C_map": 25, "C_role": "BDO_alpha_O", "O_maps": [0, 23]}]。
O₂ 参与所列前体反应，且其氧进入 CO₂。
原记录 5步/0次吸光；去回环后 5步/0次；因果子路径 5步/0次，对应原步号 [1, 2, 3, 4, 5]。

逐步映射记录：

1.（原步1）`O=O + COC(=O)CCCCC(=O)O[CH2:25]CCCOC(=O)c1ccc(C(=O)OC)cc1 → [O]O + COC(=O)CCCCC(=O)O[CH:25]CCCOC(=O)c1ccc(C(=O)OC)cc1`  
   open-shell pi H abstraction；ΔH≈+207 kJ/mol；不吸光。
2.（原步2）`[O]O + COC(=O)CCCCC(=O)O[CH:25]CCCOC(=O)c1ccc(C(=O)OC)cc1 → COC(=O)CCCCC(=O)O[CH:25]([O])CCCOC(=O)c1ccc(C(=O)OC)cc1 + [OH]`  
   peroxide oxygen transfer；ΔH≈-117 kJ/mol；不吸光。
3.（原步3）`COC(=O)CCCCC(=O)O[CH:25]([O])CCCOC(=O)c1ccc(C(=O)OC)cc1 → COC(=O)CCCCC(=O)O[CH:25]=O + [CH2]CCOC(=O)c1ccc(C(=O)OC)cc1`  
   beta scission；ΔH≈-39 kJ/mol；不吸光。
4.（原步4）`COC(=O)CCCCC(=O)O[CH:25]=O + [CH2]CCOC(=O)c1ccc(C(=O)OC)cc1 → COC(=O)CCCCC(=O)O[C:25]=O + CCCOC(=O)c1ccc(C(=O)OC)cc1`  
   H atom abstraction；ΔH≈+0 kJ/mol；不吸光。
5.（原步5）`COC(=O)CCCCC(=O)O[C:25]=O → O=[C:25]=O + COC(=O)CCCC[C]=O`  
   beta scission；ΔH≈-137 kJ/mol；不吸光。

## 10. 芳环碳：探索性候选

来源 `pbat_AT_paths.json` / `aryl`，记录 0；状态：规则候选；势垒和动力学待比较。
吸光 **0次**；O₂参与 **1次**、净消耗 **1个**；净键能估算 **-138 kJ/mol**。
CO₂来源：[{"C_map": 20, "C_role": "aryl_CH", "O_maps": [0, 0]}]。
O₂ 参与所列前体反应，且其氧进入 CO₂。
原记录 6步/0次吸光；去回环后 6步/0次；因果子路径 6步/0次，对应原步号 [1, 2, 3, 4, 5, 6]。
待审查：芳香／共轭稳定化修正缺失；旧结果含共振净改键，未单独记录真实反应中心；存在单中心多自由基电子，电子态待验证；存在小环或桥环，未计环张力及构型约束；起始为热均裂，未估算活化势垒。

逐步映射记录：

1.（原步1）`COC(=O)CCCCC(=O)OCCCCOC(=O)c1ccc(C(=O)OC)[cH:20]c1 → [CH]=C(C=CC(C(=O)OC)=[CH:20])C(=O)OCCCCOC(=O)CCCCC(=O)OC`  
   sigma homolysis；ΔH≈+348 kJ/mol；不吸光。
   芳香／共轭能修正待定；此数值不能用于证明该步优先。
2.（原步2）`O=O + [CH]=C(C=CC(C(=O)OC)=[CH:20])C(=O)OCCCCOC(=O)CCCCC(=O)OC → [CH]=C(C=CC(C(=O)OC)=[CH:20]O[O])C(=O)OCCCCOC(=O)CCCCC(=O)OC`  
   radical addition to pi bond；ΔH≈-103 kJ/mol；不吸光。
3.（原步3）`[CH]=C(C=CC(C(=O)OC)=[CH:20]O[O])C(=O)OCCCCOC(=O)CCCCC(=O)OC → [CH]C(=CC=C(C(=O)OC)[CH:20]1OO1)C(=O)OCCCCOC(=O)CCCCC(=O)OC`  
   radical addition to pi bond；ΔH≈+5 kJ/mol；不吸光。
4.（原步4）`[CH]C(=CC=C(C(=O)OC)[CH:20]1OO1)C(=O)OCCCCOC(=O)CCCCC(=O)OC → C=C(C=CC(C(=O)OC)=[C:20]1OO1)C(=O)OCCCCOC(=O)CCCCC(=O)OC`  
   disproportionation / radical H acceptor；ΔH≈-266 kJ/mol；不吸光。
5.（原步5）`C=C(C=CC(C(=O)OC)=[C:20]1OO1)C(=O)OCCCCOC(=O)CCCCC(=O)OC → [CH2]C(=CC=C(C(=O)OC)[C:20]([O])=O)C(=O)OCCCCOC(=O)CCCCC(=O)OC`  
   sigma homolysis；ΔH≈+25 kJ/mol；不吸光。
6.（原步6）`[CH2]C(=CC=C(C(=O)OC)[C:20]([O])=O)C(=O)OCCCCOC(=O)CCCCC(=O)OC → O=[C:20]=O + [CH2]C(=CC=[C]C(=O)OC)C(=O)OCCCCOC(=O)CCCCC(=O)OC`  
   beta scission；ΔH≈-147 kJ/mol；不吸光。

完整规则回放、原子及映射守恒、净键能求和和吸光资格已对以上展示路径核查。
两分子O₂、局部截断和束宽都是搜索预算；无结果不等于物理禁止。
