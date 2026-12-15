"""Heman Dev session operations for trusted local Git repositories."""
import argparse
import hashlib
from contextlib import contextmanager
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
            if output.tell() > 1024 * 1024:
                raise ValueError("session journal size limit exceeded")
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


@contextmanager
def writer_lock(path):
    lock = path.with_name("writer.lock")
    try:
        lock.mkdir()
    except FileExistsError as error:
        raise ValueError("session is locked; verify the previous writer has stopped before recovery") from error
    try:
        yield
    finally:
        lock.rmdir()


def start(repo, root, args):
    if args.manual_attachment and not args.host_workspace:
        raise ValueError("manual attachment requires --host-workspace")
    requested = args.scope is not None or args.hours is not None or args.operation or args.eligible_merge
    if requested and (args.lane in READ_ONLY or not args.scope or "publish" not in args.operation):
        raise ValueError("start delivery requires a coding lane, bounded scope and publish operation")
    if args.lane in READ_ONLY:
        return {"lane": args.lane, "phase": "read-only"}
    if requested:
        if args.hours is None:
            args.hours = 24
        validate_delivery_bounds(args.scope, args.hours)
    outcomes = reconcile(root, repo)
    if outcomes:
        print(json.dumps({"reconciliation": outcomes}), file=sys.stderr)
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
        base_branch=base, base_ref=ref, base_commit=commit, branch=branch, lane=args.lane,
        phase="provisioning", spec=None, plan=None, spec_approved=False,
        plan_approved=False, pr=None, cleanup="pending",
    )
    initialize_v4(state)
    if args.manual_attachment:
        state["attachment"] = "manual"
    if requested:
        state["delivery_authorization"] = authorize_delivery(
            {**state, "phase": initial_phase(args.lane)}, repo, args
        )
    root.mkdir(mode=0o700, exist_ok=True)
    directory.mkdir(mode=0o700)
    path = directory / "state.json"
    with writer_lock(path):
        fence_legacy_writer(path)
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


def require_visible_index(workspace):
    """Git status can hide edits to assume-unchanged and sparse entries."""
    entries = git(workspace, "ls-files", "-v", "-z").split("\0")
    if any(row and (row[0].islower() or row[0] == "S") for row in entries):
        raise ValueError("index flags hide possible edits, preserve workspace for inspection")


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
    def preflight():
        require_visible_index(workspace)
        if workspace_branch(workspace) != ref:
            raise ValueError("workspace branch moved; preserve workspace for review")
        if git(workspace, "status", "--porcelain", "--untracked-files=all", "--ignored"):
            raise ValueError("preserve workspace with uncommitted, untracked or ignored files")
        if git(workspace, "rev-parse", "HEAD") != state["base_commit"]:
            raise ValueError("preserve workspace with commits beyond its starting point")
        verify_reflog(common, ref, state["base_commit"], workspace=workspace)

    if workspace.exists():
        preflight()
        state["phase"] = "aborting"
        save(path, state)
        preflight()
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


def artifact_digest(workspace, name):
    if not isinstance(name, str) or not name:
        raise ValueError("record the required artifact before approval")
    artifact = Path(name)
    if artifact.is_absolute() or ".." in artifact.parts or artifact.suffix.lower() != ".md":
        raise ValueError("artifact path must be relative Markdown within the workspace")
    source = workspace / artifact
    if source.resolve() != source or not source.is_file():
        raise ValueError("artifact must be a regular file within the workspace")
    with source.open("rb") as stream:
        data = stream.read(1024 * 1024 + 1)
    if len(data) > 1024 * 1024 or not data.decode("utf-8").strip() or b"\0" in data:
        raise ValueError("expected nonempty UTF-8 Markdown up to one MiB")
    return hashlib.sha256(data).hexdigest()


def require_artifact(state, workspace, kind):
    if artifact_digest(workspace, state[kind]) != state.get(kind + "_digest"):
        raise ValueError("artifact changed, record and review it before approval")


def require_verification(state, workspace):
    check = state.get("coordination", {}).get("checks", {}).get("suite")
    if (state.get("verified") is not True or not isinstance(check, list) or len(check) != 5
            or check[:2] != [state["revision"], state["base_branch"]]):
        raise ValueError("record current lead suite evidence in verify")
    verify_evidence(workspace, state, check[2:])


