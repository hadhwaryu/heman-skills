"""Release checks run against real Git objects, never a live account."""
from pathlib import Path

import pytest

from automation import activate_release as engine
from test_v3_workspace import git, repo
from test_v401_activation import installation


def test_version_pin_and_switch_checks(repo, installation, monkeypatch):
    active, args = installation
    monkeypatch.chdir(repo)
    params = (active.parents[2], active.resolve(), args[2], args[3])
    with pytest.raises(ValueError, match="version"):
        engine.activate(*params, expected_version="4.0.4")
    assert active.resolve().name == "old"

    def moved():
        raise ValueError("main moved")

    with pytest.raises(ValueError, match="main moved"):
        engine.activate(*params, last_check=moved)
    assert active.resolve().name == "old"
    link = active.parents[2] / ".claude/skills/heman-dev"
    with pytest.raises(ValueError, match="unmanaged"):
        engine.activate(*params, last_check=link.unlink)
    assert active.resolve().name == "old"
    assert not (active.parent / ".activation-lock").exists()


def test_removed_managed_skill_blocks_switch(repo, installation, monkeypatch):
    active, args = installation
    monkeypatch.chdir(repo)
    home = active.parents[2]
    (home / ".cursor/skills/removed").symlink_to(active / "skills/extras/removed")
    with pytest.raises(ValueError, match="removed"):
        engine.activate(home, active.resolve(), args[2], args[3])
    assert active.resolve().name == "old"


def queue_gate(base, head, tree, branch, repository):
    """Use the production eligibility decision with synthetic provider responses."""
    from types import SimpleNamespace
    from automation.merge_queue import evaluate_group
    from automation.review_loop import CheckEvidence, ReviewEvidence, Submission
    from test_merge_queue import EVENT, GRANT, QUEUE, REF, RULES

    grant = dict(GRANT, repository=repository, base_sha=base, head_sha=head, head_ref=branch)
    event = dict(EVENT, repository=dict(id=17, full_name=repository),
                 merge_group=dict(EVENT["merge_group"], base_sha=base))
    root = f"repos/{repository}"
    pull = dict(number=1, state="open", draft=False, changed_files=1,
                base=dict(ref="main", sha=base, repo=dict(id=17)),
                head=dict(ref=branch, sha=head, repo=dict(id=17, default_branch="main")))
    responses = {
        "pulls/1": pull, "rulesets/44": RULES,
        "pulls/1/files?per_page=100": [[dict(filename="README.md", status="modified")]],
        "git/ref/" + REF.removeprefix("refs/"): dict(object=dict(sha=QUEUE)),
        f"compare/{base}...{head}": dict(merge_base_commit=dict(sha=base)),
    }
    for sha, tree_id in [(base, "f"*40), (head, tree), (QUEUE, tree)]:
        responses[f"git/commits/{sha}"] = dict(sha=sha, tree=dict(sha=tree_id))
        responses[f"git/trees/{tree_id}"] = dict(tree=[dict(type="blob", mode="100644", path="README.md")])

    def api(path, **kwargs):
        return responses[path.removeprefix(root + "/")]

    submission = Submission(repository, 1, head, base, 1)
    provider = SimpleNamespace(current_submission=lambda: submission, branch=branch,
                               pull_endpoint=root + "/pulls/1", repo_endpoint=root, api=api,
                               check=lambda s: CheckEvidence(s, "passed"),
                               review=lambda s: ReviewEvidence(s, 33, "approved"))
    options = dict(api=api, now=lambda: 100, provider_factory=lambda *a, **kw: provider)
    assert evaluate_group(event, dict(grant, expires_at=99), **options) is None
    assert evaluate_group(event, grant, **options) == QUEUE


