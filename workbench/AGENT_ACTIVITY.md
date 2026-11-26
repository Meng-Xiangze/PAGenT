# Agent activity

The conversation shows real model and tool events: waiting for a connection, thinking, streaming text, and each tool call as one row. The row uses the tool's real name, a short argument summary, the status and the duration. Each thinking block, tool call and assistant reply shows how long that event took. The duration is the recorded start and end, not a guess: under ten seconds it keeps one decimal (`8.4s`), under a minute it is whole seconds (`42s`), under an hour it is `3m 12s`, and beyond that `1h 05m 03s`. A block that is still running uses the current clock as its end. Expand it to read the input and the returned output. Calls that share an id are merged. A failed call is shown as failed, with the error, and a later retry is the next row. A call that never finished because the process stopped is marked interrupted. Consecutive thinking blocks with the same text are shown once.

Thinking text returned by the model sits in its own disclosure: open while it streams, closed when it finishes, and left as you set it. Ordinary replies stream as written. Missing historical thinking text and timestamps are not invented. API keys and filesystem paths are not copied into the expandable record. During a long search with no new expanded state, the row and the status strip keep an elapsed heartbeat.

Status uses a small spinner and a streaming cursor. Elapsed time updates each second. A preference for reduced motion turns the animation off. Scrolling up pauses following and offers a return to the latest output. Search shows the real expansion count, candidate count and recorded depth, not a fake percent.

## References

- [DeepSeek Harness client architecture](https://github.com/deepseek-ai/deepseek-harness/blob/master/packages/client/README.md): conversation and activity trajectory are separate, linked views.
- [AI Elements Reasoning](https://elements.ai-sdk.dev/components/reasoning): collapsible streaming reasoning and completed-state behaviour.
- [assistant-ui Tool UI](https://www.assistant-ui.com/docs/tools/tool-ui): explicit loading, result, error and user-interaction states.

These references guide presentation. PAGenT keeps its own agent, saved sessions and search engine. No external harness framework is installed.

## Checks

`test_agent_activity.py` checks stream order, flushing of thinking text, interrupted streams, public result fields, message times and phase-timer reset. `work/test_activity.mjs` checks stable activity records, completed, error and waiting states, the interrupted display, labels in both languages, and timestamp order. A real PMMA task-preparation request was run with the saved model configuration and stopped at task confirmation without a search.
