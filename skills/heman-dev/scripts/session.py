"""Heman Dev session operations for trusted local Git repositories."""
import argparse
import json
import os
import re
import stat
import subprocess
import sys
import tempfile
import uuid
from pathlib import Path
from time import time

READ_ONLY = ("chat", "review", "audit")
DELIVERY_MODES = ("interactive", "autonomous", "strict")
DELIVERY_PHASES = {
    "publish": {"verify"},
    "remediate": {"shipped"},
    "merge-request": {"shipped"},
}
DELIVERY_MAX_HOURS = 168
PREFIXES = {"hotfix": "fix", "update": "update", "cleanup": "refactor"}
TRANSITIONS = {
    "plan": {"build"},
    "build": {"verify"},
    "verify": {"build"},
    "shipped": {"build"},
}


def git(repo, *args, optional=False):
    result = subprocess.run(
        ["git", "-C", str(repo), *args], capture_output=True,
        text=True, timeout=60, check=False,
    )
    if result.returncode:
        if optional:
            return None
        raise ValueError(f"Git {args[0]} failed (exit {result.returncode})")
    return result.stdout.strip()


def branch_name(prefix, slug):
    if not slug or not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", slug) or len(slug) > 64:
        raise ValueError("slug must be lowercase kebab case, up to 64 characters")
    return f"{prefix}/{slug}"


def save(path, state):
    with tempfile.NamedTemporaryFile(dir=path.parent, mode="w", delete=False) as output:
        temporary = Path(output.name)
        try:
            json.dump(state, output)
            output.flush()
            os.fsync(output.fileno())
            temporary.replace(path)
        finally:
            temporary.unlink(missing_ok=True)


def base_ref(repo, explicit):
    if explicit is not None:
        git(repo, "check-ref-format", "--branch", explicit)
        if explicit.startswith("-") or explicit.startswith("@"):
            raise ValueError("base must name a local branch")
        return explicit, f"refs/heads/{explicit}"
    remote = git(repo, "symbolic-ref", "refs/remotes/origin/HEAD", optional=True)
    if remote and remote.startswith("refs/remotes/origin/"):
        return remote.removeprefix("refs/remotes/origin/"), remote
    if git(repo, "remote"):
        raise ValueError("remote default branch is unknown; supply --base or configure origin/HEAD")
    primary = git(repo, "worktree", "list", "--porcelain").splitlines()
    for line in primary[1:]:
        if not line:
            break
        if line.startswith("branch refs/heads/"):
            ref = line.removeprefix("branch ")
            if git(repo, "for-each-ref", "--format=%(refname)", "refs/heads").splitlines() == [ref]:
                return ref.removeprefix("refs/heads/"), ref
    raise ValueError("default branch is unknown; supply --base with a local branch")


def start(repo, root, args):
    requested = args.scope is not None or args.hours is not None or args.operation or args.eligible_merge
    if requested and (args.lane in READ_ONLY or not args.scope or "publish" not in args.operation):
        raise ValueError("start delivery requires a coding lane, bounded scope and publish operation")
    if args.lane in READ_ONLY:
        return {"lane": args.lane, "phase": "read-only"}
    identifier = uuid.uuid4().hex
    branch = (
        f"wip/{identifier}" if args.lane == "feature"
        else branch_name(PREFIXES[args.lane], args.slug)
    )
    if git(repo, "show-ref", "--verify", "--quiet", f"refs/heads/{branch}", optional=True) is not None:
        raise ValueError(f"branch already exists: {branch}")
    base, ref = base_ref(repo, args.base)
    commit = git(repo, "rev-parse", "--verify", f"{ref}^{{commit}}")
    directory = root / identifier
    workspace = repo if args.host_workspace else directory / "workspace"
    if args.host_workspace:
        if git(repo, "rev-parse", "--absolute-git-dir") == str(root.parent):
            raise ValueError("host workspace must be a linked worktree")
        if git(repo, "symbolic-ref", "-q", "HEAD", optional=True):
            raise ValueError("new host session requires a detached linked worktree")
        if git(repo, "status", "--porcelain", "--untracked-files=all") or git(repo, "rev-parse", "HEAD") != commit:
            raise ValueError("new host workspace must be clean and at the selected base")
    state = dict(
        id=identifier, repo=str(root.parent), workspace=str(workspace),
        ownership="host" if args.host_workspace else "session",
        base_branch=base, base_commit=commit, branch=branch, lane=args.lane,
        phase="provisioning", spec=None, plan=None, spec_approved=False,
        plan_approved=False, pr=None, cleanup="pending",
    )
    if requested:
        if args.hours is None:
            args.hours = 24
        state["delivery_authorization"] = authorize_delivery(
            {**state, "phase": initial_phase(args.lane)}, repo, args
        )
    root.mkdir(mode=0o700, exist_ok=True)
    directory.mkdir(mode=0o700)
    path = directory / "state.json"
    save(path, state)
    try:
        if args.host_workspace:
            git(repo, "switch", "-c", branch)
        else:
            git(repo, "worktree", "add", "-b", branch, str(workspace), commit)
    except (ValueError, subprocess.TimeoutExpired) as error:
        raise ValueError(f"session {identifier} provisioning interrupted: {error}") from error
    state["phase"] = initial_phase(state["lane"])
    save(path, state)
    return state


