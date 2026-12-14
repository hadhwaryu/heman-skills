"""Local Git cleanup given trusted, independently verified PR evidence."""
from pathlib import Path


def verify_reflog(repo, ref, head):
    from session import git

    entries = git(repo, "reflog", "show", "--format=%H", ref)
    for commit in set(entries.splitlines()) - {head}:
        if git(repo, "merge-base", "--is-ancestor", commit, head, optional=True) is None:
            raise ValueError("branch reflog contains commits outside the verified head; preserve workspace")


def cleanup_local(repo, state, evidence, checkpoint, *, finish=True, retire_remote=None):
    # Imported here so this module can also be loaded independently by tests.
    from session import git, workspace_branch

    if state["phase"] == "complete":
        return
    pr = state["pr"]
    branch = state["branch"]
    if (
        state["phase"] not in {"shipped", "cleaning"}
        or not pr
        or evidence["merged"] is not True
        or evidence["head"] != pr["head"]
        or evidence["branch"] != branch
    ):
        raise ValueError("merged PR identity and recorded head must match")
    outcomes = state.setdefault("retirement", {})
    outcomes["merged_head"] = pr["head"]
    checkpoint()
    workspace = Path(state["workspace"])
    ref = f"refs/heads/{branch}"
    exists = workspace.exists()
    if state["ownership"] == "host":
        registrations = git(repo, "worktree", "list", "--porcelain", "-z").split("\0")
        if exists or f"worktree {workspace}" in registrations:
            raise ValueError("host-owned workspace must be retired by the host")
    elif not exists and state["phase"] != "cleaning":
        raise ValueError("workspace is missing before cleanup")
    if exists:
        if workspace_branch(workspace) != ref:
            raise ValueError("workspace branch changed; preserve workspace")
        if git(workspace, "rev-parse", "HEAD") != pr["head"]:
            raise ValueError("workspace contains a different commit; preserve workspace")
        if git(workspace, "status", "--porcelain", "--untracked-files=all", "--ignored"):
            raise ValueError("workspace contains changed, untracked or ignored files")
        verify_reflog(repo, ref, pr["head"])
        state["phase"] = "cleaning"
        checkpoint()
    tip = git(repo, "show-ref", "--verify", "--hash", ref, optional=True)
    if tip is not None and tip != pr["head"]:
        raise ValueError("local branch tip changed; preserve branch")
    if not exists and tip is not None:
        if git(repo, "for-each-ref", "--format=%(worktreepath)", ref):
            raise ValueError("local branch is checked out; preserve branch")
        verify_reflog(repo, ref, tip)
    if retire_remote is not None:
        retire_remote()
        outcomes["remote"] = True
        checkpoint()
    if exists:
        git(repo, "worktree", "remove", str(workspace))
    outcomes["workspace"] = True
    checkpoint()
    tip = git(repo, "show-ref", "--verify", "--hash", ref, optional=True)
    if tip is not None:
        if tip != pr["head"]:
            raise ValueError("local branch tip changed; preserve branch")
        verify_reflog(repo, ref, tip)
        checkout = git(repo, "for-each-ref", "--format=%(worktreepath)", ref)
        if checkout:
            raise ValueError("local branch is checked out; preserve branch")
        git(repo, "update-ref", "-d", ref, tip)
    outcomes["branch"] = True
    if finish:
        state.update(phase="complete", cleanup="complete")
    else:
        state["cleanup"] = "local-complete"
    checkpoint()


def delete_remote_branch(repo, branch, head):
    from session import git

    ref = f"refs/heads/{branch}"
    git(repo, "check-ref-format", ref)
    remote = git(repo, "ls-remote", "--refs", "origin", ref)
    if not remote:
        return
    if remote != f"{head}\t{ref}":
        raise ValueError("remote branch tip changed; preserve branch")
    git(repo, "push", f"--force-with-lease={ref}:{head}", "origin", f":{ref}")


def github_repository(repo):
    import re

    from session import git

    pattern = r"(?:https://github\.com/|git@github\.com:|ssh://git@github\.com/)([A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+)"
    urls = [
        git(repo, "remote", "get-url", "origin"),
        git(repo, "remote", "get-url", "--push", "--all", "origin"),
    ]
    matches = [re.fullmatch(pattern, url.removesuffix(".git")) for url in urls]
    if any(match is None for match in matches) or matches[0][1].lower() != matches[1][1].lower():
        raise ValueError("origin must fetch and push to the same GitHub repository")
    return matches[0][1].lower()


def github_pr(repository, number, base, branch):
    import json
    import subprocess

    result = subprocess.run(
        ["gh", "pr", "view", str(number), "--repo", f"github.com/{repository}",
         "--json", "number,state,baseRefName,headRefName,headRefOid,isCrossRepository"],
        capture_output=True, text=True, timeout=30, check=False,
    )
    if result.returncode:
        raise ValueError("GitHub PR lookup failed")
    pr = json.loads(result.stdout)
    if (
        pr.get("number") != number
        or pr.get("baseRefName") != base
        or pr.get("headRefName") != branch
        or pr.get("isCrossRepository") is not False
    ):
        raise ValueError("GitHub PR repository or branch identity mismatch")
    return {"merged": pr["state"] == "MERGED", "head": pr["headRefOid"],
            "branch": pr["headRefName"], "state": pr["state"]}
