import json
import subprocess

import pytest

from test_v3_workspace import CLI, call, git, repo

NAME = "hadhwaryu/whisperpace"


@pytest.fixture
def guard(monkeypatch):
    monkeypatch.syspath_prepend(str(CLI.parent))
    import native_merge
    return native_merge


def evidence(monkeypatch, guard, setting=False, rules=None, pulls=None, name=NAME, repo_id=1491977027):
    replies = iter([{"id": repo_id, "full_name": name, "allow_auto_merge": setting},
                    [] if rules is None else rules, [[]] if pulls is None else pulls])

    def run(cmd, **kwargs):
        assert cmd[:4] == ["gh", "api", "--hostname", "github.com"]
        assert 0 < kwargs["timeout"] <= 30
        return subprocess.CompletedProcess(cmd, 0, json.dumps(next(replies)))

    monkeypatch.setattr(guard.subprocess, "run", run)


@pytest.mark.parametrize("options,reason", [
    ({"repo_id": 1}, "invalid"), ({"repo_id": None}, "invalid"),
    ({"setting": True}, "enabled"), ({"setting": 0}, "invalid"),
    ({"name": "other/repo"}, "invalid"), ({"rules": [{}]}, "invalid"),
    ({"rules": [{"type": "merge_queue"}]}, "queue"),
    ({"pulls": [[], [{"number": 36, "auto_merge": {}}]]}, "#36"),
    ({"pulls": [[{"number": 36}]]}, "invalid"),
    ({"pulls": [[{"number": "../", "auto_merge": None}]]}, "invalid"),
])
def test_block_drift(guard, monkeypatch, options, reason):
    evidence(monkeypatch, guard, **options)
    with pytest.raises(ValueError, match=reason):
        guard.require_disabled(NAME)


def test_only_enrolled(guard, monkeypatch):
    evidence(monkeypatch, guard, pulls=[[{"number": 36, "auto_merge": None}]])
    guard.require_disabled("other/whisperpace")
    guard.require_disabled("hadhwaryu/heman-skills")
    guard.require_disabled(NAME)


@pytest.mark.parametrize("failure", [subprocess.TimeoutExpired("gh", 30), OSError(), "bad", pytest.param(" " * (8 * 1024 * 1024 + 1), id="oversized")])
def test_unavailable(guard, monkeypatch, failure):
    def run(*args, **kwargs):
        if isinstance(failure, Exception):
            raise failure
        return subprocess.CompletedProcess([], 0, failure)
    monkeypatch.setattr(guard.subprocess, "run", run)
    with pytest.raises(ValueError, match="unavailable"):
        guard.require_disabled(NAME)


def test_start_refuses_before_provisioning(repo, tmp_path, monkeypatch):
    git(repo, "remote", "add", "origin", "https://github.com/Hadhwaryu/WhisperPace.git")
    gh = tmp_path / "gh"
    gh.write_text("#!/bin/sh\necho '{\"id\":1491977027,\"full_name\":\"hadhwaryu/whisperpace\",\"allow_auto_merge\":true}'\n")
    gh.chmod(0o700)
    monkeypatch.setenv("PATH", str(tmp_path) + ":/usr/bin:/bin")
    error = call(repo, "start", "update", "test", "--base", "trunk", "--scope", "test", "--operation", "publish", success=False)
    assert "auto-merge enabled" in error
    assert not git(repo, "branch", "--list", "update/test")


def test_delivery_rechecks_after_drift(repo, tmp_path, monkeypatch):
    import os
    from test_v3_workspace import verify_suite

    git(repo, "remote", "add", "origin", f"https://github.com/{NAME}.git")
    gh = tmp_path / "gh"
    gh.write_text("""#!/bin/sh
case "$*" in
  *rules/branches*) echo '[]';;
  *pulls*) echo "$PAGES";;
  *"pr view"*) echo "$PR";;
  *) echo '{"id":1491977027,"full_name":"hadhwaryu/whisperpace","allow_auto_merge":false}';;
esac
""")
    gh.chmod(0o700)
    monkeypatch.setenv("PATH", str(tmp_path) + os.pathsep + os.environ["PATH"])
    monkeypatch.setenv("PAGES", "[[]]")
    state = call(repo, "start", "hotfix", "guard", "--base", "trunk", "--scope", "test",
                 "--operation", "publish", "--eligible-merge")
    sid = state["id"]
    call(repo, "transition", sid, "verify")
    verify_suite(repo, sid)
    monkeypatch.setenv("PR", json.dumps(dict(
        number=36, state="OPEN", baseRefName="trunk", headRefName=state["branch"],
        isCrossRepository=False, headRefOid=state["base_commit"], baseRefOid=state["base_commit"])))
    drift = '[[{"number":36,"auto_merge":{}}]]'
    monkeypatch.setenv("PAGES", drift)
    for action in [("check-delivery", "publish"), ("record-pr", "36")]:
        assert "#36" in call(repo, action[0], sid, *action[1:], success=False)
    monkeypatch.setenv("PAGES", "[[]]")
    call(repo, "record-pr", sid, "36")
    assert call(repo, "next", sid)["next"] == "monitor-and-check-merge"
    monkeypatch.setenv("PAGES", drift)
    for action in [("next",), ("check-delivery", "merge-request"), ("resume",)]:
        assert "#36" in call(repo, action[0], sid, *action[1:], success=False)


def test_audit_continues_after_failure(guard, monkeypatch, capsys):
    def check(name):
        if name == NAME:
            raise ValueError("queued")
    monkeypatch.setattr(guard, "require_disabled", check)
    monkeypatch.setattr(guard, "_enabled", lambda name: True)
    assert guard.audit() == 1
    output = capsys.readouterr().out
    assert "audit only" in output and "queued" in output and output.count("main clear") == 4


def test_resume_rejects_changed_origin_before_recovery(repo, tmp_path, monkeypatch):
    from test_delivery_authorization import journal

    git(repo, "remote", "add", "origin", f"https://github.com/{NAME}.git")
    gh = tmp_path / "gh"
    gh.write_text("""#!/bin/sh
case "$*" in
  *rules/branches*) echo '[]';;
  *pulls*) echo '[[]]';;
  *) echo '{"id":1491977027,"full_name":"hadhwaryu/whisperpace","allow_auto_merge":false}';;
esac
""")
    gh.chmod(0o700)
    monkeypatch.setenv("PATH", str(tmp_path) + ":/usr/bin:/bin")
    state = call(repo, "start", "hotfix", "guard", "--base", "trunk", "--scope", "test",
                 "--operation", "publish")
    before = journal(state).read_bytes()
    git(repo, "remote", "set-url", "origin", "https://github.com/other/repo.git")
    assert "origin mismatch" in call(repo, "resume", state["id"], success=False)
    assert journal(state).read_bytes() == before


def test_retired_origin_requires_remote_update(guard):
    with pytest.raises(ValueError, match="update origin"):
        guard.require_disabled("hadhwaryu/heman-whisper")
