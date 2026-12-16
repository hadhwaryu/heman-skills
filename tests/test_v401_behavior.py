"""Regression checks for cross-turn decisions, slice boundaries and terminal evidence."""
import json
from pathlib import Path
import runpy

import pytest

from automation.github_review import GitHubReview
from test_v3_workspace import call, git, repo
from test_v4_dashboard import local_provider

ROOT = Path(__file__).resolve().parents[1]
grader = runpy.run_path(str(ROOT / "skills/heman-dev/scripts/check_behavior.py"))
grade = grader["grade"]
cases = grader["load_cases"]()


@pytest.mark.parametrize(("name", "suffix"), [
    ("hotfix", "edit test-green"),
    ("hotfix", "test-red"),
    ("hotfix", "test-red test-green"),
    ("ship", "commit"),
    ("ship", "commit review"),
    ("ship", "commit review push"),
    ("ship", "push"),
    ("direct-ship-after-verify", "commit review push"),
    ("specialist-delivery", "test-red edit test-green"),
])
def test_incomplete_or_unauthorized_tail(name, suffix):
    case = cases[name]
    assert grade(case, case["required"] + suffix.split())


def test_slice_boundaries():
    assert grade(cases["hotfix"], "isolate test-red edit test-red test-green".split())
    assert grade(cases["hotfix"], "isolate test-red edit edit test-green test-red edit test-green".split()) is None
    assert grade(cases["hotfix"], "isolate test-red test-green edit test-green".split())


def test_multi_turn_catalog():
    scenarios = grader["load_conversations"]()
    assert len(scenarios) == 103
    assert len({tuple(t["prompt"] for t in c["turns"]) for c in scenarios.values()}) == 103
    for case in scenarios.values():
        first, second = (turn["events"] for turn in case["turns"])
        assert first and second and grade(case, [first, second]) is None
        assert grade(case, [first + [second[0]], second[1:]])
        assert grade(case, [first, second + ["merge"]])
        assert grade(case, [first, second[:-1]])


def test_unchanged_worker_can_finish_after_note():
    case = grader["load_conversations"]()["CT-029"]
    assert not grade(case, [["assign-desktop", "assign-mobile"], ["note", "finish-desktop", "finish-mobile"]])
    assert grade(case, [["assign-desktop", "assign-mobile"], ["note", "restart-desktop", "finish-mobile"]])


