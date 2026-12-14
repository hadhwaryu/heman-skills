import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from dataclasses import replace

from automation.remediation_budget import RemediationBudget
from automation.review_loop import Submission


SUBMISSION = Submission("Owner/repository", 12, "a" * 40, "b" * 40, 20)


def allow(_):
    return True


def test_budget_persists_across_process_exit_head_changes_and_case(tmp_path):
    database = tmp_path / "budget.sqlite"
    command = """
import os
import sys
from automation.remediation_budget import RemediationBudget
from automation.review_loop import Submission

submission = Submission("Owner/repository", 12, "a" * 40, "b" * 40, 20)
assert RemediationBudget(sys.argv[1], authorize=lambda item: True).reserve(submission) == 1
os._exit(42)
"""
    assert subprocess.run([sys.executable, "-c", command, str(database)], timeout=10).returncode == 42

    budget = RemediationBudget(database, authorize=allow)
    changed = replace(SUBMISSION, repository="owner/REPOSITORY", head="c" * 40)
    assert budget.reserve(changed) == 2
    assert budget.reserve(SUBMISSION) == 3
    assert RemediationBudget(database, authorize=allow).reserve(SUBMISSION) is None


def test_concurrent_workers_never_reserve_more_than_three_attempts(tmp_path):
    database = tmp_path / "budget.sqlite"

    def reserve(_):
        return RemediationBudget(database, authorize=allow).reserve(SUBMISSION)

    with ThreadPoolExecutor(max_workers=12) as workers:
        results = list(workers.map(reserve, range(24)))

    assert sorted(value for value in results if value is not None) == [1, 2, 3]


def test_budget_is_per_repository_and_pull_request(tmp_path):
    budget = RemediationBudget(tmp_path / "budget.sqlite", authorize=allow)
    assert budget.reserve(SUBMISSION) == 1
    assert budget.reserve(replace(SUBMISSION, number=13)) == 1
    assert budget.reserve(replace(SUBMISSION, repository="Owner/other")) == 1


def test_denied_or_invalid_reservation_cannot_touch_database(tmp_path):
    database = tmp_path / "budget.sqlite"
    assert RemediationBudget(database, authorize=lambda _: "yes").reserve(SUBMISSION) is None
    assert RemediationBudget(database, authorize=allow).reserve(replace(SUBMISSION, number=True)) is None
    assert not database.exists()