def record_pr(state, workspace, number):
    from cleanup import github_pr, github_repository

    previous = state["pr"]
    if state["phase"] != "verify" or number < 1:
        raise ValueError("a positive PR number and verify phase are required")
    require_verification(state, workspace)
    repository = github_repository(workspace)
    from native_merge import require_disabled
    require_disabled(repository)
    if previous and (previous["number"] != number or previous["repository"] != repository):
        raise ValueError("only the original PR can be re-recorded")
    evidence = github_pr(repository, number, state["base_branch"], state["branch"])
    if evidence["state"] not in {"OPEN", "MERGED"} or evidence["head"] != git(workspace, "rev-parse", "HEAD"):
        raise ValueError("open or merged PR must match the local HEAD")
    if evidence["state"] == "OPEN" and evidence["base_sha"] != state["coordination"]["checks"]["suite"][2]:
        raise ValueError("open PR base differs from verified base, refresh and reverify")
    if previous and previous["head"] != evidence["head"]:
        require_candidate(state, workspace)
    state.pop("lead_retry", None)
    state.pop("cancelled_fix", None)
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
    if evidence["merged"]:
        state["cleanup_blocked"] = True
        save(path, state)
    workspace = Path(state["workspace"])
    if state["ownership"] == "session" and workspace != path.parent / "workspace":
        raise ValueError("session-owned workspace path does not match the journal")
    if workspace.exists() and Path(git(workspace, "rev-parse", "--path-format=absolute",
                                      "--git-common-dir")).resolve() != repo:
        raise ValueError("workspace belongs to a different repository")
    if state["cleanup"] != "local-complete":
        cleanup_local(repo, state, evidence, lambda: save(path, state), finish=False,
                      retire_remote=lambda: delete_remote_branch(repo, state["branch"], pr["head"]))
    else:
        # 4.0.0 could retire local resources before a failed refresh without
        # storing the result SHA. Reconstruct evidence, never repeat deletion.
        from cleanup import verified_result

        retirement = state.setdefault("retirement", {})
        result = evidence.get("result")
        if (not evidence["merged"] or evidence["head"] != pr["head"] or not result
                or retirement.get("merged_head", pr["head"]) != pr["head"]
                or retirement.get("result", result) != result):
            raise ValueError("merged PR head no longer matches recorded evidence")
        tree = verified_result(repo, state["base_branch"], pr["head"], result)
        if retirement.get("tree", tree) != tree:
            raise ValueError("merged tree no longer matches recorded evidence")
        retirement.update(merged_head=pr["head"], result=result, tree=tree)
        save(path, state)
    refresh_origin(repo)
    state.update(phase="complete", cleanup="complete", cleanup_blocked=False)
    save(path, state)


def delivery_scope_valid(scope):
    return isinstance(scope, str) and bool(scope.strip()) and len(scope) <= 4000


def validate_delivery_bounds(scope, hours):
    if not delivery_scope_valid(scope):
        raise ValueError("bounded scope is required")
    if not 1 <= hours <= DELIVERY_MAX_HOURS:
        raise ValueError(f"authorization must last between 1 and {DELIVERY_MAX_HOURS} hours")


def authorize_delivery(state, workspace, args):
    from cleanup import github_repository

    if "delivery_authorization" in state:
        raise ValueError("existing authorization cannot be overwritten")
    if state["phase"] not in {"spec", "plan", "build"} or state["pr"] or state.get("verification_started"):
        raise ValueError("authorization must be recorded before verification and publication")
    validate_delivery_bounds(args.scope, args.hours)
    operations = set(args.operation)
    if args.eligible_merge:
        operations.add("merge-request")
    if operations and args.mode != "autonomous":
        raise ValueError("automatic operations require autonomous mode")
    from native_merge import require_disabled
    repository = github_repository(workspace)
    require_disabled(repository)
    now = int(time())
    return {
        "version": 1, "scope": args.scope, "mode": args.mode,
        "operations": sorted(operations), "eligible_merge": args.eligible_merge,
        "base_branch": state["base_branch"], "base_commit": state["base_commit"],
        "session": state["id"], "repository": repository,
        "issued_at": now, "expires_at": now + args.hours * 3600,
    }


