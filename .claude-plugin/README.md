# agent-collab-workspace plugin

This plugin exposes two provider-neutral collaboration skills:

- `agent-task-splitter`: fan-out planner (lane table, model tiers, disjoint
  scopes, capped returns, merge step)
- `agent-acceptance-gate`: reconcile lane output, run presets, verdict

The former context-budget and debate skills are reference pages inside these
two. `CHANGELOG.md` lists where every removed skill went.

Install from the marketplace:

```bash
claude plugin marketplace add WenyuChiou/agent-collab-skills
claude plugin install agent-collab-workspace@agent-collab-skills
```

The skill bundle describes behavior. Install the optional
`agent-collab-harness` Python distribution when the host needs executable policy
and checkpoint validation. Provider/model selection remains a host-adapter
concern and is not part of public task routing.

Coordination directories are scratch by default. Memory is proposal-only;
shipping and canonical writes remain human-authorized.
