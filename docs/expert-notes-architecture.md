# Expert Notes architecture

Expert Notes follows the PAGenT main loop: the model is trusted to answer, call tools, or change the draft, and the tool layer checks facts only. Receipts state facts and never tell the model what to do.

![Expert Notes architecture](expert-notes-architecture.svg)

## State

- **Saved notes** live on disk (`expert_notes.json`). They change only when the user clicks 确认写入.
- **Working draft**: one per dialog, held in memory by the page and sent with each turn. It starts as a copy of the saved notes. 放弃 drops it and saves nothing.
- Every model input labels both explicitly: `【已写入的笔记】` and `【当前草稿】`, each with its Chinese and English counts against the limits (1500 characters, 1000 words, counted separately).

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

## Main session: isolated reviewer

When the saved notes are on, a PAGenT session takes a snapshot of them. The snapshot is injected into the main model's system prompt, and it is given to an isolated reviewer:

- Every step the main model submits with `check_steps` is first checked against the rules. A rejected step gets its receipt at once and is not reviewed.
- A step that passes its rule waits for `decide_rearrangement`. The review runs only when that decision is accepted, on the step's final structure after it, and before the step's receipt goes back. A rejected decision is not reviewed. The reviewer sees the material pool and the accepted path as they stood before the step. The reviewer uses the same connection, model, reasoning effort and extra body as the main model. Its one tool, `check_alternative`, is a read-only dry run of the `check_steps` engine check (same `rule_id` and `atom_roles`) on a copy of the pre-step session, at most 6 calls; it may object only with an alternative that passed, and a 7th call ends the review with no objection. Its dry runs, reasoning and reply are kept in the journal entry (`expert_notes_review_record`) and in `decisions.jsonl` (`expert_notes_review`), not in the main model's receipt.
- Each review starts from a brand-new messages list: a system line, then the notes in the session language, the conversation (the user's messages and the assistant's visible text replies, in order, labelled; no tool calls, tool results or reasoning), the accepted path, the new step as mapped reactant >> product SMILES with its rule id, and the main model's `justification` from `decide_rearrangement` (or none). It never sees the main model's other messages or reasoning, or any earlier review.
- The review creates no session, task or sidebar entry, and its streaming is not shown in the main conversation.
- The review gates the step. A reply of only 无异议 / No objection accepts it. Any other reply rejects it: the receipt is `status: rejected`, `reason_code: expert_notes_review`, with the reply verbatim in `expert_notes_review`, headed 【专家笔记审查：打回】 / [Expert-notes review: rejected]. The pool, the exploration log and n are unchanged and no step is left waiting. A failed review call rejects the step the same way, with the error text.
- After a rejection the main model either follows the note, or resubmits the step with `check_steps` and gives its chemical reason in `justification` on `decide_rearrangement`. The reviewer passes the step when the user in [Conversation] explicitly asks to follow another pathway, to use textbook or standard rules, to relax the notes or to let the step pass, or when the justification is chemically sound.
- Stopping the turn during a review stops the review call too; the stopped call gets an `interrupted` receipt, so the next message neither reruns the review nor leaves a tool call without its result.
- With the notes off or empty, no review call is made and the receipt is unchanged.
