---
name: agent-task-splitter
description: Use when about to run two or more subagents or delegate CLIs on one goal. Gives each lane its own files, model, check and short return, and fixes the merge step before launch. Not for research pipelines (.research, .paper, Zotero, NotebookLM).
---
# agent-task-splitter

This skill only plans: it launches no lane, commits nothing and edits no source. Doing it directly is the default. Split only when two or more pieces are independent and each has a checkable result; or when implementation and independent review must be separate lanes; not for a small change or a bug whose cause is unknown.

Before launch, write one line per lane: files it may write | files it must not touch | model (mechanical: cheap; judgment or review: strong; the host's policy and the user's choice come first) | runnable check | return (at most 10 lines plus paths).

- No file has two writers. A file every lane needs (index, exports, changelog) is yours: lanes return the line to add and you write it.
- Check that the recipient may see the brief and every file it can reach; never secrets. Otherwise hand over an approved extract or keep that lane local.
- Copy names, paths and field names verbatim into the brief, and say whether edits are required.
- Decide now who merges, in what order, and the command that checks the merged result.

When the lanes return, check them with agent-acceptance-gate. A lane never approves its own work.

Follow harness mode in the [full guide](references/full-guide.md) first when `AGENT_COLLAB_POLICY` is set, a loop runs unattended, the work spans sessions or tools, it must resume after an interruption, or a signed human gate is needed.
More detail when needed: the full guide (lane table, brief template, drift guards) and [context budget](references/context-budget.md) (return sizes, handoffs, durable decisions).
