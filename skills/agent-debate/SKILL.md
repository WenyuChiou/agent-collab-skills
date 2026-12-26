---
name: agent-debate
description: Use when a consequential decision has two plausible, materially different options and you are about to pick one. Runs two opposed reviewers on the same evidence with a stated round cap, then hands the human a synthesis that names the deciding evidence.
---

# agent-debate

A bounded adversarial review of one consequential trade-off. Debate makes the
evidence visible to the decision maker; it does not settle truth by vote and
does not authorize implementation.

## Use only when

- both options are plausible and materially different;
- the decision is consequential enough to justify two independent reviewers;
- identifiable evidence could inform or falsify each side.

Do not debate a factual question that a direct check can settle, a naming
preference, or a decision an authorized human already made.

## Setup

1. Write one evidence packet: the decision and who owns it, the two
   positions as testable statements, shared evidence paths, and the criteria
   for judging. Template: [references/debate_protocol.md](references/debate_protocol.md).
2. Check that both reviewers are authorized to receive the packet and access
   its sources. Use only necessary material. Keep restricted data local.
   Require review capability under current host policy and explicit choices.
3. State the authorized round cap before launch. Track remaining rounds
   across resumes and stop when exhausted. In v2, `max_cycles` is a per-slice
   checkpoint boundary. Advancing never renews debate rounds or goal limits.
   In harness mode evaluate before each spawn and after every cycle. Require
   `continue` and `spawn_allowed=true` to launch.
4. Launch two independent read-only `reviewer` lanes with the same packet,
   in parallel only within capacity. Each presents the strongest evidence for
   one position. If the cap permits a rebuttal, address the opposing case.
5. A reviewer that changes its conclusion says so plainly; do not simulate
   disagreement.

## Synthesis

Both reviews are required. If either is missing or lacks usable evidence,
label the debate incomplete and defer the recommendation. Surface verified
facts and the missing check. Never describe a single review as agreement.
Lead with the decision, decisive evidence and unresolved trade-off. Keep
the detailed comparison available for the authorized decision maker.

The primary-agent, or a separate `synthesizer` with no search tools, writes:

- agreed facts, with evidence;
- contested claims, with the evidence on each side;
- missing or failed reviewer outputs (recorded, never invented);
- a recommendation, how uncertain it is, and what finding would change it;
- the pending human decision: approve, decline, or revise.

Nothing is implemented and no canonical memory changes until the human
decides. If the outcome is worth keeping, write a memory proposal as described
in `agent-context-budget`.

## Prohibitions

- No majority vote as evidence or acceptance.
- No silent retry, model switch, context discard, or invented missing side.
- No source edits, commits, merges, or pushes during the debate.
- No direct write to canonical memory.
