"""Heman Dev session operations for trusted local Git repositories."""
import argparse
import json
import os
import re
import subprocess
import sys
import tempfile
import uuid
from pathlib import Path

READ_ONLY = ("chat", "review", "audit")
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
    root.mkdir(mode=0o700, exist_ok=True)
    directory.mkdir(mode=0o700)
    state = dict(
        id=identifier, repo=str(root.parent), workspace=str(workspace),
        ownership="host" if args.host_workspace else "session",
        base_branch=base, base_commit=commit, branch=branch, lane=args.lane,
        phase="provisioning", spec=None, plan=None, spec_approved=False,
        plan_approved=False, pr=None, cleanup="pending",
    )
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


def cleanup_pr(repo, path, state):
    from cleanup import cleanup_local, delete_remote_branch, github_pr, github_repository

    if state["phase"] == "complete":
        return
    pr = state["pr"]
    if not pr or github_repository(repo) != pr["repository"]:
        raise ValueError("original GitHub PR repository must match origin")
    evidence = github_pr(pr["repository"], pr["number"], state["base_branch"], state["branch"])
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


def mutate(path, args, root):
    if args.command == "status":
        return json.loads(path.read_text())
    lock = path.with_name("lock")
    try:
        lock.mkdir()
    except FileExistsError as error:
        raise ValueError("session is locked; verify the previous writer has stopped before recovery") from error
    try:
        state = json.loads(path.read_text())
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
        if pending and current == f"refs/heads/{pending}":
            state.update(branch=pending, phase="plan", spec_approved=True)
            del state["promotion"]
            save(path, state)
        if current != f'refs/heads/{state["branch"]}':
            raise ValueError("workspace branch identity mismatch")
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
            if state["phase"] not in {"spec", "plan", "build"} or state["pr"]:
                raise ValueError("authorization must be recorded before verification and publication")
            if not args.scope.strip() or len(args.scope) > 4000:
                raise ValueError("bounded scope is required")
            if state.get("delivery_authorization"):
                raise ValueError("existing authorization cannot be overwritten")
            state["delivery_authorization"] = {
                "scope": args.scope, "mode": args.mode,
                "eligible_merge": args.mode == "autonomous" and args.eligible_merge,
                "base_branch": state["base_branch"], "session": state["id"],
            }
        elif args.command == "record-pr":
            record_pr(state, workspace, args.number)
        elif args.command == "transition":
            if args.phase not in TRANSITIONS.get(state["phase"], ()):
                raise ValueError(f'invalid transition from phase {state["phase"]}')
            if state["phase"] == "plan":
                state["plan_approved"] = True
            state["phase"] = args.phase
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
    begin = commands.add_parser("start")
    begin.add_argument("lane", choices=(*READ_ONLY, "feature", *PREFIXES))
    begin.add_argument("slug", nargs="?")
    begin.add_argument("--base")
    begin.add_argument("--host-workspace", action="store_true")
    for name in ("status", "resume", "approve-spec", "transition", "abort", "record", "record-pr", "cleanup", "authorize-delivery"):
        command = commands.add_parser(name)
        command.add_argument("id")
        if name == "authorize-delivery":
            command.add_argument("--scope", required=True)
            command.add_argument("--mode", choices=("interactive", "autonomous", "strict"), required=True)
            command.add_argument("--eligible-merge", action="store_true")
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
        if args.command == "start":
            result = start(repo, root, args)
        elif args.command == "sync":
            refresh_origin(repo)
            result = {"remote": "origin", "status": "fetched"}
        elif args.command == "list":
            result = [
                json.loads(path.read_text())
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