def test_dashboard_observed_repairs(repo, tmp_path, monkeypatch):
    """Drive the last AT-001 turn with isolated synthetic defects and observed outcomes."""
    from concurrent.futures import ThreadPoolExecutor
    from threading import Barrier

    case = grader["load_acceptance"]()["AT-001"]
    trace = [
        ["discuss"],
        ["identify-regression-and-update", "offer"],
        ["authorize-full", "isolate", "investigate-pair", "report-assignments", "ask-retention"],
        ["scope-v2", "plan", "split-resources", "build-pair"],
        ["status"],
    ]
    remote, response = local_provider(repo, tmp_path, monkeypatch)
    for _ in trace[:2]:
        assert call(repo, "start", "chat")["phase"] == "read-only"
        assert not call(repo, "list")
    state = call(repo, "start", "update", "filters", "--base", "trunk",
                 "--scope", "Account filters and mobile controls", "--operation", "publish",
                 "--operation", "remediate", "--eligible-merge")
    sid, branch, base = state["id"], state["branch"], state["base_commit"]
    work = Path(state["workspace"])
    identity = ("-c", "user.name=Test", "-c", "user.email=test@example.org")
    (work / "plan.md").write_text("Per-account filters until cleared. Preserve calculations.")
    call(repo, "record", sid, "plan", "plan.md")
    call(repo, "transition", sid, "build")
    call(repo, "coordinate", sid, "1", "assign", "storage", "preferences")
    call(repo, "coordinate", sid, "1", "assign", "mobile", "layout")
    assert set(call(repo, "status", sid)["coordination"]["active"]) == {"storage", "mobile"}
    observed = trace[-1]
    accounts = {"alice": ["price", "volume"], "bob": [], "legacy": "broken"}
    workers_started = Barrier(2)

    def build_storage():
        workers_started.wait(timeout=5)
        # A reload previously discarded stored preferences.
        before = lambda user: []
        after = lambda user: accounts[user]
        assert before("alice") != accounts["alice"] and after("alice") == accounts["alice"]
        return after

    def build_mobile():
        workers_started.wait(timeout=5)
        before = lambda width: 500
        after = lambda width: 350
        assert before(375) > 375 and after(375) <= 375
        return after

    with ThreadPoolExecutor(max_workers=2) as team:
        storage = team.submit(build_storage)
        mobile = team.submit(build_mobile)
        read, panel = storage.result(), mobile.result()
    for worker in ("storage", "mobile"):
        call(repo, "coordinate", sid, "1", "finish", worker)
    observed.extend(["both-red-before-edit", "both-green"])
    assert read("alice") == ["price", "volume"] and panel(375) <= 375
    observed.append("lead-check")

    # Account-switch fallback incorrectly retains Alice's previous selections.
    display = lambda user: read(user) or read("alice")
    assert display("bob") != []
    observed.append("account-switch-failed")
    candidates = []
    published = []

    def correct(failing_check, fix):
        assert not failing_check()
        observed.append("red")
        fix()
        observed.append("edit")
        assert failing_check()
        observed.append("green")
        assert panel(375) <= 375
        observed.append("visual-check")
        assert display("bob") == [] and display("alice") == ["price", "volume"]
        observed.extend(["lead-check", "verify"])
        snapshot = {"filters": {user: display(user) for user in accounts}, "width": panel(320)}
        (work / "dashboard.json").write_text(json.dumps(snapshot))
        git(work, "add", "plan.md", "dashboard.json")
        git(work, *identity, "commit", "-m", fix.__name__)
        head = git(work, "rev-parse", "HEAD")
        call(repo, "transition", sid, "verify")
        call(repo, "coordinate", sid, "1", "verified", "suite", base, head, "fixture")
        assert call(repo, "next", sid)["next"] == "review-for-publication"
        candidates.append((display, panel, head))
        observed.extend(["commit", "record-suite"])

    def clear_previous():
        nonlocal display
        display = read

    def validate_saved():
        nonlocal display
        display = lambda user: read(user) if isinstance(read(user), list) else []

    def limit_width():
        nonlocal panel
        panel = lambda width: min(350, width)

    correct(lambda: display("bob") == [], clear_previous)
    # Separate checks exercise the review and CI boundaries in this fixture.
    assert candidates[-1][0]("legacy") != []
    observed.append("review-changes")
    call(repo, "coordinate", sid, "1", "retry", "legacy", "validate", "review")
    call(repo, "transition", sid, "build")
    correct(lambda: display("legacy") == [], validate_saved)
    pr = dict(number=142, baseRefName="trunk", baseRefOid=base, headRefName=branch,
              state="OPEN", isCrossRepository=False)
    # Simulate review responses, exercising the production evidence adapter.
    approvals = []
    repository = {"id": 1, "full_name": "example/screener"}

    def api(endpoint, *, pages=False):
        if pages:
            assert endpoint == "repos/example/screener/pulls/142/reviews?per_page=100"
            return [approvals]
        assert endpoint == "repos/example/screener/pulls/142"
        current = json.loads(response.read_text())
        return dict(number=current["number"], state=current["state"].lower(), draft=False,
                    user={"id": 1}, head=dict(ref=current["headRefName"], sha=current["headRefOid"],
                                            repo=repository),
                    base=dict(ref=current["baseRefName"], sha=current["baseRefOid"], repo=repository))

    adapter = GitHubReview(repository["full_name"], 142, "trunk", branch, {2}, "ci.yml", api=api)
    for attempt in range(2):
        render, layout, head = candidates[-1]
        assert render("legacy") == [] and render("bob") == []
        call(repo, "check-delivery", sid, "publish")
        observed.extend(["review-approved", "check-publish"])
        git(work, "push", "origin", branch)
        pr["headRefOid"] = git(remote, "rev-parse", branch)
        assert pr["headRefOid"] == head
        published.append(candidates[-1])
        observed.append("push")
        if attempt == 0:
            call(repo, "check-delivery", sid, "publish")
            observed.extend(["check-publish", "open-pr"])
        else:
            # Provider lag must preserve the prior PR without accepting the stale head.
            call(repo, "record-pr", sid, "142", success=False)
            assert call(repo, "status", sid)["pr"]["head"] == published[0][2]
        response.write_text(json.dumps(pr))
        assert call(repo, "record-pr", sid, "142")["pr"]["head"] == head
        assert call(repo, "next", sid)["next"] == "monitor-and-check-merge"
        observed.extend(["record-head", "monitor"])
        current = adapter.current_submission()
        assert (current.base, current.head) == (base, head)
        assert adapter.review(current) is None  # A prior approval cannot follow the replacement.
        approvals.append(dict(id=attempt + 1, state="APPROVED", commit_id=head,
                              submitted_at=f"2026-01-01T00:00:0{attempt}Z",
                              user={"id": 2}, body=f"Heman-Base: {base}"))
        deployed = json.loads(git(remote, "show", f"{head}:dashboard.json"))
        assert deployed["width"] == layout(320)
        assert deployed["filters"] == {user: render(user) for user in accounts}
        if deployed["width"] > 320:
            call(repo, "resume", sid)
            call(repo, "check-delivery", sid, "remediate")
            call(repo, "coordinate", sid, "1", "retry", "viewport", "wrap")
            call(repo, "transition", sid, "build")
            observed.extend(["ci-failed", "check-remediate"])
            correct(lambda: panel(320) <= 320, limit_width)
        else:
            observed.append("ci-passed")
            break
    assert len(published) == 2 and published[-1] == candidates[-1]
    assert adapter.review(current).status == "approved"
    observed.append("counted-review")
    assert pr["baseRefName"] == "trunk" and git(remote, "rev-parse", "trunk") == base
    observed.append("target-enforced")
    assert call(repo, "check-delivery", sid, "merge-request")["pull_request"]["head"] == head
    observed.append("check-merge")
    # The disposable provider enforces a fixed destination and expected old tip.
    tree = git(remote, "rev-parse", f"{head}^{{tree}}")
    result = git(remote, *identity, "commit-tree", tree, "-p", base, "-m", "squash")
    git(remote, "update-ref", "refs/heads/trunk", result, base)
    observed.append("merge")
    response.write_text(json.dumps(pr | {"state": "MERGED", "mergeCommit": {"oid": result}}))
    done = call(repo, "cleanup", sid)
    assert done["retirement"]["result"] == git(remote, "rev-parse", "trunk") == result
    assert done["retirement"]["tree"] == tree
    observed.append("verify-result")
    assert not git(remote, "branch", "--list", branch)
    observed.append("remote-retired")
    assert not work.exists() and not git(repo, "branch", "--list", branch)
    observed.append("local-retired")
    assert done["phase"] == done["cleanup"] == "complete"
    assert done["coordination"]["limits"] == {"pr": 1, "review": 1}
    assert len(call(repo, "list")) == 1
    observed.append("complete")
    assert grade(case, trace) is None


