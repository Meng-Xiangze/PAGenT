# Expert Notes architecture

Expert Notes follows the PAGenT main loop: the model is trusted to answer, call tools, or change the draft, and the tool layer checks facts only. Receipts state facts and never tell the model what to do.

![Expert Notes architecture](expert-notes-architecture.svg)

## State

- **Saved notes** live on disk (`expert_notes.json`). They change only when the user clicks 确认写入.
- **Working draft**: one per dialog, held in memory by the page and sent with each turn. It starts as a copy of the saved notes. 放弃 drops it and saves nothing.
- Every model input labels both explicitly: `【已写入的笔记】` and `【当前草稿】`, each with its Chinese and English counts against the limits (10000 characters, 10000 words, counted separately).

## Tools

- `web_search(query)`: the OpenAlex works API only. No key; `mailto` is optional. Results give title, authors, year, venue, DOI, abstract and the OpenAlex OA URL.
- `web_fetch(url)`: reads the open-access full text that OpenAlex names for a DOI (`best_oa_location.pdf_url`, else `best_oa_location.landing_page_url`, else `open_access.oa_url`). If OpenAlex names none, or it cannot be read, the receipt says so.
- `list_sessions` / `read_session`: the user's own task records.
- `write_draft(sections)`: replaces the working draft wholesale with the complete notes given. Sentences that keep their id or text keep their evidence.
- A turn has no tool-call cap. It ends when the model finishes. If the API rejects a request because the context is full, the turn ends and the page shows 上下文已满 with the API message. Nothing is truncated, summarized or compacted.
- HTTP 429 is retried once after the `Retry-After` it names (at most 10 s). If it still fails, the tool receipt states the HTTP status and Retry-After.

## Receipts

Every `write_draft` receipt carries:

- `status`: accepted or rejected.
- `reasons`: on rejection, every reason. A rejected write leaves the draft unchanged.
- `evidence_checks`: the Crossref and quote result for each new literature item.
- `draft`: the draft as it stands after the call, with Chinese and English counts against the limits.
- `saved`: the saved notes counts against the limits.

The dialog shows a rejected write as a failed tool call with its reasons, so a draft that did not change is never shown as a write that worked.

An over-limit draft is accepted. Its receipt states the counts, and the model decides whether and how to revise.

## Hard checks

The tool layer checks facts only, and only the evidence that is new in this write. Evidence already in the draft or the saved notes is not checked again:

- document shape;
- literature and personal evidence are not on the same sentence;
- a literature DOI exists in Crossref (Crossref only);
- a literature quote appears verbatim in the open-access full text read with `web_fetch` in this turn. If no OpenAlex OA text was read, the check fails and the receipt says the quote was not found in OA full text read this turn.

The page is the commit check: 确认写入 is enabled only when the current draft differs from the saved notes and is within both limits. This is recomputed from the current draft on every render.

## Commit and discard

- 确认写入 saves the current draft as the saved notes.
- 放弃 discards the draft; nothing is saved.

## Evidence rules

Literature first. Personal evidence only when no literature exists, never stacked with it, and never added automatically.

## Main session on this branch

New mechanism sessions take a bilingual snapshot of the enabled notes and, independently, the compact calculation table. Both go to the single proposing model. Local user notes take precedence over the bundled defaults. Changes made in the editor apply to future studies.

The engine checks the proposed transformation and the decision on its electronic state. There is no reviewer request or natural-language veto in that process. A saved historical receipt can still display its original reviewer text. The **Study sources** dialog reads the archived snapshot and marks reference IDs found in the latest assistant reply. It cannot infer why the model selected a mechanism.

[All diagrams](architecture.md) · [Evidence and local calculation guide](barrier-db-notes/flash-evidence.md)