def initial_phase(lane):
    return {"feature": "spec", "hotfix": "build"}.get(lane, "plan")


def workspace_branch(workspace):
    return git(workspace, "symbolic-ref", "-q", "HEAD", optional=True)


def abort(path, state, common, workspace):
    from cleanup import verify_reflog

    if state["phase"] == "aborted":
        return state
    if state["ownership"] != "session":
        raise ValueError("host workspace preserved; use the host workspace controls")
    if state["phase"] == "shipped" or state["pr"] is not None:
        raise ValueError("shipped session preserved; resolve the pull request first")
    branch = state["branch"]
    ref = f"refs/heads/{branch}"
    if workspace.exists():
        if workspace_branch(workspace) != ref:
            raise ValueError("workspace branch moved; preserve workspace for review")
        if git(workspace, "status", "--porcelain", "--untracked-files=all", "--ignored"):
            raise ValueError("preserve workspace with uncommitted, untracked or ignored files")
        if git(workspace, "rev-parse", "HEAD") != state["base_commit"]:
            raise ValueError("preserve workspace with commits beyond its starting point")
        verify_reflog(common, ref, state["base_commit"])
        state["phase"] = "aborting"
        save(path, state)
        git(common, "worktree", "remove", str(workspace))
    elif state["phase"] != "aborting":
        raise ValueError("workspace missing; preserve branch for review")
    tip = git(common, "show-ref", "--verify", "--hash", ref, optional=True)
    if tip is not None:
        if tip != state["base_commit"]:
            raise ValueError("preserve branch whose tip moved during abort")
        verify_reflog(common, ref, tip)
        git(common, "branch", "-d", "--", branch)
    state.update(phase="aborted", cleanup="complete")
    return state


def refresh_origin(repo):
    git(repo, "fetch", "--prune", "--no-tags", "--no-prune-tags", "--refmap=",
        "origin", "+refs/heads/*:refs/remotes/origin/*")


def record_pr(state, workspace, number):
    from cleanup import github_pr, github_repository

    previous = state["pr"]
    if state["phase"] != "verify" or number < 1:
        raise ValueError("a positive PR number and verify phase are required")
    repository = github_repository(workspace)
    if previous and (previous["number"] != number or previous["repository"] != repository):
        raise ValueError("only the original PR can be re-recorded")
    evidence = github_pr(repository, number, state["base_branch"], state["branch"])
    if evidence["state"] not in {"OPEN", "MERGED"} or evidence["head"] != git(workspace, "rev-parse", "HEAD"):
        raise ValueError("open or merged PR must match the local HEAD")
    state.update(pr={"number": number, "head": evidence["head"], "repository": repository},
                 phase="shipped")


def cleanup_pr(repo, path, state, *, automatic=False):
    from cleanup import cleanup_local, delete_remote_branch, github_pr, github_repository

    if state["phase"] == "complete":
        return
    pr = state["pr"]
    if not pr or github_repository(repo) != pr["repository"]:
        raise ValueError("original GitHub PR repository must match origin")
    evidence = github_pr(pr["repository"], pr["number"], state["base_branch"], state["branch"])
    if automatic and evidence["merged"] is False:
        return
    workspace = Path(state["workspace"])
    if state["ownership"] == "session" and workspace != path.parent / "workspace":
        raise ValueError("session-owned workspace path does not match the journal")
    if workspace.exists() and Path(git(workspace, "rev-parse", "--path-format=absolute",
                                      "--git-common-dir")).resolve() != repo:
        raise ValueError("workspace belongs to a different repository")
    if state["cleanup"] != "local-complete":
        cleanup_local(repo, state, evidence, lambda: save(path, state), finish=False,
                      retire_remote=lambda: delete_remote_branch(repo, state["branch"], pr["head"]))
    elif not evidence["merged"] or evidence["head"] != pr["head"]:
        raise ValueError("merged PR head no longer matches recorded evidence")
    refresh_origin(repo)
    state.update(phase="complete", cleanup="complete")
    save(path, state)


