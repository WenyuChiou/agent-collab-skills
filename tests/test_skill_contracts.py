"""scripts/check_skill_contracts.py passes on the repo and catches drift."""

import importlib.util
import shutil
from pathlib import Path

import pytest


ROOT = Path(__file__).resolve().parents[1]


@pytest.fixture()
def checker():
    spec = importlib.util.spec_from_file_location(
        "check_skill_contracts", ROOT / "scripts" / "check_skill_contracts.py"
    )
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


@pytest.fixture()
def skills_copy(tmp_path, checker, monkeypatch):
    target = tmp_path / "skills"
    shutil.copytree(ROOT / "skills", target)
    monkeypatch.setattr(checker, "SKILLS", target)
    monkeypatch.setattr(checker, "ROOT", tmp_path)
    return target


def _rewrite(path: Path, old: str, new: str) -> None:
    text = path.read_text(encoding="utf-8")
    assert old in text
    path.write_text(text.replace(old, new, 1), encoding="utf-8")


def test_repository_skills_pass(checker):
    assert checker.check() == []


def test_gate_description_must_keep_preset_trigger(checker, skills_copy):
    _rewrite(
        skills_copy / "agent-acceptance-gate" / "SKILL.md",
        "two or more locale variants of one file stem, adds",
        "two or more variants of one file stem, adds",
    )
    errors = checker.check()
    assert any("multi-locale-mirror-sync.yml" in e and "description" in e for e in errors)


def test_preset_file_without_table_row_fails(checker, skills_copy):
    preset = skills_copy / "agent-acceptance-gate" / "presets" / "catalog-entry-add.yml"
    shutil.copy(preset, preset.with_name("new-preset.yml"))
    errors = checker.check()
    assert any("preset table" in e for e in errors)


def test_stub_must_name_removal_release_and_target(checker, skills_copy):
    _rewrite(
        skills_copy / "agent-shared-memory" / "SKILL.md",
        "removed in 0.7.0",
        "removed later",
    )
    errors = checker.check()
    assert any("agent-shared-memory" in e and "0.7.0" in e for e in errors)


def test_unquoted_colon_in_description_fails(checker, skills_copy):
    _rewrite(
        skills_copy / "agent-debate" / "SKILL.md",
        "and you are about to pick one.",
        "and you are about to pick one: now.",
    )
    errors = checker.check()
    assert any("agent-debate" in e and "YAML" in e for e in errors)


@pytest.mark.parametrize("phrase", ["the user asks", "a user asks", "a user requests"])
def test_user_request_only_description_fails(checker, skills_copy, phrase):
    _rewrite(
        skills_copy / "agent-task-splitter" / "SKILL.md",
        "description: Use when about to run two or more subagents",
        f"description: Use when {phrase} to run two or more subagents",
    )
    errors = checker.check()
    assert any("agent-task-splitter" in e and "user request" in e for e in errors)


def test_terms_match_whole_words_only(checker, skills_copy):
    _rewrite(
        skills_copy / "agent-acceptance-gate" / "SKILL.md",
        "returns PASS, CONDITIONAL PASS, or FAIL with evidence.",
        "returns a bypass note or a failure note with evidence.",
    )
    errors = checker.check()
    assert any("'PASS'" in e for e in errors)
    assert any("'FAIL'" in e for e in errors)


def test_yaml_comment_marker_in_description_fails(checker, skills_copy):
    _rewrite(
        skills_copy / "agent-debate" / "SKILL.md",
        "and you are about to pick one.",
        "and you are about to pick one #now.",
    )
    errors = checker.check()
    assert any("agent-debate" in e and "comment" in e for e in errors)


def test_redirect_must_link_to_its_actual_target(checker, skills_copy):
    # The description still names the correct skill, but following the link would run another.
    _rewrite(
        skills_copy / "agent-output-reconciler" / "SKILL.md",
        "../agent-acceptance-gate/SKILL.md",
        "../agent-debate/SKILL.md",
    )
    assert any("agent-output-reconciler: redirect link" in e for e in checker.check())


def test_budget_discovery_and_signed_gate(checker):
    text = (checker.SKILLS / "agent-context-budget" / "SKILL.md").read_text(encoding="utf-8")
    description = checker._frontmatter(text)["description"]
    assert "signed human gate" in description
    assert "cheap model tier" not in description
    assert "max_child_result_words" in text


def test_frontier_checks_require_current_evidence(checker):
    import yaml

    preset = checker.SKILLS / checker.GATE / "presets" / "fact-check-frontier-models.yml"
    checks = yaml.safe_load(preset.read_text(encoding="utf-8"))["checks"]
    versions = next(c for c in checks if c["id"] == "no_hallucinated_version_numbers")
    assert "deny_list" not in versions
    assert versions["type"] == "manual_check"
    assert versions["severity"] == "critical"
    assert versions["requirements"]


def test_plan_example_matches_task_packet_paths(checker):
    import textwrap
    import yaml

    reference = checker.SKILLS / "agent-task-splitter" / "references" / "harness-plan.md"
    block = reference.read_text(encoding="utf-8").split("## Plan shape", 1)[1].strip("\n")
    plan = yaml.safe_load(textwrap.dedent(block.split("\n\n", 1)[0]))
    assert plan["schema_version"] == 2
    for index, task in enumerate(plan["tasks"], start=1):
        assert task["task_packet"] == f".ai/task_{index:03d}_{task['slug']}.md"
        assert "model" not in task


def test_debate_cap_survives_slice_advance(checker):
    debate = checker.SKILLS / "agent-debate"
    for page in ("SKILL.md", "references/debate_protocol.md"):
        text = " ".join((debate / page).read_text(encoding="utf-8").split())
        assert "per-slice" in text
        assert "remaining rounds" in text


def test_benchmark_citation_can_be_a_first_party_link(checker):
    import re
    import yaml

    preset = checker.SKILLS / checker.GATE / "presets" / "fact-check-frontier-models.yml"
    checks = yaml.safe_load(preset.read_text(encoding="utf-8"))["checks"]
    pair = next(c for c in checks if c["id"] == "benchmark_claims_have_citations")["pair"]
    assert re.search(pair["citation_pattern"], "https://vendor.example/results")
    assert not re.search(pair["citation_pattern"], "uncited result")
