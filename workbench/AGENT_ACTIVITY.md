# Agent activity / 对话动态反馈

研究对话展示真实模型与工具事件：连接等待、思考更新、流式回复、工具准备、执行和返回。每次调用按稳定调用标识合并，显示中文或英文名称、状态、耗时及精简结果。错误和等待确认不会画成成功。未结束但进程已停止的调用显示中断。

模型实际返回的思考内容以独立折叠区呈现：流式时展开，完成后收起；用户手动选择展开状态会保留。普通回复按原文流式显示。历史未记录的思考和时间点不补造。原始工具参数、存储路径和API上下文不进入工具卡片。

状态使用克制的旋转、呼吸和文字流光；回复有流式光标，耗时逐秒更新。减少动态效果的系统偏好会禁用动画。用户向上翻阅时暂停跟随，并提供“返回最新输出”。搜索只展示实际展开数、候选数与已记录深度，不绘制假进度百分比。

## References

- [DeepSeek Harness client architecture](https://github.com/deepseek-ai/deepseek-harness/blob/master/packages/client/README.md): conversation and activity trajectory are separate, linked views.
- [AI Elements Reasoning](https://elements.ai-sdk.dev/components/reasoning): collapsible streaming reasoning and completed-state behaviour.
- [assistant-ui Tool UI](https://www.assistant-ui.com/docs/tools/tool-ui): explicit loading, result, error and user-interaction states.

These references guide presentation; PAGenT keeps its existing agent, persisted sessions and search engine. No external harness framework is installed.

## Validation

`test_agent_activity.py` checks actual stream ordering, thinking-text flushing, interrupted streams, public result facets, message times and phase-timer reset. `work/test_activity.mjs` checks stable activity records, completed/error/waiting states, interrupted display, bilingual labels and actual timestamp order. A real PMMA task-preparation request was run with the saved model configuration and stopped at task confirmation without executing search.

## One active turn per conversation
While a turn is running, chat submission and drawing edits are locked. No steer messages or follow-up queue are accepted. Stop and save interrupts the current turn; input reopens after completion or an explicit question. Drawing assistance displays the same actual activity stream in its modal; subsequent edits use the visible validated proposal. Chinese and English system prompts, tool descriptions and execution instructions follow the selected session language.