def initialize_v4(state):
    state.update(schema=403, held=False, revision=1, decisions=[])


def fence_legacy_writer(path):
    # 3.x acquires lock via mkdir for every mutation. A permanent regular
    # file blocks those writers, including between migration and journal save.
    lock = path.with_name("lock")
    try:
        lock.touch(mode=0o600, exist_ok=False)
    except FileExistsError:
        if lock.is_symlink() or not lock.is_file() or lock.stat().st_size:
            raise ValueError("session is locked by a previous writer") from None


def replay(decisions):
    if not isinstance(decisions, list):
        raise ValueError("invalid decision history")
    held = False
    blocked = set()
    for revision, event in enumerate(decisions, 2):
        action, op, reason = event["action"], event["operation"], event["reason"]
        if (type(event["revision"]) is not int or event["revision"] != revision
                or not isinstance(reason, str) or not reason.strip()
                or len(reason) > 1000 or not reason.isprintable()
                or (op is not None and action != "restrict")):
            raise ValueError("invalid decision or revision")
        if "affected" in event:
            from coordination import LABEL

            keys = event["affected"]
            if (action != "narrow" or not isinstance(keys, list) or not 1 <= len(keys) <= 4
                    or not all(map(LABEL.fullmatch, keys)) or len(set(keys)) != len(keys)):
                raise ValueError("invalid assignment selection")
        if action == "restrict" and op in DELIVERY_PHASES:
            blocked.add(op)
        elif action in ("narrow", "local-only"):
            # Changed scope cannot silently inherit the old automatic grant.
            blocked.update(DELIVERY_PHASES)
        elif action == "hold" and not held:
            held = True
        elif action == "release" and held:
            held = False
        elif action != "note":
            raise ValueError("invalid decision transition")
    return held, blocked


def decision_check(state):
    if type(state.get("schema")) is not int or state["schema"] != 403:
        raise ValueError("unsupported session schema, inspect status read-only")
    held, blocked = replay(state["decisions"])
    if (type(state["revision"]) is not int or state["revision"] != len(state["decisions"]) + 1
            or state["held"] is not held):
        raise ValueError("decision history mismatch")
    return blocked


def decide(state, args):
    if args.revision != state["revision"]:
        raise ValueError("stale scope revision")
    state["revision"] += 1
    state["decisions"].append(dict(revision=state["revision"], action=args.action,
                                  reason=args.reason, operation=args.operation, at=int(time())))
    if args.affected:
        active = state.get("coordination", {}).get("active", {})
        if len(args.affected) > 4 or any(key not in active for key in args.affected):
            raise ValueError("expected active assignment keys")
        state["decisions"][-1]["affected"] = args.affected
    state["held"], _ = replay(state["decisions"])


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
    mode = approval.get("mode")
    if mode not in DELIVERY_MODES or not delivery_scope_valid(approval.get("scope")):
        raise ValueError("bounded delivery authorization required")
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
        or (mode != "autonomous" and operations)
        or any(not isinstance(item, str) or item not in DELIVERY_PHASES for item in operations)
        or approval.get("eligible_merge") is not ("merge-request" in operations)
    ):
        raise ValueError("delivery operation is not authorized")
    blocked = decision_check(state)
    if state["held"]:
        raise ValueError("session is on hold")
    if blocked:
        remaining = [op for op in operations if op not in blocked]
        return {**approval, "operations": remaining, "eligible_merge": "merge-request" in remaining}
    return approval


def bind_candidate(state, workspace):
    """A retry can bind once, either at verify or after the verified commit."""
    from coordination import reserved_fix

    slot = state.get("lead_retry")
    if not slot or "candidate" in slot:
        return
    candidate = git(workspace, "rev-parse", "HEAD")
    previous = state["pr"]["head"]
    if (candidate in (slot["start"], previous) or reserved_fix(state, candidate)
            or git(workspace, "status", "--porcelain", "--untracked-files=all", "--ignore-submodules=none")):
        return
    if not re.fullmatch(r"[0-9a-f]{40}(?:[0-9a-f]{24})?", previous):
        raise ValueError("invalid previous head")
    git(workspace, "--no-replace-objects", "merge-base", "--is-ancestor", previous, candidate)
    slot["candidate"] = candidate


