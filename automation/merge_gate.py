"""Evaluate GitHub evidence from an operator-controlled checkout and policy."""
import argparse
from datetime import datetime
import json
import os
import re
import subprocess
from pathlib import Path

if __package__:
    from .risk_classification import classify
    from .routine_merge import attested, reviewed_base, verified_trees
else:
    from risk_classification import classify
    from routine_merge import attested, reviewed_base, verified_trees


def latest_reviews(reviews, reviewers, author):
    """Use submission time, never creation IDs or pagination order."""
    latest = {}
    times = {}
    for review in reviews:
        reviewer = review["user"]["id"]
        if reviewer not in reviewers or reviewer == author:
            continue
        if review["state"] not in {"APPROVED", "CHANGES_REQUESTED", "DISMISSED"}:
            continue
        # Require unambiguous UTC chronology whenever decisions compete.
        raw = review.get("submitted_at")
        stamp = None
        if raw is not None:
            if not isinstance(raw, str) or not re.fullmatch(
                    r"[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}Z", raw):
                raise ValueError("invalid review time")
            stamp = datetime.strptime(raw, "%Y-%m-%dT%H:%M:%SZ")
        seen = times.setdefault(reviewer, set())
        if seen and (stamp is None or None in seen or stamp in seen):
            raise ValueError("ambiguous review chronology")
        if not seen or stamp > latest[reviewer][0]:
            latest[reviewer] = (stamp, review)
        seen.add(stamp)
    return {key: entry[1] for key, entry in latest.items()}


def permitted_diff(repository, pr, files, policy):
    if "routine_review" in policy:
        return attested(repository, pr, files, policy["routine_review"], policy["reviewers"])
    return len(files) == pr["changed_files"] and classify(files) == "low"


def evaluate(*, repository, base, head, policy, pr, files, reviews, checks, protection):
    try:
        return _evaluate(repository, base, head, policy, pr, files, reviews, checks, protection)
    except (AttributeError, KeyError, TypeError, ValueError):
        return "invalid evidence"


def _evaluate(repository, base, head, policy, pr, files, reviews, checks, protection):
    if (
        not re.fullmatch(r"[0-9a-f]{40}", head)
        or pr["head"]["sha"] != head
        or pr["base"]["ref"] != base
        or any(pr[side]["repo"]["full_name"].lower() != repository.lower()
               for side in ("head", "base"))
        or pr["state"] != "open"
        or pr["draft"] is not False
    ):
        return "pull request scope changed"
    if not permitted_diff(repository, pr, files, policy):
        return "human review and merge required by risk policy"

    required = policy["checks"]
    reviewers = policy["reviewers"]
    if (
        not isinstance(required, dict) or not required
        or any(not name or type(app) is not int or app <= 0 or app == 15368
               for name, app in required.items())
        or not isinstance(reviewers, list) or not reviewers
        or any(type(reviewer) is not int or reviewer <= 0 for reviewer in reviewers)
    ):
        return "invalid trusted policy"
    status = protection["required_status_checks"]
    review_rule = protection["required_pull_request_reviews"]
    bypass = review_rule.get("bypass_pull_request_allowances", {})
    if (
        protection["enforce_admins"]["enabled"] is not True
        or protection["allow_force_pushes"]["enabled"] is not False
        or protection["allow_deletions"]["enabled"] is not False
        or status["strict"] is not True
        or review_rule["dismiss_stale_reviews"] is not True
        or review_rule["require_last_push_approval"] is not True
        or review_rule["required_approving_review_count"] < 1
        or any(bypass.values())
        or not set(required.items()).issubset(
            (item["context"], item["app_id"]) for item in status["checks"]
        )
    ):
        return "required protections are missing"

    latest = latest_reviews(reviews, reviewers, pr["user"]["id"])
    decisions = {key: (row["state"], row["commit_id"]) for key, row in latest.items()}
    bodies = {key: row.get("body") for key, row in latest.items()}
    if not any(value == ("APPROVED", head) for value in decisions.values()):
        return "independent approval is missing"
    if any(state == "CHANGES_REQUESTED" for state, _ in decisions.values()):
        return "independent reviewer requested changes"

    if "routine_review" in policy:
        reviewer = policy["routine_review"]["reviewer_id"]
        if (decisions.get(reviewer) != ("APPROVED", head)
                or not reviewed_base(bodies.get(reviewer), pr["base"]["sha"])):
            return "routine reviewer approval missing"

    for name, app_id in required.items():
        runs = [entry for entry in checks if entry["name"] == name and entry["app"]["id"] == app_id
                and entry["app"].get("slug") != "github-actions"]
        if not runs or any(
            entry["head_sha"] != head or entry["status"] != "completed"
            or entry["conclusion"] != "success" for entry in runs
        ):
            return "trusted checks are missing or unsuccessful"
    return "eligible"


