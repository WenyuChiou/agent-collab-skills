# Agent Collab Skills

> [繁體中文](README.zh-TW.md) · [Public harness contract](docs/public-harness-contract.md) · [Native lanes](docs/native-lanes.md) · [0.6 migration](docs/migration-0.6.md) · [0.5 migration](docs/migration-0.5.md) · [0.4 migration](docs/migration-0.4.md)

Provider-neutral multi-agent collaboration skills plus an optional, standard-library-first Python harness (`agent-collab-harness`) for bounded, resumable, human-authorized work.

Instead of replacing your host runtime (Claude Code or Antigravity IDE), Agent Collab adds portable coordination roles, context caps, adversarial debate, acceptance gates, and auditable policy checkpoints on top.

## Architecture

```mermaid
flowchart LR
    H[Human decision owner] --> P[Primary agent]
    P --> S[Task splitter]
    S --> E[Delegated executor]
    S --> R[Reviewer]
    E --> C[Task checkpoint]
    R --> C
    C --> Y[Canonical policy evaluation]
    Y -->|continue| S
    Y -->|checkpoint| P
    Y -->|stop| Q{Stop scope}
    Q -->|action| X[Diagnose or wait]
    Q -->|goal| B[Explicit blocker]
    E --> O[Acceptance gate: reconcile]
    R --> O
    O --> A[Acceptance evidence]
    A --> H
    H -->|approve / decline / revise| D[Append-only human decision]
```

## Skills

Each skill triggers on a concrete coordination situation:

| Skill | Use when | Responsibility |
|---|---|---|
| `agent-task-splitter` | Running 2+ subagents, workflow lanes, or delegates on one goal | Build one lane table with role, model tier, disjoint write scopes, bounded briefs, and merge verification before launch. |
| `agent-context-budget` | Launching parallel lanes or returning large outputs/handoffs | Cap inline returns (summary inline, detail by path), follow host routing and explicit model choices, and record durable decisions as proposals. |
| `agent-debate` | A consequential decision has two plausible options | Run two opposed reviewers on the same evidence with an explicit round cap; send synthesis to the human (never decide truth by vote). |
| `agent-acceptance-gate` | Combining independent reviews or delegated results, or preparing to commit or push locales, catalogs or frontier-model claims | Show PASS / CONDITIONAL PASS / FAIL, the decisive evidence and any open issue. Retain failures and detailed checks in the review record. |

Before delegating, check which materials each recipient may access. A missing
required reviewer blocks the claim. If only an optional review is missing, the
best possible verdict is CONDITIONAL PASS.

Legacy redirect stubs (removed in `0.7.0`, see [0.6 migration](docs/migration-0.6.md)):
`agent-output-reconciler` → `agent-acceptance-gate`; `agent-shared-memory` → `agent-context-budget`; `agent-plan-act-reflect` → deprecated into `agent-context-budget`.

## Quick install

```bash
claude plugin marketplace add WenyuChiou/agent-collab-skills
claude plugin install agent-collab-workspace@agent-collab-skills
```

Or run `scripts/install-all.sh` / `scripts/install-all.ps1`. Optionally pair with [`aim-higher`](https://github.com/WenyuChiou/aim-higher) (`claude plugin install aim-higher@agent-collab-skills`) for pre-registered outcome benchmarks.

## Native mode and harness mode

- **Native mode (default):** When all lanes run in one interactive host session (Claude Code `Agent` / `Worktree`, or Antigravity IDE `/swarm` / `invoke_subagent`), lane tables and briefs live in conversation and nothing is written to `.coord/`. See [Native lanes](docs/native-lanes.md) (including repo-root `/swarm` isolation rules).
- **Harness mode:** Activates when work spans sessions/tools (`codex-delegate`, `antigravity-delegate`), runs unattended, needs resume after interruption, or sets `AGENT_COLLAB_POLICY` (unreadable policies always fail closed).

## Public harness package

Distribution: `agent-collab-harness` · Import: `agent_collab_harness` · CLI: `agent-collab`

```bash
python -m pip install agent-collab-harness
agent-collab policy validate --policy "$AGENT_COLLAB_POLICY" --json
agent-collab checkpoint validate --checkpoint .coord/checkpoint.json --json
agent-collab policy evaluate --policy "$AGENT_COLLAB_POLICY" --checkpoint .coord/checkpoint.json --json
agent-collab doctor --json
```

<details>
<summary>Opt-in v2 goal slices, checkpoint migration & HMAC human authorization details</summary>

```bash
agent-collab checkpoint migrate \
  --checkpoint .coord/checkpoint-v1.json \
  --policy .coord/policy-v2.json \
  --metadata .coord/migration-request.json \
  --output .coord/checkpoint-v2.json
agent-collab checkpoint advance \
  --checkpoint .coord/checkpoint-v2.json \
  --policy .coord/policy-v2.json \
  --request-id stable-transition-id \
  --expected-sha256 RAW_FILE_SHA256
```

- **Standard-library runtime:** Strict JSON policies (`.yaml` accepted only if valid JSON). Unreadable configured policies fail closed.
- **Budget selection:** `AGENT_COLLAB_POLICY` picks the single budget source (also accepts `${CODEX_HOME}/portable-harness/policies/agent-budget.yaml`).
- **HMAC-bound human decisions:** Human decisions bind to action hashes via `AGENT_COLLAB_HUMAN_KEYS_JSON` and pre-pinned digests under `human_authorization.key_hashes` (unauthenticated edits and legacy portable v1 policies without explicit trust roots fail closed for human records). See [0.5 migration guide](docs/migration-0.5.md).

</details>

## Role contract

Plans use four public roles while keeping provider/model selection inside host adapters:

- `primary-agent`: owns the plan, checkpoint, and human handoff.
- `delegated-executor`: performs a bounded task inside a disjoint write scope.
- `reviewer`: independently verifies evidence, diffs, and risks.
- `synthesizer`: structures completed inputs without inventing missing work.

## Scratch, evidence, and memory

`.coord/` and `.ai/` are ignored scratch directories by default. Promote only resume-critical checkpoints, shipping artifacts, or immutable acceptance evidence. Memory is proposal-only; promoting, superseding, or deleting canonical append-only records requires a recorded human decision.

## Development

```bash
python -m pip install -e .
python -m pytest -q
python scripts/check_skill_contracts.py
agent-collab doctor --json
```

Contract and release rules live in [CONTRIBUTING.md](CONTRIBUTING.md).
