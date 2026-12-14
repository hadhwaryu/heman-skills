import importlib.util
import sys
from dataclasses import replace
from pathlib import Path

import pytest


spec = importlib.util.spec_from_file_location(
    "delivery_review_loop", Path(__file__).resolve().parents[1] / "automation/review_loop.py"
)
loop = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = loop
spec.loader.exec_module(loop)


class Providers:
    def __init__(self):
        self.submission = loop.Submission("owner/repo", 12, "a" * 40, "b" * 40, 10)
        self.check_state = "passed"
        self.review_state = "approved"
        self.reviewer = 20
        self.attempts = 0
        self.checks = []
        self.reviews = []
        self.writes = []

    def check(self, submission):
        self.checks.append(submission)
        return loop.CheckEvidence(submission, self.check_state)

    def review(self, submission):
        self.reviews.append(submission)
        return loop.ReviewEvidence(submission, self.reviewer, self.review_state)

    def reserve_attempt(self, submission):
        self.attempts += 1
        return self.attempts

    def remediate(self, submission, checks, review):
        assert self.submission == submission
        self.writes.append((submission, checks, review))
        self.submission = replace(submission, head=f"{len(self.writes):040x}")
        return self.submission.head

    def run(self, **overrides):
        callbacks = dict(
            current_submission=lambda: self.submission,
            check=self.check,
            review=self.review,
            trusted_reviewers={20},
            reserve_attempt=self.reserve_attempt,
            remediate=self.remediate,
        )
        return loop.run_review_loop(self.submission, **(callbacks | overrides))


def test_reruns_checks_and_independent_review_for_updated_head():
    providers = Providers()
    providers.review_state = "changes_requested"

    def repair(submission, checks, review):
        providers.review_state = "approved"
        return providers.remediate(submission, checks, review)

    first = providers.submission
    result = providers.run(remediate=repair)
    assert result.status == "verified"
    assert result.submission == providers.submission
    assert providers.checks == providers.reviews == [first, providers.submission]
    assert result.attempts == 1


def test_three_attempts_and_final_verification():
    providers = Providers()
    providers.check_state = "failed"
    result = providers.run()
    assert result.status == "retry_limit"
    assert result.attempts == 3
    assert len(providers.writes) == providers.attempts == 3
    assert len(providers.checks) == len(providers.reviews) == 4


def test_resumed_budget_does_not_reset():
    providers = Providers()
    providers.attempts = 2
    providers.check_state = "failed"
    result = providers.run()
    assert result.status == "retry_limit"
    assert result.attempts == 3
    assert len(providers.writes) == 1


@pytest.mark.parametrize("reviewer", [10, 21, True])
def test_author_and_untrusted_reviewers_are_rejected(reviewer):
    providers = Providers()
    providers.reviewer = reviewer
    assert providers.run(trusted_reviewers={10, 20}).status == "review_unavailable"
    assert providers.writes == []


def test_stale_review_is_rejected():
    providers = Providers()
    result = providers.run(review=lambda submission: loop.ReviewEvidence(
        replace(submission, head="c" * 40), 20, "approved"
    ))
    assert result.status == "review_unavailable"
    assert providers.writes == []


def test_stale_checks_are_rejected():
    providers = Providers()
    result = providers.run(check=lambda submission: loop.CheckEvidence(
        replace(submission, base="c" * 40), "passed"
    ))
    assert result.status == "checks_unavailable"
    assert providers.reviews == []


def test_ref_advancing_during_review_invalidates_result():
    providers = Providers()

    def review(submission):
        providers.submission = replace(submission, base="c" * 40)
        return providers.review(submission)

    assert providers.run(review=review).status == "stale_submission"
    assert providers.writes == []


def test_ref_advancing_during_reservation_prevents_write():
    providers = Providers()
    providers.check_state = "failed"

    def reserve(submission):
        providers.submission = replace(submission, head="c" * 40)
        return providers.reserve_attempt(submission)

    assert providers.run(reserve_attempt=reserve).status == "stale_submission"
    assert providers.writes == []


def test_pending_checks_and_review_are_not_remediated():
    providers = Providers()
    providers.check_state = "pending"
    assert providers.run().status == "pending"
    providers.check_state = "failed"
    providers.review_state = "pending"
    assert providers.run().status == "pending"
    assert providers.attempts == 0


def test_remediation_requires_explicit_budget_and_a_new_head():
    providers = Providers()
    providers.check_state = "failed"
    assert providers.run(reserve_attempt=None).status == "needs_remediation"
    assert providers.run(remediate=lambda submission, *_: submission.head).status == "remediation_failed"
    assert providers.attempts == 1


def test_callback_error_stops_without_disclosing_exception_text():
    providers = Providers()
    providers.check_state = "failed"

    def repair(*args):
        raise RuntimeError("provider detail")

    result = providers.run(remediate=repair)
    assert result.status == "provider_unavailable"
    assert result.attempts == 1
    assert "provider detail" not in repr(result)


@pytest.mark.parametrize(
    ("reservation", "expected"),
    [(None, "remediation_not_authorized"), (True, "invalid_reservation"), (4, "invalid_reservation")],
)
def test_invalid_or_denied_reservation_prevents_write(reservation, expected):
    providers = Providers()
    providers.check_state = "failed"
    assert providers.run(reserve_attempt=lambda _: reservation).status == expected
    assert providers.writes == []


def test_repeated_attempt_ordinal_prevents_second_write():
    providers = Providers()
    providers.check_state = "failed"
    result = providers.run(reserve_attempt=lambda _: 1)
    assert result.status == "invalid_reservation"
    assert len(providers.writes) == 1


def test_unconfirmed_new_head_is_not_verified():
    providers = Providers()
    providers.check_state = "failed"
    result = providers.run(remediate=lambda *_: "c" * 40)
    assert result.status == "stale_submission"
    assert len(providers.checks) == len(providers.reviews) == 1


def test_invalid_snapshot_does_not_call_providers():
    providers = Providers()
    providers.submission = replace(providers.submission, number=True)
    assert providers.run().status == "invalid_submission"
    assert providers.checks == []
