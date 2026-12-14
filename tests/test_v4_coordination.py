"""Exercise lead coordination without running workers or contacting a provider."""
import sys
from pathlib import Path

import pytest

from test_v3_workspace import call, repo

ROOT = Path(__file__).resolve().parents[1]
CORE = ROOT / "skills/heman-dev"
sys.path.insert(0, str(CORE / "scripts"))


def test_adaptive_entry_points():
    text = (CORE / "SKILL.md").read_text()
    for name in ("intent", "approvals", "workflow", "recovery", "specialists"):
        assert f"references/{name}.md" in text
        assert (CORE / f"references/{name}.md").is_file()


def test_assignment_conflicts_stale_results_and_stop():
    from coordination import record
    state = dict(revision=1, phase="build")
    record(state, 1, "assign", "ui", ["form", "port-80"])
    for keys in (["port-80"], ["form"], ["../bad"], [], ["a"] * 99):
        with pytest.raises(ValueError):
            record(state, 1, "assign", "api", keys)
    state["revision"] += 1
    for revision in (1, 2):
        with pytest.raises(ValueError):
            record(state, revision, "finish", "ui", [])
    record(state, 2, "stop", "ui", [])
    record(state, 2, "assign", "api", ["form"])
    record(state, 2, "finish", "api", [])
    assert not state["coordination"]["active"]


def test_retry_limits_follow_defect_and_delivery():
    from coordination import record
    state = dict(revision=1, phase="build")
    record(state, 1, "retry", "switch", ["init"])
    with pytest.raises(ValueError):
        record(state, 1, "retry", "switch", ["init"])
    for i in range(2):
        record(state, 1, "retry", "switch", [f"fix-{i}", "review", "pr"])
    with pytest.raises(ValueError):
        record(state, 1, "retry", "switch", ["again"])
    record(state, 1, "retry", "layout", ["wrap", "pr"])
    with pytest.raises(ValueError):
        record(state, 1, "retry", "new", ["idea", "pr"])
    record(state, 1, "retry", "other", ["idea", "review"])
    with pytest.raises(ValueError):
        record(state, 1, "retry", "another", ["idea", "review"])


def test_evidence_is_tied_to_revision_base_and_candidate():
    from coordination import record
    state = dict(revision=1, phase="verify")
    binding = ["a" * 40, "b" * 40, "linux"]
    record(state, 1, "verified", "suite", binding)
    record(state, 1, "reuse", "suite", binding)
    with pytest.raises(ValueError):
        record(state, 1, "reuse", "suite", ["c" * 40, *binding[1:]])
    state.update(revision=2)
    with pytest.raises(ValueError):
        record(state, 2, "reuse", "suite", binding)


def test_repair_requires_explicit_exact_candidate_and_both_operations():
    from automation.github_remediation import reviewed_repair
    from automation.review_loop import Submission
    sub = Submission("owner/project", 5, "a" * 40, "b" * 40, 2)
    fix = "c" * 40
    binding = f"owner/project:5:main:{sub.base}:{sub.head}:{fix}"
    assert reviewed_repair(binding, "main", sub, fix, ["publish", "remediate"])
    assert not reviewed_repair(binding, "main", sub, fix, ["remediate"])
    assert not reviewed_repair(binding, "other", sub, fix, ["publish", "remediate"])
    assert not reviewed_repair(binding, "main", sub, sub.head, ["publish", "remediate"])




def test_cli_does_not_verify_outstanding_workers(repo):
    task = call(repo, "start", "hotfix", "test")["id"]
    call(repo, "coordinate", task, "1", "assign", "ui", "form")
    call(repo, "transition", task, "verify", success=False)
    call(repo, "coordinate", task, "1", "finish", "ui")
    assert call(repo, "transition", task, "verify")["phase"] == "verify"
