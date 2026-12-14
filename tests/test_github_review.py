from copy import deepcopy

import pytest

from automation.github_review import GitHubReview
from automation.review_loop import CheckEvidence, ReviewEvidence, Submission


REPO = "owner/pilot"
HEAD = "1" * 40
BASE = "2" * 40
WORKFLOW = ".github/workflows/ci.yml"
SNAPSHOT = Submission(REPO, 1, HEAD, BASE, 6)


def provider_data():
    head = {"ref": "feature", "sha": HEAD, "repo": {"full_name": REPO, "id": 2}}
    base = {"ref": "main", "sha": BASE, "repo": {"full_name": REPO, "id": 2}}
    pr = {"id": 3, "number": 1, "draft": False, "state": "open", "head": head,
          "base": base, "user": {"id": 6}}
    runs = [{
        "id": 70, "workflow_id": 20, "path": WORKFLOW, "run_number": 1, "run_attempt": 1,
        "event": "pull_request", "head_sha": HEAD, "head_branch": "feature",
        "head_repository": {"id": 2}, "repository": {"id": 2},
        "status": "completed", "conclusion": "success",
        "pull_requests": [{
            "id": 3, "number": 1, "head": head, "base": base,
        }],
    }]
    reviews = [{
        "id": 30, "user": {"id": 9}, "state": "APPROVED", "commit_id": HEAD,
        "body": f"Reviewed.\nHeman-Base: {BASE}",
    }]

    def api(endpoint, *, pages=False):
        assert endpoint.startswith(f"repos/{REPO}/")
        key = endpoint.removeprefix(f"repos/{REPO}/")
        if key == "pulls/1":
            return pr
        if key.startswith("pulls/1/reviews?"):
            assert pages
            return [reviews]
        if key == "actions/workflows/ci.yml":
            return {"id": 20, "path": WORKFLOW}
        if key.startswith("actions/workflows/20/runs?"):
            assert pages and f"head_sha={HEAD}" in key
            return [{"workflow_runs": runs}]
        if key.startswith(f"contents/{WORKFLOW}?"):
            return {"type": "file", "path": WORKFLOW, "sha": "c" * 40}
        raise AssertionError(key)

    return GitHubReview(REPO, 1, "main", "feature", {9, 10}, "ci.yml", api=api), pr, runs, reviews


def test_exact_provider_workflow_and_review():
    adapter, _, _, _ = provider_data()
    assert adapter.current_submission() == SNAPSHOT
    assert adapter.check(SNAPSHOT) == CheckEvidence(SNAPSHOT, "passed")
    assert adapter.review(SNAPSHOT) == ReviewEvidence(SNAPSHOT, 9, "approved")


@pytest.mark.parametrize("field,value", [("draft", True), ("state", "closed"), ("number", 2)])
def test_nonmatching_pull_requests_are_rejected(field, value):
    adapter, pr, _, _ = provider_data()
    pr[field] = value
    assert adapter.current_submission() is None


def test_fork_and_retarget_rejected():
    adapter, pr, _, _ = provider_data()
    pr["head"]["repo"]["full_name"] = "fork/pilot"
    assert adapter.current_submission() is None
    pr["head"]["repo"]["full_name"] = REPO
    pr["base"]["ref"] = "other"
    assert adapter.current_submission() is None


@pytest.mark.parametrize("changed", [
    {"head_sha": "3" * 40}, {"event": "push"}, {"path": ".github/workflows/fake.yml"},
    {"workflow_id": 21}, {"pull_requests": []},
])
def test_unmatched_or_forged_workflow_run_is_pending(changed):
    adapter, _, runs, _ = provider_data()
    runs[0].update(changed)
    assert adapter.check(SNAPSHOT) == CheckEvidence(SNAPSHOT, "pending")


def test_workflow_run_attached_to_stale_base_is_pending():
    adapter, _, runs, _ = provider_data()
    runs[0] = deepcopy(runs[0])
    runs[0]["pull_requests"][0]["base"]["sha"] = "3" * 40
    assert adapter.check(SNAPSHOT) == CheckEvidence(SNAPSHOT, "pending")


def test_newest_workflow_result_controls():
    adapter, _, runs, _ = provider_data()
    runs.append(runs[0] | {"id": 71, "run_number": 2, "status": "queued", "conclusion": None})
    assert adapter.check(SNAPSHOT) == CheckEvidence(SNAPSHOT, "pending")
    runs[-1].update(status="completed", conclusion="failure")
    assert adapter.check(SNAPSHOT) == CheckEvidence(SNAPSHOT, "failed")
    runs[-1]["conclusion"] = "skipped"
    assert adapter.check(SNAPSHOT) is None


