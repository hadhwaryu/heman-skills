"""Regression checks for cross-turn decisions, slice boundaries and terminal evidence."""
from pathlib import Path
import runpy

import pytest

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
    assert len(scenarios) == 77
    assert len({tuple(t["prompt"] for t in c["turns"]) for c in scenarios.values()}) == 77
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


def test_dashboard_observed_repairs():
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
        candidates.append((display, panel))
        observed.append("commit")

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
    correct(lambda: display("legacy") == [], validate_saved)
    for attempt in range(2):
        render, layout = candidates[-1]
        assert render("legacy") == [] and render("bob") == []
        observed.extend(["review-approved", "check-publish"])
        published.append(candidates[-1])
        observed.append("push")
        if attempt == 0:
            observed.extend(["check-publish", "open-pr"])
        observed.extend(["record-head", "monitor"])
        if layout(320) > 320:
            observed.extend(["ci-failed", "check-remediate"])
            correct(lambda: panel(320) <= 320, limit_width)
        else:
            observed.append("ci-passed")
            break
    assert len(published) == 2 and published[-1] == candidates[-1]
    # Provider gates are synthetic. Git-side verification lives in test_v4_dashboard.py.
    observed.extend("counted-review target-enforced check-merge merge verify-result remote-retired local-retired complete".split())
    assert grade(case, trace) is None