def delivery_scope_valid(scope):
    return isinstance(scope, str) and bool(scope.strip()) and len(scope) <= 4000


def authorize_delivery(state, workspace, args):
    from cleanup import github_repository

    if "delivery_authorization" in state:
        raise ValueError("existing authorization cannot be overwritten")
    if state["phase"] not in {"spec", "plan", "build"} or state["pr"] or state.get("verified"):
        raise ValueError("authorization must be recorded before verification and publication")
    if not delivery_scope_valid(args.scope):
        raise ValueError("bounded scope is required")
    if not 1 <= args.hours <= DELIVERY_MAX_HOURS:
        raise ValueError(f"authorization must last between 1 and {DELIVERY_MAX_HOURS} hours")
    operations = set(args.operation)
    if args.eligible_merge:
        operations.add("merge-request")
    if operations and args.mode != "autonomous":
        raise ValueError("automatic operations require autonomous mode")
    now = int(time())
    return {
        "version": 1, "scope": args.scope, "mode": args.mode,
        "operations": sorted(operations), "eligible_merge": args.eligible_merge,
        "base_branch": state["base_branch"], "base_commit": state["base_commit"],
        "session": state["id"], "repository": github_repository(workspace),
        "issued_at": now, "expires_at": now + args.hours * 3600,
    }


def validated_grant(state, workspace, identifier):
    from cleanup import github_repository

    approval = state.get("delivery_authorization")
    if not isinstance(approval, dict) or type(approval.get("version")) is not int or approval["version"] != 1:
        raise ValueError("current delivery authorization required")
    if (
        approval.get("session") != identifier or state["id"] != identifier
        or approval.get("base_branch") != state["base_branch"]
        or approval.get("base_commit") != state["base_commit"]
        or approval.get("repository") != github_repository(workspace)
    ):
        raise ValueError("delivery authorization identity mismatch")
    if approval.get("mode") != "autonomous" or not delivery_scope_valid(approval.get("scope")):
        raise ValueError("bounded autonomous delivery authorization required")
    issued, expires = approval.get("issued_at"), approval.get("expires_at")
    if (
        type(issued) is not int or type(expires) is not int
        or not issued <= int(time()) < expires
        or not 0 < expires - issued <= DELIVERY_MAX_HOURS * 3600
    ):
        raise ValueError("delivery authorization is expired or has invalid timestamps")
    operations = approval.get("operations")
    if (
        not isinstance(operations, list)
        or any(not isinstance(item, str) or item not in DELIVERY_PHASES for item in operations)
        or approval.get("eligible_merge") is not ("merge-request" in operations)
    ):
        raise ValueError("delivery operation is not authorized")
    return approval


def check_delivery(state, workspace, identifier, operation):
    approval = validated_grant(state, workspace, identifier)
    if operation not in approval["operations"]:
        raise ValueError("delivery operation is not authorized")
    if state["phase"] not in DELIVERY_PHASES[operation]:
        raise ValueError("delivery operation is unavailable in the current phase")
    if operation != "publish":
        pr = state["pr"]
        if (
            not isinstance(pr, dict) or pr.get("repository") != approval["repository"]
            or type(pr.get("number")) is not int or pr["number"] < 1
            or not isinstance(pr.get("head"), str)
            or not re.fullmatch(r"(?:[0-9a-f]{40}|[0-9a-f]{64})", pr["head"])
        ):
            raise ValueError("recorded pull request must match delivery authorization")
        return {**approval, "pull_request": pr}
    return approval


def next_checkpoint(state, workspace, identifier):
    """Describe remaining agent work. Never execute or grant an operation."""
    phase = state["phase"]
    if phase not in {"spec", "plan", "build", "verify", "shipped"}:
        raise ValueError("resume or reconcile the session before checking delivery")
    result = {"phase": phase, "next": phase}
    operations = []
    if "delivery_authorization" in state:
        approval = validated_grant(state, workspace, identifier)
        operations = approval["operations"]
        result.update(scope=approval["scope"], operations=operations)
    if phase == "verify":
        result["next"] = ("review-for-publication" if "publish" in operations
                          else "check-direct-instructions")
    elif phase == "shipped":
        from cleanup import github_repository

        pr = state["pr"]
        if (not isinstance(pr, dict) or pr.get("repository") != github_repository(workspace)
                or type(pr.get("number")) is not int or pr["number"] < 1
                or pr.get("head") != git(workspace, "rev-parse", "HEAD")):
            raise ValueError("recorded pull request and local head must match")
        result["next"] = ("monitor-and-check-merge" if "merge-request" in operations
                          else "monitor-pr")
    return result