def test_modified_workflow_has_no_ci_evidence():
    adapter, _, _, _ = provider_data()
    api = adapter.api

    def changed(endpoint, *, pages=False):
        result = api(endpoint, pages=pages)
        if endpoint.endswith(f"contents/{WORKFLOW}?ref={HEAD}"):
            return result | {"sha": "d" * 40}
        return result

    adapter.api = changed
    assert adapter.check(SNAPSHOT) is None


@pytest.mark.parametrize("changed", [
    {"commit_id": "3" * 40}, {"body": "Heman-Base: " + "3" * 40},
    {"body": ""}, {"user": {"id": 6}}, {"user": {"id": 99}}, {"state": "DISMISSED"},
])
def test_untrusted_or_stale_reviews_are_unavailable(changed):
    adapter, _, _, reviews = provider_data()
    reviews[0].update(changed)
    assert adapter.review(SNAPSHOT) is None


def test_changes_requested_takes_precedence_over_approval():
    adapter, _, _, reviews = provider_data()
    reviews.append(reviews[0] | {"id": 31, "user": {"id": 10}, "state": "CHANGES_REQUESTED"})
    assert adapter.review(SNAPSHOT) == ReviewEvidence(SNAPSHOT, 10, "changes_requested")
    reviews.append(reviews[0] | {"id": 32, "state": "DISMISSED"})
    reviews.append(reviews[1] | {"id": 33, "state": "DISMISSED"})
    assert adapter.review(SNAPSHOT) is None


@pytest.mark.parametrize("other_id", [29, 31])
def test_select_attesting_reviewer_without_losing_veto(other_id):
    adapter, _, _, reviews = provider_data()
    reviews.append(reviews[0] | {"id": other_id, "user": {"id": 10}})
    assert adapter.review(SNAPSHOT, attester=10) == ReviewEvidence(SNAPSHOT, 10, "approved")
    reviews[0]["state"] = "CHANGES_REQUESTED"
    assert adapter.review(SNAPSHOT, attester=10) == ReviewEvidence(SNAPSHOT, 9, "changes_requested")
    reviews[0]["body"] = ""
    assert adapter.review(SNAPSHOT, attester=10) != ReviewEvidence(SNAPSHOT, 10, "approved")


@pytest.mark.parametrize("attester", [None, 9])
@pytest.mark.parametrize("change", [
    {"body": "Please fix this before merging."}, {"body": None},
    {"commit_id": "3" * 40}, {"body": "Heman-Base: " + "3" * 40},
])
def test_unresolved_veto_blocks_both_queue_paths_until_resolved(attester, change):
    adapter, _, _, reviews = provider_data()
    veto = reviews[0] | {"id": 31, "user": {"id": 10}, "state": "CHANGES_REQUESTED"} | change
    reviews.extend([veto, veto | {"id": 32, "state": "COMMENTED"}])
    assert adapter.review(SNAPSHOT, attester=attester) is None
    reviews.append(veto | {"id": 33, "state": "DISMISSED"})
    assert adapter.review(SNAPSHOT, attester=attester) == ReviewEvidence(SNAPSHOT, 9, "approved")


def test_queue_admission_tracks_review_changes_on_unchanged_green_head(monkeypatch):
    from automation.merge_queue import reviewed_head

    adapter, _, _, reviews = provider_data()
    grant = dict(repository=REPO, number=1, base_ref="main", head_ref="feature",
                 base_sha=BASE, head_sha=HEAD, reviewers=[9, 10], workflow="ci.yml")
    monkeypatch.setattr("automation.merge_queue.low_risk_submission", lambda *_: True)
    assert reviewed_head(grant, adapter.api, GitHubReview)
    veto = reviews[0] | dict(id=32, user={"id": 10}, state="CHANGES_REQUESTED", body="Fix first")
    reviews.append(veto)
    assert not reviewed_head(grant, adapter.api, GitHubReview)
    reviews.append(reviews[0] | {"id": 33})
    assert not reviewed_head(grant, adapter.api, GitHubReview)
    reviews.append(reviews[0] | {"id": 34, "user": {"id": 10}})
    assert reviewed_head(grant, adapter.api, GitHubReview)
