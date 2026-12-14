"""Read exact-submission GitHub Actions and independent review evidence."""

import re
from urllib.parse import quote, urlencode

from .merge_gate import github
from .routine_merge import reviewed_base
from .review_loop import COMMIT, REPOSITORY, CheckEvidence, ReviewEvidence, Submission, valid_submission


WORKFLOW_NAME = re.compile(r"(?:[1-9][0-9]*|[A-Za-z0-9_.-]+\.ya?ml)\Z")
WORKFLOW_PATH = re.compile(r"\.github/workflows/[A-Za-z0-9_.-]+\.ya?ml\Z")
ACTIONS_BOT_ID = 41898282
DISPOSABLE_PILOT = "hadhwaryu/heman-v31-delivery-pilot"
DECISIONS = {"APPROVED": "approved", "CHANGES_REQUESTED": "changes_requested"}


class GitHubReview:
    """Read advisory evidence for one open, same-repository pull request.

    The configured workflow must be trusted by the operator. This adapter does
    not authorize merge. Reviewers record the reviewed base SHA as a standalone
    `Heman-Base: <sha>` line in the GitHub review body.
    """

    def __init__(self, repository, number, base, branch, reviewers, workflow, *, api=github, pilot_actions_reviewer=False):
        if not isinstance(repository, str) or not REPOSITORY.fullmatch(repository):
            raise ValueError("expected a GitHub OWNER/REPO")
        if type(number) is not int or number < 1:
            raise ValueError("expected a positive pull request number")
        if not all(isinstance(ref, str) and ref and len(ref) <= 255 for ref in (base, branch)):
            raise ValueError("expected base and feature ref names")
        if base == branch or not reviewers or any(type(user) is not int or user < 1 for user in reviewers):
            raise ValueError("expected a distinct feature ref and trusted reviewer IDs")
        if ACTIONS_BOT_ID in reviewers and not (
            pilot_actions_reviewer is True and repository.lower() == DISPOSABLE_PILOT
        ):
            raise ValueError("shared Actions reviewer is restricted to the disposable pilot")
        if not isinstance(workflow, str) or not WORKFLOW_NAME.fullmatch(workflow):
            raise ValueError("expected a workflow file name or numeric workflow ID")

        self.repository = repository
        self.number = number
        self.base = base
        self.branch = branch
        self.reviewers = frozenset(reviewers)
        self.workflow = workflow
        self.api = api
        self.repo_endpoint = f"repos/{repository}"
        self.pull_endpoint = f"{self.repo_endpoint}/pulls/{number}"

    def _snapshot(self):
        pr = self.api(self.pull_endpoint)
        head = pr["head"]
        base = pr["base"]
        if (
            pr["number"] != self.number
            or pr["state"] != "open"
            or pr["draft"] is not False
            or head["ref"] != self.branch
            or base["ref"] != self.base
            or any(side["repo"]["full_name"].lower() != self.repository.lower() for side in (head, base))
            or head["repo"]["id"] != base["repo"]["id"]
        ):
            return None, pr
        snapshot = Submission(self.repository, self.number, head["sha"], base["sha"], pr["user"]["id"])
        return (snapshot if valid_submission(snapshot) else None), pr

    def current_submission(self):
        submission, _ = self._snapshot()
        return submission

    def _workflow_blob(self, path, sha):
        blob = self.api(f"{self.repo_endpoint}/contents/{quote(path)}?ref={sha}")
        if blob["type"] != "file" or blob["path"] != path or not COMMIT.fullmatch(blob["sha"]):
            return None
        return blob["sha"]

    def _matching_run(self, run, pr, workflow):
        head = pr["head"]
        base = pr["base"]
        repository_id = head["repo"]["id"]
        if (
            run["workflow_id"] != workflow["id"]
            or run["path"] != workflow["path"]
            or run["event"] != "pull_request"
            or run["head_sha"] != head["sha"]
            or run["head_branch"] != head["ref"]
            or run["repository"]["id"] != repository_id
            or run["head_repository"]["id"] != repository_id
        ):
            return False
        return any(
            associated["id"] == pr["id"]
            and associated["number"] == self.number
            and all(
                associated[side]["ref"] == pr[side]["ref"]
                and associated[side]["sha"] == pr[side]["sha"]
                and associated[side]["repo"]["id"] == repository_id
                for side in ("head", "base")
            )
            for associated in run["pull_requests"]
        )

    def check(self, submission):
        current, pr = self._snapshot()
        if current is None or current != submission:
            return None
        endpoint = f"{self.repo_endpoint}/actions/workflows"
        workflow = self.api(f"{endpoint}/{self.workflow}")
        if type(workflow["id"]) is not int or not WORKFLOW_PATH.fullmatch(workflow["path"]):
            return None
        base_blob = self._workflow_blob(workflow["path"], submission.base)
        if base_blob is None or base_blob != self._workflow_blob(workflow["path"], submission.head):
            return None
        query = urlencode({"event": "pull_request", "head_sha": submission.head, "per_page": 100})
        pages = self.api(f"{endpoint}/{workflow['id']}/runs?{query}", pages=True)
        matches = [
            run for page in pages for run in page["workflow_runs"]
            if self._matching_run(run, pr, workflow)
        ]
        if self.current_submission() != submission:
            return None
        if not matches:
            return CheckEvidence(submission, "pending")
        run = max(matches, key=lambda item: (item["run_number"], item["run_attempt"], item["id"]))
        if run["status"] != "completed":
            return CheckEvidence(submission, "pending")
        verdict = {"success": "passed", "failure": "failed"}.get(run["conclusion"])
        return CheckEvidence(submission, verdict) if verdict else None

    def review(self, submission, *, attester=None):
        if self.current_submission() != submission or not valid_submission(submission):
            return None
        pages = self.api(f"{self.pull_endpoint}/reviews?per_page=100", pages=True)
        reviews = sorted((review for page in pages for review in page), key=lambda item: item["id"])
        latest = {}
        for review in reviews:
            reviewer = review["user"]["id"]
            if reviewer in self.reviewers and reviewer != submission.author_id:
                if review["state"] in (*DECISIONS, "DISMISSED"):
                    latest[reviewer] = review
        if attester is not None and any(
            review["state"] == "CHANGES_REQUESTED" and (
                review["commit_id"] != submission.head
                or not reviewed_base(review.get("body"), submission.base)
            ) for review in latest.values()
        ):
            return None
        verdicts = {
            reviewer: DECISIONS[review["state"]]
            for reviewer, review in latest.items()
            if review["commit_id"] == submission.head
            and review["state"] in DECISIONS
            and reviewed_base(review.get("body"), submission.base)
            and (attester is None or reviewer == attester or review["state"] == "CHANGES_REQUESTED")
        }
        if self.current_submission() != submission:
            return None
        for desired in ("changes_requested", "approved"):
            for reviewer, verdict in verdicts.items():
                if verdict == desired:
                    return ReviewEvidence(submission, reviewer, verdict)
        return None
