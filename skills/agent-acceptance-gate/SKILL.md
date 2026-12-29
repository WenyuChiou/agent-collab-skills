---
name: agent-acceptance-gate
description: Use when about to commit or push work that came back from subagents, lanes or a delegate CLI, or a diff that touches two or more language versions of a file, adds catalog entries, or states a benchmark, date or license for a named AI model. Checks the claims against the files and returns PASS, CONDITIONAL PASS or FAIL.
---
# agent-acceptance-gate

Read-only: it gives a verdict and never commits, retries or fixes.

1. List every lane: done, missing, failed, timed out. A missing result is not a success.
2. For each lane, compare its report with the disk: files changed vs its allowed scope (anything outside is a finding); every file it had to change really changed; rerun the checks it says passed.
3. When they apply:
   - language versions of one file: compare numbers, units, links, commands and claims passage by passage, not just headings;
   - new catalog entries: link, name, license and counts come from the source;
   - a named model with a score, date or license: needs an official source you opened, otherwise that line fails.
4. Run the project's verification command once on the merged tree.
5. Report the verdict, then one line per finding: file, evidence, fix. PASS only when every check ran and passed. A required check or reviewer that did not run or finish is FAIL; only an optional one allows CONDITIONAL PASS. An unresolved contradiction that changes the conclusion is FAIL. FAIL means no commit until it is fixed.

Follow harness mode in the [full guide](references/full-guide.md) first when `AGENT_COLLAB_POLICY` is set, a loop runs unattended, the work spans sessions or tools, it must resume after an interruption, or a signed human gate is needed.
More detail when needed: the full guide (reviewer verdict table, acceptance record), the checklists in [presets](presets/) for the three cases in step 3, and [debate](references/debate.md) (two opposed reviewers for one decision).
