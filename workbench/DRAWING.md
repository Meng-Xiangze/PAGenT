# Hand drawing and collaborative editing / 手绘与协作

在新建研究中点击“绘制结构”，即可在画布上添加原子、键、环、侧基和交联键。默认自动补氢，普通绘制无需填写名称或建模表单。选中原子后，电荷、未配对电子、同位素和自动／手动补氢立即显示在画布旁；窄屏显示在画布下方。

“绘图助手”可从文字描述起画，或修改现有图。建议结构直接显示在原画布；采用后继续编辑，保留原图则撤销建议。启动协作、等待、追问和返回建议均留在绘图窗口内。窗口草稿在浏览器保存，结构、连接、修改版本及研究任务随会话保存。

续链标记代表省略的真实外部连接，不是原子。用户可手动配对，也可通过一句话让模型解析；缺少配对关系、共享外部单元或延伸方向时模型询问，不用材料名称猜网络。具有相同单元偏移的不同连接对共享同一个外部实例，展开时不复制该实例。实际支化或交联键直接画在单元内部；方向配对用于单元之间的续接。

起点可以是闭壳层、自由基或离子。自动补氢依据键级、电荷和指定的自由基数；手动模式精确采用用户氢数。端口占据连接价态，但不提供物料或补价氢。氢数与电子态矛盾时要求修正，不偷偷改变自由基或中和电荷。绘制的离子起点启用现有受限离子规则，不自动提供酸、碱或对离子。

确认结构后，agent使用绘制的真实分子或聚合物上下文构建任务；即使请求中提到已有材料简称，也不覆盖手绘结构。绘图与文字建模共用真实搜索、检查点和结果回放。

## English

Select **Draw structure** to add atoms, bonds, rings, branches and actual crosslinks. Hydrogens are automatic by default; names are optional. Selecting an atom directly shows charge, unpaired electrons, isotope and automatic/manual H controls beside the canvas (below it on narrow screens).

The drawing assistant accepts descriptions and edits. Proposals appear on the same canvas and require adoption. The editor remains open during assistance, questions and completion. Browser drafts, original documents, accepted edits, model inputs and task references are persisted.

Continuation markers specify omitted real bonds, not atoms or caps. Pairings can be supplied explicitly or interpreted by the agent from the user's description. Unclear connectivity produces a focused question. Multiple connections to an identical periodic exterior cell share one instance. Branches and crosslinks inside the drawn unit remain actual bonds.

Closed-shell molecules, radicals and ions are valid starting structures. Automatic H assignment respects charge and radicals; manual counts are not overwritten. Existing restricted ionic rules are enabled for charged drawn inputs without supplying missing reagents or counterions. Drawn chemistry is used directly by the generation kernel and its checkpoint/replay services.

## Verification

See `reports/drawing/summary.json` and `reports/drawing/tests.log`. The acceptance runner in this workspace is `python work/run_drawing_acceptance.py`; individual tests are `python -m unittest discover -s outputs/workbench/tests -p test_drawing.py -v` with the workbench/agent/kernel on PYTHONPATH. The drawing surface uses Ketcher 3.18.0 in local standalone mode, with standard selection, bond/chain/ring tools, clipboard, undo/redo, zoom and atom properties. Molfile and atom/bond records are cross-checked; ordinary stereochemistry and isotopes are retained. Query bonds and S-group repeat notation are not finite reactants. Polymer continuation uses PAGenT's explicit ports. An unresolved chiral centre at a continuation boundary requires a fully specified local neighbourhood. AI edits cannot discard specified stereochemistry. Ketcher's built-in tooltips retain its upstream language; PAGenT properties and workflow are bilingual.

## Editor references and licence

- [Ketcher](https://github.com/epam/ketcher), Apache-2.0, EPAM Systems, version pinned to 3.18.0.
- [Ketcher drawing help](https://github.com/epam/ketcher/blob/master/documentation/help.md).
- Compared with [JSME](https://jsme-editor.github.io/) and [Kekule.js](https://github.com/partridgejiang/Kekule.js).

The editor runs locally; drawing does not upload structures to an external editor service. AI assistance uses the separately configured model API.