def retry_checkpoint(state, workspace):
    """Only a spent slot bound to this PR and immutable HEAD can publish."""
    slot = state.get("lead_retry")
    spent = state.get("coordination", {}).get("limits", {}).get("pr", 0)
    if (not slot or slot["previous"] != state["pr"] or not 1 <= spent <= 3
            or slot["ordinal"] != spent):
        return "retry-limit" if spent >= 3 else "reserve-retry"
    if "candidate" not in slot:
        return "bind-verified-candidate"
    if (slot["candidate"] != git(workspace, "rev-parse", "HEAD")
            or git(workspace, "status", "--porcelain", "--untracked-files=all", "--ignore-submodules=none")):
        return "reconcile-candidate"
    return None


def require_candidate(state, workspace):
    step = retry_checkpoint(state, workspace)
    if step:
        raise ValueError(f"replacement requires a matching retry reservation ({step})")


def check_delivery(state, workspace, identifier, operation):
    approval = validated_grant(state, workspace, identifier)
    if operation not in approval["operations"]:
        raise ValueError("delivery operation is not authorized or restricted")
    if state["phase"] not in DELIVERY_PHASES[operation]:
        raise ValueError("delivery operation is unavailable in the current phase")
    from native_merge import require_disabled
    require_disabled(approval["repository"])
    if operation == "publish" and state["pr"] and "remediate" not in approval["operations"]:
        raise ValueError("replacement publication requires remediation authority")
    if operation == "publish":
        if state["pr"]:
            require_candidate(state, workspace)
        require_verification(state, workspace)
    if operation == "remediate":
        pending = state.get("pending_repair")
        if pending:
            require_visible_index(workspace)
            if (pending["previous"] != state["pr"]
                    or pending["fix"] != git(workspace, "rev-parse", "HEAD")
                    or git(workspace, "status", "--porcelain", "--untracked-files=all", "--ignore-submodules=none")):
                raise ValueError("pending repair must match clean candidate")
        elif state.get("coordination", {}).get("limits", {}).get("pr", 0) >= 3:
            raise ValueError("PR retry budget exhausted")
    if operation == "merge-request" and state.get("cancelled_fix"):
        raise ValueError("replan preserved fix before merge")
    if operation != "publish":
        pr = state["pr"]
        if (
            not isinstance(pr, dict) or pr.get("repository") != approval["repository"]
            or type(pr.get("number")) is not int or pr["number"] < 1
            or not isinstance(pr.get("head"), str)
            or not re.fullmatch(r"(?:[0-9a-f]{40}|[0-9a-f]{64})", pr["head"])
        ):
            raise ValueError("recorded pull request must match delivery authorization")
        if operation == "merge-request" and pr["head"] != git(workspace, "rev-parse", "HEAD"):
            raise ValueError("recorded pull request and local head must match")
        return {**approval, "pull_request": pr}
    return approval


def next_checkpoint(state, workspace, identifier):
    """Describe remaining agent work. Never execute or grant an operation."""
    phase = state["phase"]
    if phase not in {"spec", "plan", "build", "verify", "shipped"}:
        raise ValueError("resume or reconcile the session before checking delivery")
    result = {"phase": phase, "next": phase}
    operations = []
    if state.get("coordination", {}).get("active"):
        from coordination import worker_details

        return {"phase": phase, "next": "resolve-workers", "workers": worker_details(state)}
    if "delivery_authorization" in state and decision_check(state) == set(DELIVERY_PHASES):
        result["operations"] = []
    elif "delivery_authorization" in state:
        approval = validated_grant(state, workspace, identifier)
        operations = approval["operations"]
        result.update(scope=approval["scope"], operations=operations)
    if phase == "verify":
        can_publish = "publish" in operations and (not state["pr"] or "remediate" in operations)
        result["next"] = ("review-for-publication" if can_publish
                          else "check-direct-instructions")
        if can_publish and state["pr"]:
            result["next"] = retry_checkpoint(state, workspace) or result["next"]
        if result["next"] in ("review-for-publication", "check-direct-instructions"):
            from coordination import suite_after_notes

            prior = suite_after_notes(state)
            try:
                if prior:
                    verify_evidence(workspace, state, prior)
                else:
                    require_verification(state, workspace)
            except ValueError:
                result["next" if can_publish else "local_status"] = "verify-candidate"
            else:
                if prior:
                    result["next" if can_publish else "local_status"] = "reuse-candidate"
                elif not can_publish:
                    result["local_status"] = "verified"
    elif phase == "shipped":
        from cleanup import github_repository

        pr = state["pr"]
        if (not isinstance(pr, dict) or pr.get("repository") != github_repository(workspace)
                or type(pr.get("number")) is not int or pr["number"] < 1
                or not re.fullmatch(r"[0-9a-f]{40}(?:[0-9a-f]{24})?", pr.get("head", ""))):
            raise ValueError("invalid recorded pull request or head")
        head = git(workspace, "rev-parse", "HEAD")
        # 401 cancellations retained the attempted SHA without a marker.
        from coordination import reserved_fix

        if state.get("cancelled_fix") == head or (pr["head"] != head and reserved_fix(state, head)):
            exhausted = state.get("coordination", {}).get("limits", {}).get("pr", 0) >= 3
            result["next"] = "retry-limit" if exhausted else "replan-preserved-fix"
            return result
        if pr["head"] != head:
            raise ValueError("recorded pull request and local head must match")
        from native_merge import require_disabled
        require_disabled(pr["repository"])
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


