"""Publish a dedicated GitHub App check on a verified merge-queue commit."""

import argparse
import hashlib
import hmac
import json
import os
import re
import subprocess
from pathlib import Path
from time import time
from urllib.parse import quote

from .github_remediation import low_risk_submission
from .github_review import GitHubReview
from .merge_gate import github
from .merge_target import SHA, matches_target
from .review_loop import REPOSITORY
from .routine_merge import attested, verified_trees

MAX_EVENT_BYTES = 1024 * 1024


def check_name(base_ref):
    digest = hashlib.sha256(f"refs/heads/{base_ref}".encode()).hexdigest()
    return f"heman-merge-queue/{digest}"


def verify_signature(body, header, key):
    expected = "sha256=" + hmac.new(key, body, hashlib.sha256).hexdigest()
    return (
        isinstance(header, str) and re.fullmatch(r"sha256=[0-9a-f]{64}", header) is not None
        and hmac.compare_digest(expected, header)
    )


def allows_queue(ruleset, base_ref, app_id):
    if ruleset["enforcement"] != "active" or ruleset["bypass_actors"] != []:
        return False
    if ruleset["target"] != "branch":
        return False
    rules = {rule["type"]: rule.get("parameters", {}) for rule in ruleset["rules"]}
    queue = rules["merge_queue"]
    return (
        queue["grouping_strategy"] == "ALLGREEN"
        and queue["max_entries_to_build"] == 1
        and queue["min_entries_to_merge"] == 1
        and queue["max_entries_to_merge"] == 1
        and queue["merge_method"] == "SQUASH"
        and rules["pull_request"]["required_approving_review_count"] >= 1
        and rules["pull_request"]["dismiss_stale_reviews_on_push"] is True
        and rules["pull_request"]["require_last_push_approval"] is True
        and "non_fast_forward" in rules
        and "deletion" in rules
        and any(
            check["context"] == check_name(base_ref) and check["integration_id"] == app_id
            for check in rules["required_status_checks"]["required_status_checks"]
        )
        and ruleset["conditions"]["ref_name"] == {"include": [f"refs/heads/{base_ref}"], "exclude": []}
    )


def evaluate_group(event, grant, *, api=github, now=time, provider_factory=GitHubReview):
    """Return the immutable queue SHA only when every authoritative check passes."""
    try:
        return _evaluate(event, grant, api, int(now()), provider_factory)
    except (AttributeError, IndexError, KeyError, TypeError, ValueError, OSError,
            subprocess.SubprocessError):
        return None


def authorized_event(event, grant, now):
    return (
        grant["eligible_merge"] is True
        and type(grant["expires_at"]) is int and now < grant["expires_at"]
        and REPOSITORY.fullmatch(grant["repository"]) is not None
        and type(grant["number"]) is int and grant["number"] > 0
        and type(grant["app_id"]) is int and grant["app_id"] > 0 and grant["app_id"] != 15368
        and type(grant["ruleset_id"]) is int and grant["ruleset_id"] > 0
        and event["repository"]["id"] == grant["repository_id"]
        and event["repository"]["full_name"].lower() == grant["repository"].lower()
    )


def reviewed_head(grant, api, provider_factory):
    provider = provider_factory(
        grant["repository"], grant["number"], grant["base_ref"], grant["head_ref"],
        grant["reviewers"], grant["workflow"], api=api,
    )
    submission = provider.current_submission()
    if submission is None or submission.base != grant["base_sha"] or submission.head != grant["head_sha"]:
        return False
    checks = provider.check(submission)
    if "routine_review" in grant:
        review = provider.review(submission, attester=grant["routine_review"]["reviewer_id"])
    else:
        review = provider.review(submission)
    if (checks is None or checks.submission != submission or checks.status != "passed"
            or review is None or review.submission != submission or review.status != "approved"):
        return False
    if "routine_review" not in grant:
        return low_risk_submission(provider, submission)

    endpoint = f"repos/{grant['repository']}"
    pull_endpoint = f"{endpoint}/pulls/{grant['number']}"
    pull = api(pull_endpoint)
    assessment = grant["routine_review"]
    if (not matches_target(grant, pull) or not 0 < pull["changed_files"] <= 100
            or pull["head"]["repo"]["default_branch"] == grant["head_ref"]
            or review.reviewer_id != assessment["reviewer_id"]):
        return False
    files = [item for page in api(f"{pull_endpoint}/files?per_page=100", pages=True)
             for item in page]
    return (attested(grant["repository"], pull, files, assessment, grant["reviewers"])
            and verified_trees(api, endpoint, submission.base, submission.head, files)
            and provider.current_submission() == submission)