def regular_files(api, endpoint, sha, paths):
    tree_sha = api(f"{endpoint}/git/commits/{sha}")["tree"]["sha"]
    if not re.fullmatch(r"[0-9a-f]{40}", tree_sha):
        return False
    tree = api(f"{endpoint}/git/trees/{tree_sha}")
    return tree.get("truncated", False) is False and paths.issubset(
        entry["path"] for entry in tree["tree"]
        if entry["type"] == "blob" and entry["mode"] in {"100644", "100755"}
    )


def github(endpoint, *, pages=False, token=None):
    command = ["gh", "api", "--hostname", "github.com"]
    if pages:
        command.extend(["--paginate", "--slurp"])
    response = subprocess.run(
        [*command, endpoint], capture_output=True, check=True, timeout=45,
        env=None if token is None else os.environ | {"GH_TOKEN": token},
    )
    return json.loads(response.stdout)


def fetch_decision(repository, base, number, head, policy, api=github):
    from urllib.parse import quote

    repo_endpoint = f"repos/{repository}"
    endpoint = f"{repo_endpoint}/pulls/{number}"
    pr = api(endpoint)
    if pr["number"] != number or pr["head"]["sha"] != head or pr["base"]["ref"] != base:
        return "pull request scope changed"
    if not 0 < pr["changed_files"] <= 100:
        return "human review and merge required by risk policy"
    files = [item for page in api(f"{endpoint}/files?per_page=100", pages=True) for item in page]
    if not permitted_diff(repository, pr, files, policy):
        return "human review and merge required by risk policy"
    paths = {entry["filename"] for entry in files}
    base_sha = pr["base"]["sha"]
    if "routine_review" in policy:
        if not verified_trees(api, repo_endpoint, base_sha, head, files):
            return "human review and merge required by risk policy"
    elif not re.fullmatch(r"[0-9a-f]{40}", base_sha) or not all(
        regular_files(api, repo_endpoint, sha, paths) for sha in (base_sha, head)
    ):
        return "human review and merge required by risk policy"
    decision = evaluate(
        repository=repository, base=base, head=head, policy=policy, pr=pr,
        files=files,
        reviews=[item for page in api(f"{endpoint}/reviews?per_page=100", pages=True) for item in page],
        checks=[
            item for page in api(
                f"{repo_endpoint}/commits/{head}/check-runs?per_page=100&filter=latest", pages=True,
            ) for item in page["check_runs"]
        ],
        protection=api(f"{repo_endpoint}/branches/{quote(base, safe='')}/protection"),
    )
    latest = api(endpoint)
    fields = ("head", "base", "state", "draft", "changed_files", "updated_at")
    if any(pr.get(field) != latest.get(field) for field in fields):
        return "pull request changed during evaluation"
    return decision


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("repository")
    parser.add_argument("base")
    parser.add_argument("number", type=int)
    parser.add_argument("head")
    parser.add_argument("policy", type=Path)
    args = parser.parse_args()
    if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9-]*/[A-Za-z0-9_.-]+", args.repository):
        parser.error("expected OWNER/REPOSITORY")
    if args.number < 1 or not re.fullmatch(r"[0-9a-f]{40}", args.head):
        parser.error("expected a positive PR number and exact head SHA")
    try:
        decision = fetch_decision(
            args.repository, args.base, args.number, args.head,
            json.loads(args.policy.read_text(encoding="utf-8")),
        )
    except (OSError, ValueError, KeyError, TypeError, AttributeError, IndexError,
            subprocess.SubprocessError):
        decision = "trusted GitHub evidence unavailable"
    print(decision)
    return 0 if decision == "eligible" else 1


if __name__ == "__main__":
    raise SystemExit(main())