def verify_evidence(workspace, state, values):
    """Re-read local Git facts before accepting or reusing a lead check."""
    require_visible_index(workspace)
    base = state["base_branch"]
    git(workspace, "check-ref-format", f"refs/heads/{base}")
    refs = [f"refs/heads/{base}", f"refs/remotes/origin/{base}"]
    if "base_ref" in state:
        if state["base_ref"] not in refs:
            raise ValueError("unknown base for evidence")
        refs = [state["base_ref"]]
    # Pre-4.0.1 records lack the selected ref. Require unambiguous local evidence.
    tips = {git(workspace, "rev-parse", "--verify", f"{ref}^{{commit}}", optional=True)
            for ref in refs} - {None}
    if (tips != {values[0]} or git(workspace, "rev-parse", "HEAD") != values[1]
            or git(workspace, "status", "--porcelain", "--untracked-files=all", "--ignore-submodules=none")):
        raise ValueError("evidence requires the current base and HEAD and a clean workspace")
    if (base == "main" and state.get("delivery_authorization", {}).get("repository")
            == "hadhwaryu/heman-skills"):
        from release_version import check_commit

        check_commit(git, workspace, values[0], values[1])


def confirm_owner(prompt):
    """Ask the local device owner. Never accept an agent-supplied answer."""
    if sys.platform != "darwin":
        raise ValueError("owner confirmation requires macOS")
    program = """
import Foundation
import LocalAuthentication
let context = LAContext()
context.evaluatePolicy(.deviceOwnerAuthentication, localizedReason: CommandLine.arguments.last!) {
    success, _ in
    guard success else { exit(1) }
    print("owner-confirmed")
    exit(0)
}
dispatchMain()
"""
    result = subprocess.run(
        ["/usr/bin/swift", "-e", program, prompt], cwd="/", stdin=subprocess.DEVNULL,
        env={"PATH": "/usr/bin:/bin", "HOME": str(Path.home())},
        capture_output=True, timeout=100, check=False,
    )
    if result.returncode != 0 or result.stdout != b"owner-confirmed\n":
        raise ValueError("owner confirmation unavailable or declined")


def validate_batch(log, scope, spent, head, workspace):
    """Only the next verified descendant can consume the same owner's window."""
    window = log.get("review_batch", {})
    previous = window.get("last_head")
    if (window.get("scope") != scope or window.get("last") != spent
            or type(window.get("first")) is not int or not 0 <= spent - window["first"] < 2
            or type(window.get("started")) is not int or not 0 <= time() - window["started"] < 86400
            or not isinstance(previous, str) or not re.fullmatch("[a-f0-9]{40}(?:[a-f0-9]{24})?", previous)
            or previous == head or git(workspace, "merge-base", previous, head) != previous):
        raise ValueError("no current owner batch for this verified descendant")


