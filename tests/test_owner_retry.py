"""No live owner prompts or remote services in tests."""
import argparse
import importlib.util
from pathlib import Path
import subprocess

import pytest

from test_delivery_authorization import journal
from test_v3_workspace import CLI, call, repo


@pytest.fixture
def helper(monkeypatch):
    monkeypatch.syspath_prepend(str(CLI.parent))
    spec = importlib.util.spec_from_file_location("owner_session", CLI)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def exhausted(repo):
    state = call(repo, "start", "hotfix", "test")
    sid, base = state["id"], state["base_commit"]
    for key in ("mic", "model", "queue"):
        call(repo, "coordinate", sid, "1", "retry", key, "first", "review")
    call(repo, "transition", sid, "verify")
    return call(repo, "coordinate", sid, "1", "verified", "suite", base, base, "test")


def request(helper, state, **overrides):
    path = journal(state)
    args = dict(command="coordinate", action="owner-review", revision=1, key="mic",
                id=state["id"], values=["handoff"])
    return helper.mutate(path, argparse.Namespace(**(args | overrides)), path.parent.parent)


def test_confirmation_consumes_one_attempt_and_invalidates_suite(repo, helper, monkeypatch):
    state = exhausted(repo)
    prompts = []
    monkeypatch.setattr(helper, "confirm_owner", prompts.append)
    result = request(helper, state)
    log = result["coordination"]
    assert log["limits"] == {"pr": 0, "review": 4}
    assert log["attempts"]["mic"][0] == {"approach": "first", "budgets": ["review"]}
    receipt = log["attempts"]["mic"][1]["owner"]
    assert receipt["head"] == state["base_commit"] and receipt["revision"] == 1
    assert not result["verified"] and not result.get("delivery_authorization")
    assert all(s in prompts[0] for s in (state["id"], state["base_commit"], "mic", "handoff"))
    with pytest.raises(ValueError):
        request(helper, state, values=["another"])
    call(repo, "coordinate", state["id"], "1", "retry", "mic", "automatic", "review", success=False)
    assert len(prompts) == 1


def test_refusal_and_drift_do_not_write(repo, helper, monkeypatch):
    state = exhausted(repo)
    before = journal(state).read_bytes()
    work = Path(state["workspace"])
    def refuse(prompt):
        raise ValueError("refused")
    monkeypatch.setattr(helper, "confirm_owner", refuse)
    with pytest.raises(ValueError, match="refused"):
        request(helper, state)
    monkeypatch.setattr(helper, "confirm_owner", lambda prompt: (work / "dirty").touch())
    with pytest.raises(ValueError):
        request(helper, state)
    assert journal(state).read_bytes() == before


def test_invalid_requests_never_prompt(repo, helper, monkeypatch):
    state = exhausted(repo)
    monkeypatch.setattr(helper, "confirm_owner", lambda _: pytest.fail("unexpected prompt"))
    for args in (dict(values=["first"]), dict(revision=2), dict(values=["bad\ntext"]),
                 dict(values=["new", "pr"]), dict(values=[])):
        with pytest.raises(ValueError):
            request(helper, state, **args)
    call(repo, "coordinate", state["id"], "1", "assign", "worker", "test")
    with pytest.raises(ValueError):
        request(helper, state)


def test_native_failure_closed(helper, monkeypatch):
    monkeypatch.setattr(helper.sys, "platform", "darwin")
    for code in (1, -9):
        def failed(argv, **kwargs):
            assert argv[0].startswith("/usr/bin/") and kwargs["timeout"] <= 120
            assert "example" not in argv[2] and "example" in argv
            return subprocess.CompletedProcess(argv, code)
        monkeypatch.setattr(helper.subprocess, "run", failed)
        with pytest.raises(ValueError):
            helper.confirm_owner("example")


def test_automatic_and_defect_caps_remain(repo, helper, monkeypatch):
    state = call(repo, "start", "hotfix", "example")
    sid, base = state["id"], state["base_commit"]
    monkeypatch.setattr(helper, "confirm_owner", lambda _: pytest.fail("unexpected prompt"))
    call(repo, "transition", sid, "verify")
    for i in range(4):
        call(repo, "coordinate", sid, "1", "verified", "suite", base, base, "test")
        with pytest.raises(ValueError):
            request(helper, state)
        if i < 3:
            call(repo, "coordinate", sid, "1", "retry", "mic", f"fix{i}", "review")


def test_no_native_confirmation_on_other_platforms(helper, monkeypatch):
    monkeypatch.setattr(helper.sys, "platform", "linux")
    with pytest.raises(ValueError, match="macOS"):
        helper.confirm_owner("test")
