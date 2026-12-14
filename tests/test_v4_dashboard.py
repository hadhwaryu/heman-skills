"""AT-001 session integration with two real local repositories and fake GitHub."""
import json
import os
from pathlib import Path
import shutil

from test_v3_workspace import call, git, repo


def local_provider(repo, tmp_path, monkeypatch):
    monkeypatch.setenv("GIT_ALLOW_PROTOCOL", "file")
    remote = tmp_path / "provider.git"
    git(repo, "init", "--bare", str(remote))
    git(repo, "remote", "add", "origin", str(remote))
    git(repo, "push", "origin", "trunk")
    # Advertise a provider identity only for session inspection. Every real
    # fetch, push and deletion still resolves to the disposable bare repo.
    monkeypatch.setenv("REAL_GIT", shutil.which("git"))
    shim = tmp_path / "git"
    shim.write_text("""#!/bin/sh
if [ "$3" = remote ] && [ "$4" = get-url ]; then
    echo https://github.com/example/screener.git
else
    exec "$REAL_GIT" "$@"
fi
""")
    shim.chmod(0o700)
    gh = tmp_path / "gh"
    gh.write_text('#!/bin/sh\n[ "$1 $2 $3" = "pr view 142" ] || exit 1\ncat "$MOCK_PR"\n')
    gh.chmod(0o700)
    response = tmp_path / "mock.json"
    monkeypatch.setenv("MOCK_PR", str(response))
    monkeypatch.setenv("PATH", str(tmp_path) + os.pathsep + os.environ["PATH"])

    return remote, response


def test_dashboard_session(repo, tmp_path, monkeypatch):
    remote, response = local_provider(repo, tmp_path, monkeypatch)
    assert call(repo, "start", "chat")["phase"] == "read-only"
    assert not call(repo, "list")
    state = call(repo, "start", "update", "filters", "--base", "trunk",
                 "--scope", "Restore per-account filters and collapse mobile controls",
                 "--operation", "publish", "--operation", "remediate", "--eligible-merge")
    sid, branch = state["id"], state["branch"]
    work = Path(state["workspace"])
    (work / "plan.md").write_text("Keep screening calculations unchanged.")
    call(repo, "record", sid, "plan", "plan.md")
    call(repo, "transition", sid, "build")
    call(repo, "coordinate", sid, "1", "assign", "ui", "form")
    call(repo, "coordinate", sid, "1", "assign", "storage", "preferences")
    assert len(call(repo, "status", sid)["coordination"]["active"]) == 2
    call(repo, "transition", sid, "verify", success=False)
    for worker in ("storage", "ui"):
        call(repo, "coordinate", sid, "1", "finish", worker)

    pr = dict(number=142, baseRefName="trunk", baseRefOid=state["base_commit"], headRefName=branch,
              state="OPEN", isCrossRepository=False)
    identity = ("-c", "user.name=Test", "-c", "user.email=test@example.org")
    for width in (375, 320):
        (work / "mobile.txt").write_text(f"Minimum width {width}")
        git(work, "add", "mobile.txt", "plan.md")
        git(work, *identity, "commit", "-m", f"Support {width}px")
        head = git(work, "rev-parse", "HEAD")
        call(repo, "transition", sid, "verify")
        call(repo, "coordinate", sid, "1", "verified", "suite", state["base_commit"], head, "fixture")
        assert call(repo, "next", sid)["next"] == "review-for-publication"
        call(repo, "check-delivery", sid, "publish")
        git(work, "push", "origin", branch)
        pr["headRefOid"] = git(remote, "rev-parse", branch)
        assert pr["headRefOid"] == head
        response.write_text(json.dumps(pr))
        assert call(repo, "record-pr", sid, "142")["pr"]["head"] == head
        assert call(repo, "next", sid)["next"] == "monitor-and-check-merge"
        if width == 375:  # Inject a CI failure and resume on the same PR.
            call(repo, "resume", sid)
            call(repo, "check-delivery", sid, "remediate")
            call(repo, "coordinate", sid, "1", "retry", "viewport", "wrap")
            call(repo, "transition", sid, "build")

    grant = call(repo, "check-delivery", sid, "merge-request")
    assert grant["pull_request"]["head"] == head
    # Simulate a qualifying provider merge. The grant alone cannot certify it.
    git(repo, *identity, "merge", "--no-ff", "-m", "Merge fixture", branch)
    git(repo, "push", "origin", "trunk")
    assert git(remote, "rev-parse", "trunk^{tree}") == git(work, "rev-parse", "HEAD^{tree}")
    result = git(remote, "rev-parse", "trunk")
    response.write_text(json.dumps(pr | {"state": "MERGED", "mergeCommit": {"oid": result}}))
    done = call(repo, "cleanup", sid)
    assert done["phase"] == done["cleanup"] == "complete"
    assert done["retirement"]["result"] == result
    assert done["retirement"]["tree"] == git(remote, "rev-parse", "trunk^{tree}")
    assert done["coordination"]["limits"]["pr"] == 1
    assert not work.exists()
    assert not git(repo, "branch", "--list", branch)
    assert not git(remote, "branch", "--list", branch)
    assert len(call(repo, "list")) == 1
