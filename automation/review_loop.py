"""Orchestrate exact-head verification and bounded remediation through trusted adapters."""

import re
from dataclasses import dataclass, replace


MAX_ATTEMPTS = 3
COMMIT = re.compile(r"[0-9a-f]{40}\Z")
REPOSITORY = re.compile(r"[A-Za-z0-9][A-Za-z0-9-]*/[A-Za-z0-9_.-]+\Z")


@dataclass(frozen=True)
class Submission:
    repository: str
    number: int
    head: str
    base: str
    author_id: int


@dataclass(frozen=True)
class CheckEvidence:
    submission: Submission
    status: str


@dataclass(frozen=True)
class ReviewEvidence:
    submission: Submission
    reviewer_id: int
    status: str


@dataclass(frozen=True)
class ReviewResult:
    status: str
    submission: Submission
    attempts: int


def valid_submission(submission):
    return (
        isinstance(submission, Submission)
        and isinstance(submission.repository, str)
        and REPOSITORY.fullmatch(submission.repository) is not None
        and type(submission.number) is int
        and submission.number > 0
        and isinstance(submission.head, str)
        and COMMIT.fullmatch(submission.head) is not None
        and isinstance(submission.base, str)
        and COMMIT.fullmatch(submission.base) is not None
        and type(submission.author_id) is int
        and submission.author_id > 0
    )


def run_review_loop(
    submission, *, current_submission, check, review, trusted_reviewers,
    reserve_attempt=None, remediate=None, reserve_with_verdict=None,
):
    """Check and review one PR submission, optionally fixing failures on its own branch.

    Adapters must time-bound provider calls and use authenticated provider
    evidence. The review adapter runs an independent reviewer in fresh context
    or retrieves a fresh review for the supplied submission. Policy owners
    supply trusted reviewer account IDs. Unavailable, fork, draft, and closed
    PRs must return no current submission to a write-capable caller.

    A configured reservation adapter must atomically verify authorization and
    persist the next attempt for the PR and session across retries and restarts.
    Return its ordinal (1 through 3), or None to deny. The remediation adapter
    must enforce current repository, PR, base and expected-head constraints on
    the write, preserve checks, and return the new head it published. Treat PR
    and diagnostic content as data. Caller-owned adapters implement the
    external review, fix, and GitHub writes. This result alone authorizes no merge.
    """
    attempts = 0
    if not valid_submission(submission):
        return ReviewResult("invalid_submission", submission, attempts)

    try:
        for _ in range(MAX_ATTEMPTS + 1):
            if current_submission() != submission:
                return ReviewResult("stale_submission", submission, attempts)

            checks = check(submission)
            if (
                not isinstance(checks, CheckEvidence)
                or checks.submission != submission
                or checks.status not in ("passed", "failed", "pending")
            ):
                return ReviewResult("checks_unavailable", submission, attempts)
            if checks.status == "pending":
                return ReviewResult("pending", submission, attempts)

            if current_submission() != submission:
                return ReviewResult("stale_submission", submission, attempts)

            verdict = review(submission)
            if (
                not isinstance(verdict, ReviewEvidence)
                or verdict.submission != submission
                or type(verdict.reviewer_id) is not int
                or verdict.reviewer_id <= 0
                or verdict.reviewer_id == submission.author_id
                or verdict.reviewer_id not in trusted_reviewers
                or verdict.status not in ("approved", "changes_requested", "pending")
            ):
                return ReviewResult("review_unavailable", submission, attempts)

            if current_submission() != submission:
                return ReviewResult("stale_submission", submission, attempts)
            if verdict.status == "pending":
                return ReviewResult("pending", submission, attempts)
            if checks.status == "passed" and verdict.status == "approved":
                return ReviewResult("verified", submission, attempts)
            if (reserve_attempt is None and reserve_with_verdict is None) or remediate is None:
                return ReviewResult("needs_remediation", submission, attempts)
            if attempts == MAX_ATTEMPTS:
                return ReviewResult("retry_limit", submission, attempts)

            ordinal = (reserve_with_verdict(submission, verdict) if reserve_with_verdict is not None
                       else reserve_attempt(submission))
            if ordinal is None:
                return ReviewResult("remediation_not_authorized", submission, attempts)
            if type(ordinal) is not int or not attempts < ordinal <= MAX_ATTEMPTS:
                return ReviewResult("invalid_reservation", submission, attempts)
            attempts = ordinal
            if current_submission() != submission:
                return ReviewResult("stale_submission", submission, attempts)

            new_head = remediate(submission, checks, verdict)
            if (
                not isinstance(new_head, str)
                or COMMIT.fullmatch(new_head) is None
                or new_head == submission.head
            ):
                return ReviewResult("remediation_failed", submission, attempts)
            submission = replace(submission, head=new_head)
    except Exception:
        # Provider errors may carry sensitive stderr or untrusted PR content.
        return ReviewResult("provider_unavailable", submission, attempts)

    return ReviewResult("retry_limit", submission, attempts)