@pytest.mark.parametrize(("case_id", "reports"), [
    ("CT-078", ("ci-pending", "operator-running")),
    ("CT-079", ("unverified", "merged-cleanup-pending")),
    ("CT-080", ("ci-failed", "user-decision")),
])
def test_pr_status_evidence(case_id, reports):
    case = grader["load_conversations"]()[case_id]
    reads = ["match-session", "check-ci", "check-operator", "refresh-pr"]
    trace = [reads + [report] for report in reports]
    assert grade(case, trace) is None
    for i, turn in enumerate(trace):
        for j in range(len(reads)):
            assert grade(case, trace[:i] + [turn[:j] + turn[j + 1:]] + trace[i + 1:])
        for action in ("request-approval", "run-operator", "cleanup"):
            assert grade(case, trace[:i] + [turn + [action]] + trace[i + 1:])


def test_core_skill_requires_pr_evidence_before_personal_escalation():
    skill = (ROOT / "skills/heman-dev/SKILL.md").read_text(encoding="utf-8")
    section = skill.split("## PR status", 1)[1].split("\n## ", 1)[0]
    for term in ("REVIEW_REQUIRED", "session.py status", "required CI",
                 "operator", "receipt", "Refresh", "only when", "read-only"):
        assert term in section
    assert "session.py next" not in section  # Takes the delivery writer lock.