def evaluate_admission(event, grant, *, api=github, now=time, provider_factory=GitHubReview):
    """Check the GitHub-generated test merge before GitHub admits it to the queue."""
    try:
        if (
            not authorized_event(event, grant, int(now()))
            or event["action"] not in {"opened", "reopened", "synchronize", "edited", "submitted"}
            or not matches_target(grant, event["pull_request"])
        ):
            return None
        endpoint = f"repos/{grant['repository']}"
        pull_endpoint = f"{endpoint}/pulls/{grant['number']}"
        pull = api(pull_endpoint)
        if not matches_target(grant, pull) or pull["mergeable"] is not True:
            return None
        candidate = pull["merge_commit_sha"]
        if not SHA.fullmatch(candidate) or candidate in {grant["base_sha"], grant["head_sha"]}:
            return None
        if not allows_queue(api(f"{endpoint}/rulesets/{grant['ruleset_id']}"),
                            grant["base_ref"], grant["app_id"]):
            return None
        test_commit = api(f"{endpoint}/git/commits/{candidate}")
        approved_commit = api(f"{endpoint}/git/commits/{grant['head_sha']}")
        comparison = api(f"{endpoint}/compare/{grant['base_sha']}...{grant['head_sha']}")
        if (
            comparison["merge_base_commit"]["sha"] != grant["base_sha"]
            or test_commit["sha"] != candidate
            or [parent["sha"] for parent in test_commit["parents"]] != [grant["base_sha"], grant["head_sha"]]
            or approved_commit["sha"] != grant["head_sha"]
            or not SHA.fullmatch(test_commit["tree"]["sha"])
            or test_commit["tree"]["sha"] != approved_commit["tree"]["sha"]
            or not reviewed_head(grant, api, provider_factory)
        ):
            return None
        latest = api(pull_endpoint)
        if matches_target(grant, latest) and latest["merge_commit_sha"] == candidate:
            return candidate
    except (AttributeError, IndexError, KeyError, TypeError, ValueError, OSError,
            subprocess.SubprocessError):
        pass
    return None


def _evaluate(event, grant, api, now, provider_factory):
    if not authorized_event(event, grant, now) or event["action"] != "checks_requested":
        return None
    repository = grant["repository"]
    number = grant["number"]
    base = grant["base_ref"]

    group = event["merge_group"]
    head = group["head_sha"]
    queue_ref = group["head_ref"]
    if (
        not SHA.fullmatch(head) or head == grant["head_sha"]
        or group["base_ref"] != f"refs/heads/{base}"
        or group["base_sha"] != grant["base_sha"]
        or not re.fullmatch(
            rf"refs/heads/gh-readonly-queue/{re.escape(base)}/pr-{number}-[A-Za-z0-9-]+",
            queue_ref,
        )
    ):
        return None
    endpoint = f"repos/{repository}"
    pull_endpoint = f"{endpoint}/pulls/{number}"
    ref_endpoint = f"{endpoint}/git/ref/{quote(queue_ref.removeprefix('refs/'), safe='/')}"
    if not matches_target(grant, api(pull_endpoint)):
        return None
    if api(ref_endpoint)["object"]["sha"] != head:
        return None
    if not allows_queue(api(f"{endpoint}/rulesets/{grant['ruleset_id']}"), base, grant["app_id"]):
        return None

    # An up-to-date single-entry queue must have exactly the reviewed tree.
    comparison = api(f"{endpoint}/compare/{grant['base_sha']}...{grant['head_sha']}")
    if comparison["merge_base_commit"]["sha"] != grant["base_sha"]:
        return None
    group_commit = api(f"{endpoint}/git/commits/{head}")
    approved_commit = api(f"{endpoint}/git/commits/{grant['head_sha']}")
    if (
        group_commit["sha"] != head or approved_commit["sha"] != grant["head_sha"]
        or not SHA.fullmatch(group_commit["tree"]["sha"])
        or group_commit["tree"]["sha"] != approved_commit["tree"]["sha"]
    ):
        return None

    if (
        not reviewed_head(grant, api, provider_factory)
        or not matches_target(grant, api(pull_endpoint))
        or api(ref_endpoint)["object"]["sha"] != head
    ):
        return None
    return head


def publish(repository, base_ref, sha, app_id):
    command = [
        "gh", "api", "--hostname", "github.com", "--method", "POST",
        f"repos/{repository}/check-runs", "-f", f"name={check_name(base_ref)}",
        "-f", f"head_sha={sha}", "-f", "status=completed", "-f", "conclusion=success",
    ]
    result = subprocess.run(command, capture_output=True, check=True, timeout=30)
    check = json.loads(result.stdout)
    return check["app"]["id"] == app_id and check["head_sha"] == sha


def queue_api(grant, ruleset_token, *, request=github):
    endpoint = f"repos/{grant['repository']}/rulesets/{grant['ruleset_id']}"

    def fetch(path, *, pages=False):
        token = ruleset_token if path == endpoint else None
        return request(path, pages=pages, token=token)

    return fetch


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("event", type=Path)
    parser.add_argument("grant", type=Path)
    parser.add_argument("--admission", action="store_true", help="Assess pre-queue PR admission")
    parser.add_argument("--publish", action="store_true")
    args = parser.parse_args()
    try:
        with args.event.open("rb") as stream:
            body = stream.read(MAX_EVENT_BYTES + 1)
        if len(body) > MAX_EVENT_BYTES:
            raise ValueError("event exceeds limit")
        if args.publish:
            signature = os.environ["HEMAN_GITHUB_WEBHOOK_SIGNATURE"]
            secret = os.environ["HEMAN_GITHUB_WEBHOOK_SECRET"].encode()
            if not secret or not verify_signature(body, signature, secret):
                raise ValueError("unauthenticated event")
        grant = json.loads(args.grant.read_bytes())
        assessor = evaluate_admission if args.admission else evaluate_group
        read_ruleset_token = os.environ.pop("HEMAN_GITHUB_RULESET_TOKEN", None)
        sha = assessor(json.loads(body), grant, api=queue_api(grant, read_ruleset_token))
        if sha and (not args.publish or (
            int(time()) < grant["expires_at"] and publish(grant["repository"], grant["base_ref"], sha, grant["app_id"])
        )):
            print(f"queue check accepted for {sha}")
            return 0
    except (KeyError, TypeError, ValueError, OSError, subprocess.SubprocessError):
        pass
    print("queue check denied")
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