def read_journal(path):
    limit = 1024 * 1024
    if not path.is_file() or path.is_symlink():
        raise ValueError("expected regular session journal")
    flags = os.O_RDONLY | getattr(os, "O_NONBLOCK", 0) | getattr(os, "O_NOFOLLOW", 0)
    with os.fdopen(os.open(path, flags), "rb") as stream:
        if not stat.S_ISREG(os.fstat(stream.fileno()).st_mode):
            raise ValueError("expected regular session journal")
        data = stream.read(limit + 1)
    if len(data) > limit:
        raise ValueError("session journal exceeds size limit")
    state = json.loads(data.decode("utf-8"))
    if not isinstance(state, dict):
        raise ValueError("invalid session journal")
    return state


def reconcile(root, active):
    """Recheck recorded GitHub PRs independently under their session locks."""
    results = {}
    for path in sorted(root.glob("*/state.json")):
        identifier = path.parent.name
        if not re.fullmatch(r"[0-9a-f]{32}", identifier):
            continue
        try:
            if path.is_symlink() or path.parent.is_symlink():
                raise ValueError("unexpected journal link")
            args = argparse.Namespace(command="reconcile", active=active)
            outcome = mutate(path, args, root)
            if outcome:
                results[identifier] = outcome
        except (OSError, ValueError, KeyError, TypeError, AttributeError, RecursionError, subprocess.TimeoutExpired):
            results[identifier] = "blocked"
    return results


