"""Run the live delivery loop with a trusted, prebuilt documentation fix."""
import argparse
import json
import subprocess
import sys
from time import sleep
from dataclasses import asdict
from pathlib import Path

from .merge_gate import regular_files
from .remediation_budget import RemediationBudget
from .review_loop import COMMIT, REPOSITORY, run_review_loop
from .risk_classification import classify


def git(workspace, *args):
    return subprocess.run(
        ["git", "--no-replace-objects", "-C", str(workspace), *args], check=True,
        capture_output=True, text=True, timeout=45,
    ).stdout


def preflight_fix(workspace, submission, fix):
    if not COMMIT.fullmatch(fix):
        raise ValueError("fix must identify an exact commit")
    parents = git(workspace, "rev-list", "--parents", "-n", "1", fix).split()
    if parents != [fix, submission.head]:
        raise ValueError("fix must be a direct child of the reviewed head")
    records = git(
        workspace, "diff-tree", "--no-commit-id", "--raw", "--no-renames",
        "-r", "-z", submission.head, fix,
    ).split("\0")
    if records[-1] != "" or len(records) % 2 != 1:
        raise ValueError("unrecognized fix diff")
    files = []
    for info, path in zip(records[0:-1:2], records[1:-1:2]):
        old_mode, new_mode, _, _, status = info.removeprefix(":").split()
        if old_mode != "100644" or new_mode != "100644" or status != "M":
            raise ValueError("fix must modify regular documents without changing file modes")
        files.append({"status": "modified", "filename": path})
    if classify(files) != "low":
        raise ValueError("fix path requires human handling")


def low_risk_submission(provider, submission):
    if provider.current_submission() != submission:
        return False
    pull = provider.api(provider.pull_endpoint)
    if pull["head"]["repo"]["default_branch"] == provider.branch or not 0 < pull["changed_files"] <= 3:
        return False
    files = [
        item for page in provider.api(f"{provider.pull_endpoint}/files?per_page=100", pages=True)
        for item in page
    ]
    if len(files) != pull["changed_files"] or classify(files) != "low":
        return False
    paths = {entry["filename"] for entry in files}
    return all(
        regular_files(provider.api, provider.repo_endpoint, sha, paths)
        for sha in (submission.base, submission.head)
    ) and provider.current_submission() == submission


def reviewed_repair(binding, base, submission, fix, operations):
    """Trusted operator attestation for a verified, independently reviewed replacement."""
    expected = f"{submission.repository}:{submission.number}:{base}:{submission.base}:{submission.head}:{fix}"
    return binding == expected and {"publish", "remediate"}.issubset(operations)


def session_command(workspace, *args):
    helper = Path(__file__).resolve().parents[1] / "skills/heman-dev/scripts/session.py"
    result = subprocess.run(
        [sys.executable, str(helper), "--repo", str(workspace), *args],
        capture_output=True, check=True, timeout=60,
    )
    return json.loads(result.stdout)


def reserve_repair(workspace, args, candidate, ordinal, review):
    # Keep the existing operator-side ceiling as a second, conservative limit.
    # No publication unless the shared session has reserved this exact repair.
    if ordinal is None:
        return None
    flags = ["--defect", args.defect]
    if review:
        flags.append("--review")
    state = session_command(workspace, "reserve-repair", args.session, candidate.base,
                            candidate.head, args.fix, str(ordinal - 1), *flags)
    return state["coordination"]["limits"]["pr"]


def authorized(workspace, session, base, branch, submission, fix, binding):
    if git(workspace, "symbolic-ref", "--quiet", "HEAD").strip() != f"refs/heads/{branch}":
        return False
    grant = session_command(workspace, "check-delivery", session, "remediate")
    if not reviewed_repair(binding, base, submission, fix, grant["operations"]):
        return False
    return grant["base_branch"] == base and grant["pull_request"] == {
        "repository": submission.repository.lower(), "number": submission.number, "head": submission.head,
    }


def publish_fix(workspace, branch, submission, fix, current, authorize, *, run_git=git, pause=sleep):
    preflight_fix(workspace, submission, fix)
    if current() != submission or not authorize(submission):
        raise ValueError("submission or grant changed before publication")
    remote = f"https://github.com/{submission.repository}.git"
    ref = f"refs/heads/{branch}"
    # The direct-parent check guarantees a fast-forward. The lease requires
    # the old SHA atomically, even if the remote was rewound after preflight.
    run_git(workspace, "push", "--porcelain", "--no-follow-tags", "--recurse-submodules=no",
            f"--force-with-lease={ref}:{submission.head}",
            "--", remote, f"{fix}:{ref}")
    # A successful push can precede the PR API's updated snapshot.
    for _ in range(5):
        if current() != submission:
            break
        pause(1)
    return fix


def main():
    from .github_review import GitHubReview

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("repository")
    parser.add_argument("number", type=int)
    parser.add_argument("base")
    parser.add_argument("branch")
    parser.add_argument("workflow")
    parser.add_argument("reviewer", type=int, nargs="+")
    parser.add_argument("--pilot-actions-reviewer", action="store_true")
    parser.add_argument("--fix")
    parser.add_argument("--defect")
    parser.add_argument("--reviewed-repair")
    parser.add_argument("--workspace", type=Path)
    parser.add_argument("--session")
    parser.add_argument("--budget", type=Path)
    args = parser.parse_args()
    if not REPOSITORY.fullmatch(args.repository) or args.number < 1 or args.base == args.branch:
        parser.error("expected a repository, positive PR number and distinct base and feature branches")
    if args.fix and not all((args.workspace, args.session, args.budget, args.defect, args.reviewed_repair)):
        parser.error("--fix requires --workspace, --session, --budget, --defect and --reviewed-repair")

    try:
        provider = GitHubReview(args.repository, args.number, args.base, args.branch,
                                set(args.reviewer), args.workflow,
                                pilot_actions_reviewer=args.pilot_actions_reviewer)
        submission = provider.current_submission()
        if submission is None:
            raise ValueError("submission is unavailable")
        reserve = remediate = None
        if args.fix:
            workspace = args.workspace.resolve()
            database = args.budget.resolve()
            common = Path(git(workspace, "rev-parse", "--path-format=absolute",
                              "--git-common-dir").strip()).resolve()
            if database.is_relative_to(workspace) or database.is_relative_to(common):
                raise ValueError("budget must be outside the repository workspace and Git directory")
            preflight_fix(workspace, submission, args.fix)

            def authorize(candidate):
                return (
                    low_risk_submission(provider, candidate)
                    and authorized(workspace, args.session, args.base, args.branch,
                                   candidate, args.fix, args.reviewed_repair)
                )

            budget = RemediationBudget(database, authorize=authorize)

            def reserve(candidate, verdict):
                return reserve_repair(workspace, args, candidate, budget.reserve(candidate),
                                      verdict.status == "changes_requested")

            def remediate(candidate, checks, review):
                fix = publish_fix(workspace, args.branch, candidate, args.fix,
                                  provider.current_submission, authorize)
                session_command(workspace, "recover-repair", args.session, fix)
                return fix

        result = run_review_loop(
            submission, current_submission=provider.current_submission, check=provider.check,
            review=provider.review, trusted_reviewers=set(args.reviewer),
            reserve_with_verdict=reserve, remediate=remediate,
        )
    except (OSError, ValueError, KeyError, TypeError, AttributeError, subprocess.SubprocessError):
        print("submission or remediation prerequisites unavailable")
        return 1
    print(json.dumps(asdict(result)))
    return 0 if result.status == "verified" else 1


if __name__ == "__main__":
    raise SystemExit(main())