def owner_review(state, workspace, args):
    """Reserve one named correction. Only explicit batches allow continuation."""
    from coordination import LABEL, SHA
    log = state["coordination"]
    batch = args.action in ("owner-batch", "continue-review")
    if (state["phase"] != "verify" or state["pr"] is not None or state["held"]
            or args.revision != state["revision"] or log["active"]
            or state.get("pending_repair") or state.get("cancelled_fix")
            or not LABEL.fullmatch(args.key) or len(args.values) != (3 if batch else 1)
            or not LABEL.fullmatch(args.values[0])):
        raise ValueError("expected an idle prepublication review, defect and approach")
    attempts = log["attempts"]
    prior = attempts.get(args.key, [])
    spent = log["limits"]["review"]
    count = sum("review" in item["budgets"] for group in attempts.values() for item in group)
    approach = args.values[0]
    if (type(spent) is not int or spent < 3 or spent != count
            or len(prior) >= 3 or any(item["approach"] == approach for item in prior)
            or (args.key not in attempts and len(attempts) >= 128)):
        raise ValueError("expected exhausted, documented review attempts and a fresh approach")
    require_verification(state, workspace)
    _, target, base, head, _ = log["checks"]["suite"]
    if not SHA.fullmatch(head) or not SHA.fullmatch(base):
        raise ValueError("invalid review evidence")
    branch = state["branch"]
    scope = dict(session=state["id"], repo=state["repo"], branch=branch,
                 revision=args.revision, base=base, target=target)
    if batch:
        reviewer, reviewed = args.values[1:]
        if (not LABEL.fullmatch(reviewer) or reviewer in ("self", "root", "author", "unknown")
                or reviewed != head):
            raise ValueError("record independent reviewer and exact reviewed head")
    if args.action == "continue-review":
        validate_batch(log, scope, spent, head, workspace)
    else:
        permission = ("up to three local corrections within 24 hours on this task"
                      if batch else f"local correction {spent + 1} only")
        confirm_owner(
            f"Approve {permission}: {args.key} / {approach}\n"
            f"Session {state['id']} revision {args.revision}\n"
            f"HEAD {head}\nBase {base}\n{ascii(state['repo'])} {ascii(branch)} to {ascii(target)}"
        )
    require_verification(state, workspace)
    if git(workspace, "symbolic-ref", "HEAD") != f"refs/heads/{branch}":
        raise ValueError("branch changed during confirmation")
    receipt = dict(revision=args.revision, head=head, base=base, approved_at=int(time()),
                   session=state["id"], target=target, branch=branch, ordinal=spent + 1)
    if batch:
        if args.action == "owner-batch":
            log["review_batch"] = dict(scope=scope, first=spent + 1, started=receipt["approved_at"])
        window = log["review_batch"]
        window["last_head"] = head
        window["last"] = spent + 1
        receipt.update(batch_first=window["first"], reviewer=reviewer)
    else:
        log.pop("review_batch", None)
    attempts.setdefault(args.key, []).append(
        dict(approach=approach, budgets=["review"], owner=receipt))
    log["limits"]["review"] += 1
    state["verified"] = False


