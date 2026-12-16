"""Local Git cleanup given trusted, independently verified PR evidence."""
import re
from pathlib import Path


def oid(value):
    if not isinstance(value, str) or not re.fullmatch(r"[0-9a-f]{40}(?:[0-9a-f]{24})?", value):
        raise ValueError("missing or invalid merge evidence")
    return value


def target_tip(repo, base):
    from session import git

    ref = f"refs/heads/{base}"
    git(repo, "check-ref-format", ref)
    tip, _, returned_ref = git(repo, "ls-remote", "--refs", "origin", ref).partition("\t")
    if returned_ref != ref:
        raise ValueError("missing or ambiguous destination")
    oid(tip)
    if git(repo, "--no-replace-objects", "cat-file", "-e", f"{tip}^{{commit}}", optional=True) is None:
        git(repo, "fetch", "--no-tags", "--no-write-fetch-head", "--refmap=", "origin", tip)
    return tip


def verified_result(repo, base, head, result):
    """Reconstruct integration at the reported result, even after the target advanced."""
    from session import git

    def read(*args):
        return git(repo, "--no-replace-objects", *args)

    oid(head)
    oid(result)
    tip = target_tip(repo, base)
    read("merge-base", "--is-ancestor", result, tip)
    parents = read("show", "-s", "--format=%P", result).split()
    if len(parents) not in (1, 2) or (len(parents) == 2 and parents[1] != head):
        raise ValueError("unexpected merge parents")
    actual = oid(read("rev-parse", f"{result}^{{tree}}"))

    def matches(prior, submitted, tree):
        return git(repo, "--no-replace-objects", "merge-tree", "--write-tree",
                   prior, submitted, optional=True) == tree

    if matches(parents[0], head, actual):
        return actual
    # Multi-commit rebase may rewrite the same line repeatedly. Before using
    # an earlier base, prove every intervening tree matches the submitted
    # series. Comparing only the final tree could hide dropped target work.
    if len(parents) == 1:
        series = read("rev-list", "--reverse", "--max-count=101", f"{parents[0]}..{head}").split()
        if 1 < len(series) <= 100:
            base = oid(read("rev-parse", "--verify", f"{result}~{len(series)}"))
            history = read("log", "--first-parent", "--reverse", "--format=%T %P",
                           f"--max-count={len(series)}", f"{base}..{result}").splitlines()
            if len(history) == len(series) and all(
                len(row.split()) == 2 and matches(base, submitted, row.split()[0])
                for row, submitted in zip(history, series)
            ):
                return actual
    raise ValueError("merged tree does not match submitted work, preserve resources")


def verify_reflog(repo, ref, head, *, workspace=None):
    """Branch history omits commits made while this worktree was detached."""
    from session import git

    def history(path, name):
        # An empty worktree HEAD log silently falls back to the branch log
        # in "git reflog show HEAD". Require the independent log itself.
        if name == "HEAD":
            log = Path(git(path, "rev-parse", "--path-format=absolute", "--git-path", "logs/HEAD"))
            if log.is_symlink() or not log.is_file() or not log.stat().st_size:
                raise ValueError("missing worktree HEAD reflog; preserve workspace")
        entries = git(path, "--no-replace-objects", "reflog", "show", "--format=%H", name).splitlines()
        if not entries or entries[0] != head:
            raise ValueError("missing or stale reflog; preserve workspace")
        return set(entries)

    branch = history(repo, ref)
    commits = branch if workspace is None else branch | history(workspace, "HEAD")
    for commit in commits - {head}:
        oid(commit)
        if git(repo, "--no-replace-objects", "merge-base", "--is-ancestor", commit, head,
               optional=True) is not None:
            continue
        # Keep the existing branch-rewind veto. A detached-only visit is safe
        # when a durable local ref outside this session retains that commit.
        if commit not in branch and git(
            repo, "--no-replace-objects", "for-each-ref", "--contains", commit, "--format=%(refname)",
            "refs/heads", "refs/tags", "refs/archive"
        ):
            continue
        raise ValueError("reflog contains unverified history; preserve workspace")


def cleanup_local(repo, state, evidence, checkpoint, *, finish=True, retire_remote=None):
    # Imported here so this module can also be loaded independently by tests.
    from session import git, workspace_branch, require_visible_index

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
    result = evidence.get("result")
    tree = verified_result(repo, state["base_branch"], pr["head"], result)
    outcomes = state.setdefault("retirement", {})
    if outcomes.get("result", result) != result:
        raise ValueError("provider result changed during cleanup")
    outcomes.update(result=result, tree=tree)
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

    def check_workspace():
        require_visible_index(workspace)
        if workspace_branch(workspace) != ref:
            raise ValueError("workspace branch changed; preserve workspace")
        if git(workspace, "rev-parse", "HEAD") != pr["head"]:
            raise ValueError("workspace contains a different commit; preserve workspace")
        if git(workspace, "status", "--porcelain", "--untracked-files=all", "--ignored"):
            raise ValueError("workspace contains changed, untracked or ignored files")
        verify_reflog(repo, ref, pr["head"], workspace=workspace)

    if exists:
        check_workspace()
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
        if outcomes.get("remote") or outcomes.get("remote_pending"):
            # A branch recreated after confirmed retirement is a new resource,
            # even when it points at the originally reviewed commit.
            if remote_branch(repo, branch):
                raise ValueError("remote branch still present or recreated; reconcile before cleanup")
        else:
            # Persist intent before a write whose response can be lost.
            outcomes["remote_pending"] = True
            checkpoint()
            retire_remote()
        outcomes.pop("remote_pending", None)
        outcomes["remote"] = True
        checkpoint()
    if exists:
        # The remote call and checkpoint can race a user switching branches.
        check_workspace()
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


def remote_branch(repo, branch):
    from session import git

    ref = f"refs/heads/{branch}"
    git(repo, "check-ref-format", ref)
    return git(repo, "ls-remote", "--refs", "origin", ref)


def delete_remote_branch(repo, branch, head):
    from session import git

    ref = f"refs/heads/{branch}"
    remote = remote_branch(repo, branch)
    if not remote:
        return
    if remote != f"{head}\t{ref}":
        raise ValueError("remote branch tip changed; preserve branch")
    git(repo, "push", f"--force-with-lease={ref}:{head}", "origin", f":{ref}")
    if remote_branch(repo, branch):
        raise ValueError("remote branch still exists after deletion; preserve local work")


def github_repository(repo):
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
         "--json", "number,state,baseRefName,baseRefOid,headRefName,headRefOid,isCrossRepository,mergeCommit"],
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
            "branch": pr["headRefName"], "state": pr["state"],
            "base_sha": pr.get("baseRefOid"), "result": (pr.get("mergeCommit") or {}).get("oid")}
