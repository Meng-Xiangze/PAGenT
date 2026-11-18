# Agent activity

The conversation shows real model and tool events: waiting for a connection, thinking, streaming text, and a tool being prepared, run and returned. Calls that share an id are merged. Each card shows the name in the selected language, the status, the elapsed time and a short result. An error or a request for confirmation is not drawn as success. A call that never finished because the process stopped is marked interrupted.

Thinking text returned by the model sits in its own disclosure: open while it streams, closed when it finishes, and left as you set it. Ordinary replies stream as written. Missing historical thinking text and timestamps are not invented. Raw tool arguments, storage paths and API context stay off the tool card.

Status uses a small spinner and a streaming cursor. Elapsed time updates each second. A preference for reduced motion turns the animation off. Scrolling up pauses following and offers a return to the latest output. Search shows the real expansion count, candidate count and recorded depth, not a fake percent.

## References

- [DeepSeek Harness client architecture](https://github.com/deepseek-ai/deepseek-harness/blob/master/packages/client/README.md): conversation and activity trajectory are separate, linked views.
- [AI Elements Reasoning](https://elements.ai-sdk.dev/components/reasoning): collapsible streaming reasoning and completed-state behaviour.
- [assistant-ui Tool UI](https://www.assistant-ui.com/docs/tools/tool-ui): explicit loading, result, error and user-interaction states.

These references guide presentation. PAGenT keeps its own agent, saved sessions and search engine. No external harness framework is installed.

## Checks

`test_agent_activity.py` checks stream order, flushing of thinking text, interrupted streams, public result fields, message times and phase-timer reset. `work/test_activity.mjs` checks stable activity records, completed, error and waiting states, the interrupted display, labels in both languages, and timestamp order. A real PMMA task-preparation request was run with the saved model configuration and stopped at task confirmation without a search.
