# Scenario-to-skill routing

Route by collaboration need, not by provider name.

| Scenario | Skill | Evidence produced |
|---|---|---|
| About to run two or more subagents, workflow lanes, or delegates on one goal | `agent-task-splitter` | lane table and capped briefs (native); schema-v2 plan and task packets (harness) |
| Launching parallel or background lanes, handling a signed human gate or preparing a large handoff | `agent-task-splitter` ([context budget](../skills/agent-task-splitter/references/context-budget.md)) | capped returns, primer, checkpoint handoff |
| A durable decision may be useful later | `agent-task-splitter` ([context budget](../skills/agent-task-splitter/references/context-budget.md), Durable decisions) | memory proposal, never a direct canonical write |
| An unattended multi-cycle loop under a configured policy | `agent-task-splitter` ([harness loop](../skills/agent-task-splitter/references/harness-loop.md)) | cycle evidence and PolicyDecision |
| A consequential trade-off has two plausible positions | `agent-acceptance-gate` ([debate](../skills/agent-acceptance-gate/references/debate.md)) | opposed reviews and a pending human decision |
| Combining independent reviews or lane output, or preparing to commit locale variants, catalog entries or frontier-model benchmark, release date or license claims | `agent-acceptance-gate` | concise verdict and evidence, with an immutable record in harness mode |

The five skill names used before this change are listed with their new places
in the [changelog](../CHANGELOG.md).

## Role adapters

The public plan chooses a role:

- `primary-agent`
- `delegated-executor`
- `reviewer`
- `synthesizer`

The host maps roles to supported runtimes. Adapter configuration may include a
provider or model, but the public plan does not. Missing adapters are explicit
blockers; the harness does not silently switch models.

## Direct work versus collaboration

Use direct work for a single bounded action with no retry loop, independent
review, or resume requirement. In-session collaboration normally uses native
mode. See [when to invoke](when-to-invoke.md) for the harness triggers.

For open-ended research, let the researcher return prose and sources. Use a
no-tool synthesizer afterward if a structured packet is needed. Do not force
deep structured output on the same agent that is exploring sources.
