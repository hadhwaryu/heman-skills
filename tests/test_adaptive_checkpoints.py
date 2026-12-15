"""Exercise adaptive checkpoints via the real CLI and offline conversation grader."""
from pathlib import Path
import runpy

import pytest

from test_delivery_authorization import journal
from test_v3_workspace import call, git, repo
from test_v4_session import decide, job

CORE = Path(__file__).resolve().parents[1] / "skills/heman-dev"
grader = runpy.run_path(str(CORE / "scripts/check_behavior.py"))


def verified(repo, publish=False):
    state = job(repo) if publish else call(repo, "start", "hotfix", "adaptive")
    sid, sha = state["id"], state["base_commit"]
    call(repo, "transition", sid, "verify")
    call(repo, "coordinate", sid, "1", "verified", "suite", sha, sha, "linux")
    return decide(repo, state, "note")


@pytest.mark.parametrize("publish", [False, True])
def test_reuse_after_clarifications_needs_current_confirmation(repo, publish):
    state = decide(repo, verified(repo, publish), "note")
    sid, sha = state["id"], state["base_commit"]
    before = journal(state).read_bytes()
    key = "next" if publish else "local_status"
    assert call(repo, "next", sid)[key] == "reuse-candidate"
    assert journal(state).read_bytes() == before
    call(repo, "check-delivery", sid, "publish", success=False)
    args = ["coordinate", sid, "3", "reuse", "suite", sha, sha]
    call(repo, *args, "macos", success=False)
    call(repo, *args, "linux")
    result = call(repo, "next", sid)
    assert result[key] == ("review-for-publication" if publish else "verified")
    call(repo, "check-delivery", sid, "publish", success=publish)


@pytest.mark.parametrize("change", ["hold", "narrow", "local-only", "restrict",
                                    "dirty", "base", "head", "worker", "retry"])
def test_note_cannot_restore_invalid_evidence(repo, change):
    state = verified(repo)
    sid, sha = state["id"], state["base_commit"]
    work = Path(state["workspace"])
    if change == "dirty":
        (work / "new").write_text("changed")
    elif change in ("base", "head"):
        git(repo if change == "base" else work, "-c", "user.name=Test",
            "-c", "user.email=test@example.org", "commit", "--allow-empty", "-m", "drift")
    elif change == "worker":
        call(repo, "coordinate", sid, "2", "assign", "alpha", "copy")
        call(repo, "coordinate", sid, "2", "stop", "alpha")
    elif change == "retry":
        call(repo, "coordinate", sid, "2", "retry", "copy", "repair")
    else:
        extra = ["--operation", "publish"] if change == "restrict" else []
        state = decide(repo, state, change, *extra)
        if change == "hold":
            state = decide(repo, state, "release")
    state = decide(repo, state, "note")
    assert call(repo, "next", sid)["local_status"] == "verify-candidate"
    call(repo, "coordinate", sid, str(state["revision"]), "reuse", "suite",
         sha, sha, "linux", success=False)


def test_adaptive_instructions():
    def read(name):
        return " ".join((CORE / name).read_text().lower().split())
    assert "first unfinished" in read("SKILL.md")
    assert "push and merge" in read("references/intent.md")
    delivery = read("references/autonomous-delivery.md")
    assert "reuse-candidate" in delivery
    assert "plan addendum" in delivery
    assert "before each permitted automatic operation" in delivery
    assert "never substitute it for a required grant at start" in delivery
    assert "reuse-candidate" in read("references/session-v4.md")


@pytest.mark.parametrize("number,first,second,wrong", [
    (93, "reuse-plan test-red edit verify", "status", "isolate"),
    (94, "match-job next confirm-inputs reuse local-complete", "status", "run-suite"),
    (95, "match-job next direct-intent review push open-pr monitor", "check-gates merge verify-merge cleanup", "open-pr"),
    (96, "match-job next monitor", "check-gates report-human-gate", "merge"),
    (97, "status", "match-job next run-suite local-complete", "reuse"),
    (98, "clarify-job", "match-job next resume-build", "write-plan"),
    (99, "answer", "match-job next resume-build", "publish"),
    (100, "match-job next verify-merge cleanup", "status", "merge"),
])
def test_adaptive_turns(number, first, second, wrong):
    case = grader["load_conversations"]()[f"CT-{number:03}"]
    turns = [first.split(), second.split()]
    grade = grader["grade"]
    assert grade(case, turns) is None
    assert grade(case, [turns[0], [wrong] + turns[1]])
    assert grade(case, [turns[0][:-1], turns[1]])
