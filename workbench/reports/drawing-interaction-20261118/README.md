# Direct canvas editing and conversation continuity

18 November 2026

## Interaction

PAGenT now has one editable working canvas. A requested AI edit updates that canvas directly and can be undone. Closing the editor saves the drawing and returns to the conversation. There is no adopt/use/later sequence in the active workflow.

Incomplete connections, unsupported electronic annotations and chemical validation problems are retained with a conversational sketch. They do not prevent questions, repairs or work on a separately selected material. When a user requests search using `current`, the current structure is validated and snapshotted for that task. Existing research results retain their earlier structure versions. Explicit catalog material IDs select their own structures.

中文操作：**画或修改 → 继续编辑／撤销 → 返回对话**。未完成的图也可以返回交流；实际搜索使用当前图时再处理影响结构定义的问题。

## Concrete repairs

- RDKit's mapped wildcard molfile can encode a continuation port as `R` with explicit valence and an atom-map annotation. The Ketcher adapter restores only ports recorded as `*`, removes their display annotations, and preserves port IDs and pairings. Other atom mappings and isotopes remain intact.
- An AI editing tool completion is shown as a completed canvas update. Earlier completion records no longer remain in an awaiting-adoption state.
- Applying an edit updates the persistent working canvas. Undo, close and save are local actions and do not start a model request or search.
- Draft persistence and search input preparation have separate responsibilities. A problematic sketch can be retained without overwriting the last valid research model or its results.

## References used for the interaction revision

- [Ketcher API](https://github.com/epam/ketcher/blob/master/documentation/api.md): native structure interchange, change events and editor operations.
- [Anthropic, Building effective agents](https://www.anthropic.com/research/building-effective-agents): simple composable agent loops, explicit tool contracts and environmental feedback.
- [AI SDK, Tool calling](https://ai-sdk.dev/docs/ai-sdk-core/tools-and-tool-calling): model-selected calls, validated tool inputs, tool results and selectively requested approvals.

The interaction above is PAGenT's application of these patterns.

## Recorded checks

| Check | Result |
|---|---|
| Workbench Python regression suite | 164 passed in 193.580 s |
| Agent Python regression suite | 8 passed |
| Native structure interchange test | Passed: continuation round trip, graph, isotope and mapping preservation |
| Activity component test | Passed: completed drawing updates, retained clarification state and localized error messages |
| TypeScript and production build | Passed |
| Browser: complete periodic copolymer | Edited in Ketcher, returned to chat, saved with 2 ports and 1 connection pair |
| Browser: unpaired periodic sketch | Returned to chat and saved with 2 ports, 0 pairs and a recorded connectivity issue |
| Real saved-model interaction | 1 API request, 1 model-selected drawing call, direct alternating PS/PMMA canvas update |
| Browser: undo AI edit | Earlier canvas restored; API-request count remained 1 |

The real-model request was: “绘制PS与PMMA的单体单元交替共聚结构，两端用无限续链连接。” The tool chose ordered catalog units, produced a 17-atom display graph with two continuation ports and one pairing, and returned `drawing_working`. No pending proposal or search was created. The compact [receipt and mapped drawing](live-drawing.json) preserves the tool arguments and result. Browser checks used an isolated data directory.

Logs: [workbench suite](software-tests.log), [agent suite](agent-tests.log). The updated `frontend/test-ui.mjs` records the direct-canvas scenarios; the browser checks in this report were performed through direct UI interaction. Earlier release evidence remains under its original version.

Reproduce from the repository's installed environment:

```sh
python -B -m unittest discover -s workbench/tests -v
python -B -m unittest discover -s mechanism_agent/tests -v
cd workbench/frontend
npm ci
node test-drawing-native.mjs
node test-activity-ui.mjs
npm run build -- --manifest
```

![Real model-selected canvas update](live-canvas.jpg)
