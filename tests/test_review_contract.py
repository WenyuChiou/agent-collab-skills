"""Check the published skill contracts, without simulating reviewer behavior."""

import re
from pathlib import Path

import pytest


SKILLS = Path(__file__).resolve().parents[1] / "skills"
GATE = SKILLS / "agent-acceptance-gate"
SPLITTER = SKILLS / "agent-task-splitter"


def _text(path):
    return path.read_text(encoding="utf-8")


def _table(path, heading):
    lines = _text(path).split(f"| {heading} |", 1)[1].split("\n\n", 1)[0].splitlines()
    headers = [s.strip() for s in lines[0].strip("|").split("|")]
    rows = {}
    for line in lines[2:]:
        key, *values = (s.strip() for s in line.strip("|").split("|"))
        assert key and key not in rows
        rows[key] = dict(zip(headers, values, strict=True))
    return rows


def test_reviewer_failure_and_conflict_verdicts():
    outcomes = _table(GATE / "references/full-guide.md", "Review outcome")
    for event in ("Missing", "null", "failed", "declined", "cancelled",
                  "timed out", "Incomplete evidence", "Unresolved contradiction"):
        matches = [row for name, row in outcomes.items() if event in name]
        assert len(matches) == 1, event
        row = matches[0]
        assert row["Required reviewer"] == "FAIL"
        assert row["Optional reviewer"] == (
            "FAIL" if event == "Unresolved contradiction" else "CONDITIONAL PASS"
        )


def test_reconciliation_can_record_each_failure_without_collapsing_statuses():
    template = _text(GATE / "references/reconciliation_template.md")
    fields = dict(re.findall(r"^- \*\*(\w+):\*\* (.+)$", template, re.MULTILINE))
    assert {"required", "optional"} <= set(fields["Requirement"].split())
    assert set(fields["Status"].split(" / ")) == {
        "success", "degraded", "failed", "declined", "cancelled",
        "timeout", "missing", "null",
    }


def test_native_review_has_no_harness_prerequisites():
    modes = _table(GATE / "references/acceptance_checklist.md", "Mode")
    native = modes["Native"]["Required coordination inputs"].lower()
    harness = modes["Harness"]["Required coordination inputs"].lower()
    assert "lane table" in native and "briefs" in native
    for item in ("plan", "task packet", "checkpoint", "policy decision"):
        assert item in harness and item not in native


@pytest.mark.parametrize("path", [
    SPLITTER / "references/full-guide.md",
    SPLITTER / "references/harness-plan.md",
    GATE / "references/full-guide.md",
])
def test_producer_and_consumer_require_both_types_of_evidence(path):
    text = " ".join(_text(path).lower().split())
    assert re.search(r"command[^.]*exit code[^.]*actual output", text)
    assert re.search(r"claim[^.]*source[^.]*precise locator", text)


def test_check_sharing_scope_before_briefing_and_review():
    splitter = _text(SPLITTER / "references/full-guide.md").split("    # Lane <id>")[0]
    budget = _text(SPLITTER / "references/context-budget.md").split("## Before context")[0]
    for text in (splitter, budget):
        for term in ("authorization", "recipient", "workspace", "secrets", "local"):
            assert term in text
    debate = _text(GATE / "references/debate.md")
    assert debate.index("authorized to receive") < debate.index("Launch two")
    assert "defer the recommendation" in debate
    assert "every file it can reach; never secrets" in _text(SPLITTER / "SKILL.md")


def test_short_user_verdict_keeps_limitations_and_next_step_ahead_of_audit():
    output = _text(GATE / "references/full-guide.md").split("## Output\n")[1]
    summary, record = output.split("### User summary\n")[1].split("### Acceptance record")
    assert "uncertain" in summary and "next check" in summary
    assert "failed reviews" in summary and "safety concerns" in summary
    for detail in ("per-lane status", "run ID", "action hash"):
        assert detail in record and detail not in summary
