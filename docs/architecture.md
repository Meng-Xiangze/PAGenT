# PAGenT 单模型工作台

[启动工作台](../README.md#quick-start) · [计算资料与本地运行指南](barrier-db-notes/flash-evidence.md) · [89 例离线复核](barrier-db-notes/flash-evidence.md#89-例离线验证)

想先看研究结果怎样生成，可以直接读第 1、4、6 图。想了解何时补算，可以看第 5、7、8 图。

## 01　从问题到结果

新研究先让 Flash 从题设登记材料和可观察的终点，不在首轮提示里放路线资料。建池后同一个模型才看到反应基元、启用的笔记和计算短表。状态引擎负责改变正式的反应记录。研究中随时可以留下待查问题。补算任务独立运行。

![单模型工作台的主路径与可选计算](architecture.svg)

## 02　探索与撤回

[会话实现](../mechanism_agent/polymer_mechanism_agent/session.py)保存操作顺序、调用编号和可恢复的状态。撤回已接受的某一步时，后续依赖它的步骤也不再属于当前路径。若第 n 步仍待定，`withdraw_steps(k=n)` 只丢弃该提议。

建池后传给执行阶段的是起始结构、假设、原题和当前状态。原始建池请求和回执留在日志中。模型用 `chain` 或 `formed` 指定结构，必要时再指定环的大小、环内路径及参与成环的起始基团。每个基团都要有原子进入同一个目标结构。题意转录仍可能出错，机理面板展示实际核验范围。

![步骤编号和撤回](architecture-explore-step.svg)

## 03　物料池

物料池给出可以使用的具体原子。是否允许继续补充某种物料由题设决定，不能把所有常见试剂都当作随时可取。完整池随最新快照给模型一次，历史操作仍可离线回放。“本次依据”列出当前路径补入的物料。供料是否符合题设由模型判断，需单独核对。

[重复单元与续链](../mechanism_agent/polymer_mechanism_agent/continuations.py)随物料池保存。链段断开或合并时，各片段会重新编号，端口仍记得自己接向哪里。终点检查只读相邻结构。若反应本身要用到相邻原子，需要先把它们明确写进物料池。

- **线性周期链**按声明的重复单元对齐两个切口。片段可以跨越单元，也可以在单元中间截断。反应窗口含局部自由基或电荷时，另写本体单元，避免把当前电子状态逐段复制。只读核验和从端口实际扩链使用同一份邻接。
- **无规共聚物和无规交联网络**优先使用已知的局部图。需要研究一种可能的环境时，可显式声明统计样本。[建图器](../mechanism_agent/polymer_mechanism_agent/sample_graph.py)把并入摩尔比、样本规模、主链布局和交联端口分开处理。允许闭环和多个独立团簇。给定配方、布局和种子后，先固定整张图，再选观察起点。
- **周期网络**给出完整单元，每个端口配对一次，并注明相邻单元的三维整数偏移。沿不同方向到达同一位置时共用同一个单元。用 `expand_chain` 指定一个开口，物料池会展开相邻单元，并一次接通它与池中所有已知邻居之间的续链键。

周期网络用网络编号和整数坐标区分单元。起始单元在原点，补入的独立网络另有编号。一次展开只分配一组新原子。涉及多个已断开的片段时，沿实际接通的边合并片段，保留原子编号和断键记录。未接通的端口继续指向各自的邻居。终点只为尚未展开的位置创建只读视图。

**统计样本的寿命长于一条反应路径。** 会话保存种子和所有端口的连接。物料池只保存已展开的单元及其真实原子。[扩链](../mechanism_agent/polymer_mechanism_agent/sampling.py)每次读取一个相邻单元，同时接通所有可见邻居。先走哪个端口、撤回到哪一步都不改变样本。终点可沿这张图只读核对。[输入和假设](barrier-db-notes/flash-evidence.md#无规材料的局部统计样本)

匹配依赖未给出的邻接时，面板显示“邻接信息不足”，保留路径供复核。已知连接与目标不符时显示“终点未满足”。两种情况都不确认路径。[测试与限制](barrier-db-notes/flash-evidence.md#终点检查的边界)

![物料池与快照](architecture-material-pool.svg)

## 04　提议与提交

[工具协议](../mechanism_agent/polymer_mechanism_agent/facade.py)将基元变换与电子重排分开。决定通过 `check_id` 绑定待定步。提交时核对电子账及产物配位。右侧机理图只显示保留步骤。交付时，`confirm_path` 按当前路径、终池和已登记目标检查版本，并调用[结构终点检查](../mechanism_agent/polymer_mechanism_agent/endpoints.py)。开放题单独标明未指定结构目标。

![临时产物和正式提交](architecture-reaction-tool.svg)

## 05　规则与化学判断

[十条内置基元](../workbench/polymer_pathway_ui/rule_library.json)描述图变化。[机理参考](../mechanism_agent/polymer_mechanism_agent/evidence_cards.json)按官能团反应组织。规则编号不足以指认文献模板。匹配反应和判断能否类比始终由模型完成，可能误判。[基元执行器](../mechanism/disk_backend/src/rule_object.py)核对给定角色和拓扑，调用[按原子编号改图](../mechanism/disk_backend/src/graph_edits.py)的操作，检查原子、电荷、电子和连通性。主流程不会调用旧路径枚举器。[过渡态拓扑与配位](../mechanism_agent/polymer_mechanism_agent/step_facts.py)只作为观察写入回执。

![拓扑基元和化学可比性](architecture-rule-format.svg)

### 电子态的核验边界

- 物料池分别保存氧分子的电子项和各原子的路易斯单电子数。环境输入的游离氧默认按三重态处理。新生成的氧若没有明确的电子项则记为未定。等价重画不会指定自旋，明确的单重态也不能用重排改写为三重态。暗条件下不能提交要求吸光的基元。上述记账不能推出两粒自由基的总自旋，也不能确定跨势能面概率。
- 同一反应物的竞争通道按电子态和能量参照分别记录在[资料库](barrier-db-notes/flash-evidence.md#同一对反应物的竞争通道)。单重态入口垒不能作为三重态反应几率的依据。引擎不会自动禁用某类复合或指定另一路线。
- [UKS 单物种极小点](../dft/README.md#开壳层极小点)使用计算任务显式指定的多重度。[轨道稳定性检查](../dft/README.md#轨道稳定性)与几何频率检查分开。结果进入本地资料库，不改变物料池或路径确认。
- 后续若支持光物理证据，可把吸光物种、指定的电子态标签、前后态、过程与出处作为某一步的附属记录，由当前路径决定其有效性。S₀ 与 S₁ 同为单重态，不能用多重度代替态标签。光照条件不指定吸光体。垂直激发能、弛豫能、态间转换与反应能垒分别记录，未知值留空。当前未实现一般激发态跟踪或非绝热动力学。

## 06　机理图与计算几何

[图形生成](../workbench/polymer_pathway_ui/transition_state.py)读取原子角色和键级差。[机理面板](../workbench/frontend/src/MechanismPanel.tsx)与模型读取同一组[引擎图注](../mechanism_agent/polymer_mechanism_agent/pathway.py)。图注对比反应前和重排后的原子与键，撤回后同步移除。[三维查看器](../workbench/frontend/src/Molecule3D.tsx)读取计算保存的原子坐标。两种图的证据强度不同。

![回执到机理图的流程](architecture-mechanism-figure-rebuild.svg)

## 07　笔记与证据快照

[笔记编辑](expert-notes-architecture.md)有独立的草稿和保存操作。普通研究没有额外的逐步审查调用。工作台的“本次依据”按原会话展示资料，标出最近一条回复提到的行号。提及行号不代表该文献已支持整条路线。

![专家笔记和计算短表怎样进入新会话](expert-notes-architecture.svg)

## 08　文献与本机队列

[模型工具](../mechanism_agent/polymer_mechanism_agent/evidence.py)和[工作台接口](../workbench/polymer_pathway_ui/research_library.py)使用同一份记录。[本地队列](../scripts/local_evidence.py)负责去重、领取和资源限额。[独立 DFT 模块](../dft/README.md)通过文件收取计算输入并返回结果，使用自己的 Python 环境。移除求解器后仍可独立搜索机理、记录缺口、提交请求。完整文献库供人查阅，模型只自动获得启用的短表。主模型能引用当前已提交的步骤或另提封端小模型。两种输入都来自同一套基元核验。程序独立找鞍点，核对虚频、双向 IRC 和端点键图。单虚频端点沿振型两向再优化，两边都须降能、稳定且保持同一键图。多分子端单列分离分子的能量参照。程序通过核验后按基元写入可检索的本机自算记录。模型读不到其他会话的问题、坐标或整条路线。文献线索仍待人工核实，系统短表独立维护。

[热化学模块](../dft/thermochemistry.py)在独立环境中从坐标、电子能和频率计算热力学总量，历史记录也走同一函数。文献按出处填值。两类记录共用[驻点能量表](barrier-db-notes/flash-evidence.md#能量列和条件与依据)，按各自温压和标准态解读。读取已入库的结果无需安装 PySCF。已核验反应的[统一查询](../mechanism_agent/polymer_mechanism_agent/evidence.py)用驻点原值计算两套参照下的正逆向能垒与反应量，供模型与工作台直接读取。

![文献缺口和本机计算](architecture-evidence.svg)