def mutate(path, args, root):
    if args.command == "status":
        return read_journal(path)
    lock = path.with_name("lock")
    try:
        lock.mkdir()
    except FileExistsError as error:
        raise ValueError("session is locked; verify the previous writer has stopped before recovery") from error
    try:
        state = read_journal(path)
        if args.command == "reconcile":
            if state["phase"] not in ("shipped", "cleaning"):
                return None
            branch = state["branch"]
            pr = state["pr"]
            if (state["id"] != path.parent.name or state["repo"] != str(root.parent)
                    or state["ownership"] not in ("session", "host")
                    or not re.fullmatch(r"(?:feat|fix|update|refactor)/[a-z0-9-]{1,64}", branch)
                    or branch == state["base_branch"]
                    or type(pr["number"]) is not int or pr["number"] <= 0
                    or not re.fullmatch(r"[0-9a-f]{40}|[0-9a-f]{64}", pr["head"])):
                raise ValueError("invalid cleanup record")
            workspace = Path(state["workspace"]).resolve()
            if args.active.is_relative_to(workspace) or Path.cwd().is_relative_to(workspace):
                return "active"
            cleanup_pr(root.parent, path, state, automatic=True)
            return "complete" if state["phase"] == "complete" else "pending"
        if args.command == "cleanup":
            cleanup_pr(root.parent, path, state)
            return state
        workspace = Path(state["workspace"])
        if args.command == "resume" and state["phase"] == "provisioning" and not workspace.exists():
            if state["ownership"] != "session" or workspace != path.parent / "workspace":
                raise ValueError("workspace ownership cannot be recovered automatically")
            git(root.parent, "worktree", "add", "-b", state["branch"],
                str(workspace), state["base_commit"])
        if args.command == "abort" and not workspace.exists():
            state = abort(path, state, root.parent, workspace)
            save(path, state)
            return state
        common = git(workspace, "rev-parse", "--path-format=absolute", "--git-common-dir")
        if Path(common).resolve() != root.parent or state["repo"] != str(root.parent):
            raise ValueError("workspace repository identity mismatch")
        current = workspace_branch(workspace)
        pending = state.get("promotion")
        if pending and args.command == "next":
            raise ValueError("resume the pending branch promotion first")
        if pending and current == f"refs/heads/{pending}":
            state.update(branch=pending, phase="plan", spec_approved=True)
            del state["promotion"]
            save(path, state)
        if current != f'refs/heads/{state["branch"]}':
            raise ValueError("workspace branch identity mismatch")
        if args.command == "next":
            return next_checkpoint(state, workspace, args.id)
        if args.command == "abort":
            state = abort(path, state, root.parent, workspace)
        elif args.command == "resume":
            if state["phase"] == "provisioning":
                state["phase"] = initial_phase(state["lane"])
        elif args.command == "approve-spec":
            if state["phase"] != "spec":
                raise ValueError("spec approval requires the spec phase")
            branch = branch_name("feat", args.slug)
            if git(workspace, "show-ref", "--verify", "--quiet", f"refs/heads/{branch}", optional=True) is not None:
                raise ValueError(f"branch already exists: {branch}")
            state["promotion"] = branch
            save(path, state)
            git(workspace, "branch", "-m", state["branch"], branch)
            if workspace_branch(workspace) != f"refs/heads/{branch}":
                raise ValueError("workspace moved during branch promotion; preserve it for review")
            del state["promotion"]
            state.update(branch=branch, phase="plan", spec_approved=True)
        elif args.command == "record":
            artifact = Path(args.path)
            if artifact.is_absolute() or ".." in artifact.parts or artifact.suffix.lower() != ".md":
                raise ValueError("artifact path must be relative Markdown within the workspace")
            source = (workspace / artifact).resolve()
            if not source.is_relative_to(workspace) or not source.is_file():
                raise ValueError("artifact must be a file within the workspace")
            state[args.kind] = str(artifact)
        elif args.command == "authorize-delivery":
            state["delivery_authorization"] = authorize_delivery(state, workspace, args)
        elif args.command == "check-delivery":
            return check_delivery(state, workspace, args.id, args.operation)
        elif args.command == "record-pr":
            record_pr(state, workspace, args.number)
        elif args.command == "transition":
            if args.phase not in TRANSITIONS.get(state["phase"], ()):
                raise ValueError(f'invalid transition from phase {state["phase"]}')
            if state["phase"] == "plan":
                state["plan_approved"] = True
            state["phase"] = args.phase
            if args.phase == "verify":
                state["verified"] = True
        save(path, state)
        return state
    finally:
        lock.rmdir()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo", type=Path, default=Path.cwd())
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("list")
    commands.add_parser("sync")
    commands.add_parser("reconcile")
    begin = commands.add_parser("start")
    begin.add_argument("lane", choices=(*READ_ONLY, "feature", *PREFIXES))
    begin.add_argument("slug", nargs="?")
    begin.add_argument("--base")
    begin.add_argument("--host-workspace", action="store_true")
    begin.add_argument("--scope")
    begin.add_argument("--operation", action="append", choices=("publish", "remediate"), default=[])
    begin.add_argument("--eligible-merge", action="store_true")
    begin.add_argument("--hours", type=int)
    begin.set_defaults(mode="autonomous")
    for name in ("status", "next", "resume", "approve-spec", "transition", "abort", "record", "record-pr", "cleanup", "authorize-delivery", "check-delivery"):
        command = commands.add_parser(name)
        command.add_argument("id")
        if name == "authorize-delivery":
            command.add_argument("--scope", required=True)
            command.add_argument("--mode", choices=DELIVERY_MODES, required=True)
            command.add_argument("--eligible-merge", action="store_true")
            command.add_argument("--operation", action="append", choices=("publish", "remediate"), default=[])
            command.add_argument("--hours", type=int, default=24)
        elif name == "check-delivery":
            command.add_argument("operation", choices=tuple(DELIVERY_PHASES))
        elif name == "approve-spec":
            command.add_argument("slug")
        elif name == "record":
            command.add_argument("kind", choices=("spec", "plan"))
            command.add_argument("path")
        elif name == "record-pr":
            command.add_argument("number", type=int)
        elif name == "transition":
            command.add_argument("phase")
    args = parser.parse_args()
    try:
        repo = args.repo.resolve()
        repo = Path(git(repo, "rev-parse", "--show-toplevel")).resolve()
        common = git(repo, "rev-parse", "--path-format=absolute", "--git-common-dir")
        root = Path(common).resolve() / "heman-dev"
        if args.command == "reconcile":
            result = reconcile(root, repo)
        elif args.command == "start":
            if args.lane not in READ_ONLY:
                outcomes = reconcile(root, repo)
                if outcomes:
                    print(json.dumps({"reconciliation": outcomes}), file=sys.stderr)
            result = start(repo, root, args)
        elif args.command == "sync":
            refresh_origin(repo)
            result = {"remote": "origin", "status": "fetched"}
        elif args.command == "list":
            result = [
                read_journal(path)
                for path in sorted(root.glob("*/state.json"))
                if re.fullmatch(r"[0-9a-f]{32}", path.parent.name)
            ]
        else:
            if not re.fullmatch(r"[0-9a-f]{32}", args.id):
                raise ValueError("invalid session ID")
            result = mutate(root / args.id / "state.json", args, root)
        print(json.dumps(result, sort_keys=True))
    except (OSError, ValueError, subprocess.TimeoutExpired) as error:
        parser.exit(1, f"{error}\n")


if __name__ == "__main__":
    main()
