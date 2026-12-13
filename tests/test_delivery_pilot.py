"""Exercise head changes and review invalidation in a disposable Git repository."""
import subprocess
from dataclasses import replace

from automation.remediation_budget import RemediationBudget
from automation.review_loop import (
    CheckEvidence, ReviewEvidence, Submission, run_review_loop,
)


def test_remediation_rechecks_a_real_disposable_branch(tmp_path):
    budget = RemediationBudget(tmp_path / 'budget.sqlite', authorize=lambda submission: submission.number == 1)
    tmp_path = tmp_path / 'repository'
    tmp_path.mkdir()
    def git(*args):
        return subprocess.run(
            ["git", "-C", str(tmp_path), *args],
            check=True, capture_output=True, text=True, timeout=15,
        ).stdout.strip()

    git("init", "-b", "main")
    git("config", "user.name", "Delivery Pilot")
    git("config", "user.email", "delivery-pilot@example.invalid")
    readme = tmp_path / "README.md"
    readme.write_text("baseline\n")
    git("add", "README.md")
    git("commit", "-m", "baseline")
    base = git("rev-parse", "HEAD")
    git("switch", "-c", "feature")
    readme.write_text("needs review\n")
    git("commit", "-am", "propose documentation")
    original = Submission("pilot/disposable", 1, git("rev-parse", "HEAD"), base, 10)
    seen = []

    def current():
        return replace(original, head=git("rev-parse", "HEAD"))

    def review(submission):
        seen.append(submission.head)
        state = "changes_requested" if submission == original else "approved"
        return ReviewEvidence(submission, 20, state)

    def remediate(submission, checks, review):
        assert current() == submission
        readme.write_text("review finding resolved\n")
        git("commit", "-am", "resolve independent review finding")
        return current().head

    decision = run_review_loop(
        original, current_submission=current, check=lambda s: CheckEvidence(s, "passed"),
        review=review, trusted_reviewers={20}, reserve_attempt=budget.reserve, remediate=remediate,
    )
    assert decision.status == "verified"
    assert decision.attempts == 1
    assert decision.submission == current()
    assert seen == [original.head, current().head]
    assert git("rev-parse", "main") == base