def mutate(path, args, root):
    if args.command == "status":
        return read_journal(path)
    if path.parent.is_symlink():
        raise ValueError("unexpected journal link")
    with writer_lock(path):
        state = read_journal(path)
        if state.get("id") != path.parent.name or state.get("repo") != str(root.parent):
            raise ValueError("session identity mismatch")
        if state.get("ownership") not in ("host", "session"):
            raise ValueError("unknown workspace ownership")
        if args.command == "reconcile" and state["phase"] not in ("shipped", "cleaning"):
            return None
        if args.command == "migrate" and state.get("schema") != 403 and state.get("promotion"):
            raise ValueError("reconcile pending promotion with the trusted prior helper before migration")
        legacy = "schema" not in state
        if legacy:
            if args.command != "migrate" or any(k in state for k in ("revision", "held", "decisions")):
                raise ValueError("inspect legacy session then migrate before writing")
            fence_legacy_writer(path)
            # A legacy transaction could have finished between the read and fence.
            if read_journal(path) != state:
                raise ValueError("session changed during migration")
            initialize_v4(state)
        upgrade = args.command == "migrate" and type(state["schema"]) is int and state["schema"] in (4, 401, 402)
        if upgrade:
            prior_schema = state["schema"]
            state["schema"] = 403
        decision_check(state)
        fence = path.with_name("lock")
        if fence.is_symlink() or not fence.is_file() or fence.stat().st_size:
            raise ValueError("missing legacy writer fence")
        if args.command == "migrate":
            if legacy or upgrade:
                from coordination import migrate_limits

                if legacy or prior_schema != 402:
                    migrate_limits(state, args)
                elif args.pr_used is not None or args.review_used is not None:
                    raise ValueError("402 already tracks usage, preserve its totals")
                if state.get("verified") or state["phase"] == "verify":
                    state["verification_started"] = True
                    state["verified"] = False
                save(path, state)
            elif args.pr_used is not None or args.review_used is not None:
                raise ValueError("retry totals can only be supplied at migration")
            return state
        if args.command == "decide":
            decide(state, args)
            save(path, state)
            return state
        if state["held"]:
            if args.command == "coordinate" and args.action == "stop":
                from coordination import record

                record(state, args.revision, args.action, args.key, args.values)
                save(path, state)
                return state
            if args.command == "next":
                return {"phase": state["phase"], "next": "held"}
            raise ValueError("session is on hold")
        if (args.command in {"cleanup", "reconcile"}
                and any(event["action"] == "local-only" for event in state["decisions"])):
            raise ValueError("local-only restriction blocks remote retirement")
        if state.get("pending_repair"):
            if args.command == "next":
                return {"phase": state["phase"], "next": "recover-repair"}
            if (args.command in {"abort", "cleanup", "reconcile", "record-pr", "transition", "coordinate"}
                    or (args.command == "check-delivery" and args.operation != "remediate")):
                raise ValueError("recover pending repair before proceeding")
        if state.get("coordination", {}).get("active") and args.command in {
                "reserve-repair", "recover-repair", "cancel-repair",
                "abort", "cleanup", "reconcile", "check-delivery", "transition", "record-pr", "approve-spec"}:
            raise ValueError("resolve active assignments before proceeding")
        if args.command == "reconcile":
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
            if state.get("cleanup_blocked"):
                return "blocked"
            cleanup_pr(root.parent, path, state, automatic=True)
            return "complete" if state["phase"] == "complete" else "pending"
        if args.command == "cleanup":
            cleanup_pr(root.parent, path, state)
            return state
        workspace = Path(state["workspace"])
        if args.command == "resume" and (state.get("delivery_authorization") or state.get("pr")):
            from cleanup import github_repository
            from native_merge import require_disabled

            repository = github_repository(workspace if workspace.exists() else root.parent)
            for key in ("delivery_authorization", "pr"):
                recorded = state.get(key)
                if recorded is not None and (
                    not isinstance(recorded, dict) or recorded.get("repository") != repository
                ):
                    raise ValueError("delivery origin mismatch during resume")
            require_disabled(repository)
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
        if pending and args.command != "resume":
            raise ValueError("resume the pending branch promotion first")
        if pending and current == f'refs/heads/{state["branch"]}':
            # Rename did not happen. Keep the proposal and retry from spec.
            del state["promotion"]
        elif pending and current == f"refs/heads/{pending}":
            require_artifact(state, workspace, "spec")
            state.update(branch=pending, phase="plan", spec_approved=True)
            del state["promotion"]
            save(path, state)
        if current != f'refs/heads/{state["branch"]}':
            raise ValueError("workspace branch identity mismatch")
        if args.command == "next":
            return next_checkpoint(state, workspace, args.id)
        if args.command == "coordinate" and args.action in ("owner-review", "owner-batch", "continue-review"):
            owner_review(state, workspace, args)
            save(path, state)
            return state
        if args.command == "coordinate":
            from coordination import record

            if args.action == "verified" and state.get("coordination", {}).get("active"):
                raise ValueError("resolve active assignments before lead verification")
            record(state, args.revision, args.action, args.key, args.values)
            if args.action in ("assign", "retry") and state["phase"] == "verify":
                state["verified"] = False
            if args.action == "retry" and state["pr"]:
                state["lead_retry"] = {
                    "previous": state["pr"].copy(),
                    "ordinal": state["coordination"]["limits"]["pr"],
                    "start": git(workspace, "rev-parse", "HEAD"),
                }
            if args.action in ("verified", "reuse"):
                verify_evidence(workspace, state, args.values)
                if args.action == "verified" and args.key == "suite" and state["phase"] == "verify":
                    state["verified"] = True
                    bind_candidate(state, workspace)
        elif args.command in ("reserve-repair", "recover-repair", "cancel-repair"):
            from repairs import operate

            previous = dict(state["pr"])
            operate(state, args, workspace)
            if args.command == "recover-repair":
                previous["head"] = args.fix
            if state["pr"] != previous:
                raise ValueError("repair must preserve PR identity and expected head")
        elif args.command == "abort":
            state = abort(path, state, root.parent, workspace)
        elif args.command == "resume":
            if state["phase"] == "provisioning":
                state["phase"] = initial_phase(state["lane"])
        elif args.command == "approve-spec":
            if state["phase"] != "spec":
                raise ValueError("spec approval requires the spec phase")
            require_artifact(state, workspace, "spec")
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
            digest = artifact_digest(workspace, args.path)
            key = args.kind + "_digest"
            if state[args.kind + "_approved"] and digest != state.get(key):
                raise ValueError("cannot replace an approved artifact")
            state[args.kind] = args.path
            state[key] = digest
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
                require_artifact(state, workspace, "plan")
                state["plan_approved"] = True
            state["phase"] = args.phase
            state["verified"] = False
            if args.phase == "verify":
                state["verification_started"] = True
                bind_candidate(state, workspace)
        save(path, state)
        return state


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
    begin.add_argument("--manual-attachment", action="store_true")
    begin.add_argument("--expect-endpoint", choices=("local", "publish", "merge"),
                       help="Check the intended endpoint against explicit flags without granting authority")
    begin.add_argument("--scope")
    begin.add_argument("--operation", action="append", choices=("publish", "remediate"), default=[])
    begin.add_argument("--eligible-merge", action="store_true")
    begin.add_argument("--hours", type=int)
    begin.set_defaults(mode="autonomous")
    coordination = commands.add_parser("coordinate")
    coordination.add_argument("id")
    coordination.add_argument("revision", type=int)
    coordination.add_argument("action")
    coordination.add_argument("key")
    coordination.add_argument("values", nargs="*")
    for name in ("reserve-repair", "recover-repair", "cancel-repair"):
        repair = commands.add_parser(name)
        repair.add_argument("id")
        if name == "reserve-repair":
            repair.add_argument("base")
            repair.add_argument("old_head")
        repair.add_argument("fix")
        if name != "reserve-repair":
            repair.add_argument("--reviewed-base")
        if name == "reserve-repair":
            repair.add_argument("floor", type=int)
            repair.add_argument("--defect", default="operator")
            repair.add_argument("--review", action="store_true")
    decision = commands.add_parser("decide")
    decision.add_argument("--affected", action="append")
    decision.add_argument("id")
    decision.add_argument("action", choices=("hold", "release", "restrict", "narrow", "note", "local-only"))
    decision.add_argument("--revision", required=True, type=int)
    decision.add_argument("--reason", required=True)
    decision.add_argument("--operation", choices=tuple(DELIVERY_PHASES))
    for name in ("migrate", "status", "next", "resume", "approve-spec", "transition", "abort", "record", "record-pr", "cleanup", "authorize-delivery", "check-delivery"):
        command = commands.add_parser(name)
        command.add_argument("id")
        if name == "migrate":
            command.add_argument("--pr-used", type=int, choices=range(4))
            command.add_argument("--review-used", type=int, choices=range(4))
        elif name == "authorize-delivery":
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
            if args.expect_endpoint:
                endpoint = "merge" if args.eligible_merge else (
                    "publish" if "publish" in args.operation else "local")
                if args.expect_endpoint != endpoint:
                    raise ValueError(f"delivery endpoint mismatch: expected {args.expect_endpoint}, "
                                     f"flags select {endpoint}. Recheck trusted instructions.")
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
    except (KeyError, TypeError, AttributeError, RecursionError):
        parser.exit(1, "invalid session record\n")
    except (OSError, ValueError, subprocess.TimeoutExpired) as error:
        parser.exit(1, f"{error}\n")


if __name__ == "__main__":
    main()