def test_queue_squash_release_and_retirement(repo, installation, monkeypatch):
    """A routine squash precedes an owner-merged release in the same polling interval."""
    import base64
    from automation import watch_release as watcher
    from test_v401_cleanup import IDENTITY, cleanup, session
    from test_v3_workspace import call

    active, _ = installation
    home = active.parents[2]
    core = Path("skills/heman-dev/SKILL.md")
    git(repo, "branch", "-m", "main")
    (repo / "README.md").write_text("before")
    git(repo, "add", "README.md")
    git(repo, *IDENTITY, "commit", "-m", "baseline")
    base = git(repo, "rev-parse", "HEAD")
    old = active.parent / ("heman-skills-" + base)
    git(repo, "update-ref", "refs/remotes/origin/main", base)
    monkeypatch.chdir(repo)
    engine.activate(home, active.resolve(), base, git(repo, "rev-parse", "HEAD^{tree}"))
    assert active.resolve() == old
    state = call(repo, "start", "hotfix", "docs")
    work = Path(state["workspace"])
    branch = state["branch"]
    for change in ("one", "two"):
        (work / "README.md").write_text(change)
        git(work, *IDENTITY, "commit", "-am", change)
    head = git(work, "rev-parse", "HEAD")
    tree = git(work, "rev-parse", "HEAD^{tree}")
    remote = repo.parent / "remote.git"
    git(repo, "init", "--bare", str(remote))
    git(repo, "remote", "add", "origin", str(remote))
    git(repo, "push", "origin", "main", branch)
    queue_gate(base, head, tree, branch, watcher.REPO)
    git(repo, "merge", "--squash", branch)
    git(repo, *IDENTITY, "commit", "-m", "queued docs")
    squash = git(repo, "rev-parse", "HEAD")
    assert squash != head and git(repo, "rev-parse", "HEAD^{tree}") == tree

    (repo / core).write_text((repo / core).read_text().replace("4.0.3", "4.0.4"))
    git(repo, *IDENTITY, "commit", "-am", "reviewed release")
    release_head = git(repo, "rev-parse", "HEAD")
    git(repo, *IDENTITY, "commit", "--amend", "-m", "owner squash")
    release = git(repo, "rev-parse", "HEAD")
    git(repo, "push", "origin", "main")
    data = {}
    for n, submitted, merged in [(1, head, squash), (2, release_head, release)]:
        pr = dict(number=n, merged=True, merge_commit_sha=merged,
                  auto_merge=dict(merge_method="squash") if n == 1 else None,
                  merged_by=dict(login="hadhwaryu", type="User"), head=dict(sha=submitted),
                  base=dict(ref="main", repo=dict(full_name=watcher.REPO)), user=dict(id=1))
        data[f"commits/{merged}/pulls?per_page=100"] = [pr]
        data[f"pulls/{n}"] = pr
        data[f"pulls/{n}/reviews?per_page=100"] = []
        data[f"commits/{submitted}"] = dict(sha=submitted, commit=dict(
            tree=dict(sha=git(repo, "rev-parse", submitted + "^{tree}"))))
        rows = [dict(name=name, app=dict(slug="github-actions"), conclusion="success",
                     head_sha=submitted) for name in ("security", "secret-scan", "tests")]
        data[f"commits/{submitted}/check-runs?per_page=100"] = dict(total_count=3, check_runs=rows)
        data[f"commits/{submitted}/status?per_page=100"] = dict(total_count=0)
    data["pulls/1/reviews?per_page=100"].append(dict(
        state="APPROVED", commit_id=head, body=f"Heman-Base: {base}", user=dict(id=33)))
    data["commits/main"] = dict(data[f"commits/{release_head}"], sha=release)
    data[f"contents/{core}?ref={release}"] = dict(
        encoding="base64", content=base64.b64encode((repo / core).read_bytes()).decode())
    receipt = dict(repository=watcher.REPO, number=1, base_ref="main", base_sha=base,
                   head_sha=head, merge_sha=squash, tree=tree, method="SQUASH", eligible=True,
                   server_enforced=True, counted_approval=True, reviewer_id=33)

    def fetch():
        git(Path.cwd(), "init", "--bare")
        git(Path.cwd(), "fetch", str(remote), "refs/heads/main:refs/remotes/origin/main")

    monkeypatch.setattr(watcher, "fetch", fetch)
    monkeypatch.setattr(watcher, "api", data.__getitem__)
    monkeypatch.setattr(watcher, "_receipt", lambda sha: receipt)
    save = watcher.save
    record = home / ".agents/heman-last-activation.json"

    def fail_record(path, data):
        if path == record:
            raise OSError("interrupted")
        save(path, data)

    monkeypatch.setattr(watcher, "save", fail_record)
    with pytest.raises(OSError, match="interrupted"):
        watcher.run(home)
    assert active.resolve().name == "heman-skills-" + release
    monkeypatch.setattr(watcher, "save", save)
    assert watcher.run(home)["active"] == release
    import json
    assert json.loads(record.read_text())["prs"] == [1, 2]
    for host in (".agents", ".claude", ".cursor"):
        guide = home / host / "skills/heman-dev/SKILL.md"
        assert guide.read_bytes() == (repo / core).read_bytes()
    assert old.is_dir() and watcher.run(home)["active"] == release

    state.update(phase="shipped", pr=dict(number=1, head=head, repository=watcher.REPO))
    journal = repo / ".git/heman-dev"
    session.save(journal / state["id"] / "state.json", state)
    evidence = dict(merged=True, head=head, branch=branch, result=squash)
    monkeypatch.setattr(cleanup, "github_repository", lambda path: watcher.REPO)
    monkeypatch.setattr(cleanup, "github_pr", lambda *args: evidence)
    session.reconcile(journal, repo)
    assert call(repo, "status", state["id"])["phase"] == "complete"
    assert not work.exists() and not git(repo, "branch", "--list", branch)
    assert not git(remote, "branch", "--list", branch)


def test_modified_during_final_provider_check(repo, installation, monkeypatch):
    active, args = installation
    monkeypatch.chdir(repo)
    target = active.parent / ("heman-skills-" + args[2])

    def tamper():
        (target / "skills/heman-dev/helper.py").write_text("changed")

    with pytest.raises(ValueError, match="content mismatch"):
        engine.activate(active.parents[2], active.resolve(), args[2], args[3], last_check=tamper)
    assert active.resolve().name == "old"
