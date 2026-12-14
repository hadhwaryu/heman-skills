from copy import deepcopy
from types import SimpleNamespace

import pytest

from automation.merge_queue import check_name, evaluate_group, verify_signature
from automation.review_loop import CheckEvidence, ReviewEvidence, Submission
from test_merge_target import BASE, GRANT as TARGET, HEAD, PR

QUEUE = "c" * 40
TREE = "d" * 40
REPO = "owner/work"
ROOT = f"repos/{REPO}"
REF = "refs/heads/gh-readonly-queue/main/pr-1-ticket"
EVENT = {"action": "checks_requested", "repository": {"id": 17, "full_name": REPO},
         "merge_group": {"head_sha": QUEUE, "head_ref": REF,
                         "base_sha": BASE, "base_ref": "refs/heads/main"}}
GRANT = TARGET | {"repository": REPO, "eligible_merge": True, "expires_at": 200,
                  "app_id": 55, "ruleset_id": 44, "reviewers": [33], "workflow": "ci.yml"}
RULES = {
    "enforcement": "active", "bypass_actors": [], "target": "branch",
    "conditions": {"ref_name": {"include": ["refs/heads/main"], "exclude": []}},
    "rules": [
        {"type": "merge_queue", "parameters": {
            "grouping_strategy": "ALLGREEN", "max_entries_to_build": 1,
            "min_entries_to_merge": 1, "max_entries_to_merge": 1, "merge_method": "SQUASH",
        }},
        {"type": "pull_request", "parameters": {
            "required_approving_review_count": 1, "dismiss_stale_reviews_on_push": True,
            "require_last_push_approval": True,
        }},
        {"type": "non_fast_forward"}, {"type": "deletion"},
        {"type": "required_status_checks", "parameters": {
            "required_status_checks": [{"context": check_name("main"), "integration_id": 55}],
        }},
    ],
}


@pytest.fixture
def evidence(monkeypatch):
    snapshot = Submission(REPO, 1, HEAD, BASE, 22)
    provider = SimpleNamespace(
        current_submission=lambda: snapshot, check=lambda s: CheckEvidence(s, "passed"),
        review=lambda s: ReviewEvidence(s, 33, "approved"),
    )
    monkeypatch.setattr("automation.merge_queue.low_risk_submission", lambda *_: True)
    responses = {
        f"{ROOT}/pulls/1": deepcopy(PR),
        f"{ROOT}/git/ref/{REF.removeprefix('refs/')}": {"object": {"sha": QUEUE}},
        f"{ROOT}/rulesets/44": deepcopy(RULES),
        f"{ROOT}/compare/{BASE}...{HEAD}": {"merge_base_commit": {"sha": BASE}},
        f"{ROOT}/git/commits/{QUEUE}": {"sha": QUEUE, "tree": {"sha": TREE}},
        f"{ROOT}/git/commits/{HEAD}": {"sha": HEAD, "tree": {"sha": TREE}},
    }

    def evaluate(event=EVENT, grant=GRANT, api=None):
        return evaluate_group(event, grant, api=api or responses.__getitem__, now=lambda: 100,
                              provider_factory=lambda *args, **kwargs: provider)

    return responses, provider, evaluate


def test_only_verified_merge_group_gets_its_own_sha(evidence):
    _, _, evaluate = evidence
    assert evaluate() == QUEUE
    for grant in (GRANT | {"eligible_merge": False}, GRANT | {"expires_at": 100},
                  GRANT | {"app_id": 15368}):
        assert evaluate(grant=grant) is None


def test_retarget_with_identical_branch_sha_is_rejected_on_final_read(evidence):
    responses, _, evaluate = evidence
    pull = responses[f"{ROOT}/pulls/1"]
    moved = pull | {"base": pull["base"] | {"ref": "other"}}
    pulls = iter([pull, moved])
    assert evaluate(api=lambda path: next(pulls) if path.endswith("/pulls/1") else responses[path]) is None


def test_wrong_group_target_and_stale_group_ref_are_denied(evidence):
    responses, _, evaluate = evidence
    wrong = EVENT | {"merge_group": EVENT["merge_group"] | {"base_ref": "refs/heads/other"}}
    assert evaluate(event=wrong) is None
    responses[f"{ROOT}/git/ref/{REF.removeprefix('refs/')}"]["object"]["sha"] = HEAD
    assert evaluate() is None


def test_protections_must_be_active_and_dedicated(evidence):
    responses, _, evaluate = evidence
    ruleset = responses[f"{ROOT}/rulesets/44"]
    ruleset["bypass_actors"] = [{"actor_type": "RepositoryRole", "actor_id": 5}]
    assert evaluate() is None
    ruleset["bypass_actors"] = []
    ruleset["rules"][-1]["parameters"]["required_status_checks"][0]["integration_id"] = 56
    assert evaluate() is None


def test_group_with_additional_content_or_missing_review_is_denied(evidence):
    responses, provider, evaluate = evidence
    provider.review = lambda _: None
    assert evaluate() is None
    provider.review = lambda s: ReviewEvidence(s, 33, "approved")
    responses[f"{ROOT}/git/commits/{QUEUE}"]["tree"]["sha"] = BASE
    assert evaluate() is None


def test_publisher_requires_authentic_body():
    import hashlib
    import hmac

    body = b'{"action":"checks_requested"}'
    key = b"unit-test-key"
    signature = "sha256=" + hmac.new(key, body, hashlib.sha256).hexdigest()
    assert verify_signature(body, signature, key)
    assert not verify_signature(body + b" ", signature, key)
    assert not verify_signature(body, "\N{SNOWMAN}", key)


def test_check_names_cannot_be_reused_across_targets_at_the_same_sha(evidence):
    responses, _, evaluate = evidence
    assert check_name("main") != check_name("other")
    required = responses[f"{ROOT}/rulesets/44"]["rules"][-1]["parameters"]
    required["required_status_checks"][0]["context"] = check_name("other")
    assert evaluate() is None


def test_prequeue_admission_only_reports_the_test_merge_commit(evidence):
    from automation.merge_queue import evaluate_admission

    responses, provider, _ = evidence
    candidate = "e" * 40
    responses[f"{ROOT}/pulls/1"].update(mergeable=True, merge_commit_sha=candidate)
    responses[f"{ROOT}/git/commits/{candidate}"] = {
        "sha": candidate, "tree": {"sha": TREE}, "parents": [{"sha": BASE}, {"sha": HEAD}],
    }
    event = {"action": "submitted", "pull_request": PR, "repository": EVENT["repository"]}

    def check():
        return evaluate_admission(event, GRANT, api=responses.__getitem__, now=lambda: 100,
                                  provider_factory=lambda *args, **kwargs: provider)

    assert check() == candidate
    assert check() != QUEUE
    responses[f"{ROOT}/pulls/1"]["base"]["ref"] = "other"
    assert check() is None


def test_ruleset_credential_is_used_only_for_the_exact_pilot_ruleset():
    from automation.merge_queue import queue_api

    calls = []

    def request(endpoint, *, pages, token):
        calls.append((endpoint, pages, token))
        return {}

    client = queue_api(GRANT, "test-ruleset-reader", request=request)
    client(f"{ROOT}/rulesets/44")
    client(f"{ROOT}/rulesets/45")
    client(f"{ROOT}/pulls/1/reviews", pages=True)
    assert calls == [
        (f"{ROOT}/rulesets/44", False, "test-ruleset-reader"),
        (f"{ROOT}/rulesets/45", False, None),
        (f"{ROOT}/pulls/1/reviews", True, None),
    ]


def test_routine_policy_requires_the_attesting_review_and_exact_tree(evidence):
    responses, provider, evaluate = evidence
    provider.review = lambda s, *, attester: ReviewEvidence(s, attester, "approved")
    pull = responses[f"{ROOT}/pulls/1"]
    pull.update(user={"id": 22}, changed_files=1)
    pull["head"]["repo"]["default_branch"] = "main"
    path = "src/ui/Form.tsx"
    review = dict(repository=REPO, number=1, base_ref="main", base_sha=BASE,
                  head_sha=HEAD, reviewer_id=33, routine_only=True, files={path: "added"})
    grant = GRANT | {"routine_review": review}
    responses[f"{ROOT}/pulls/1/files?per_page=100"] = [[{"filename": path, "status": "added"}]]
    responses[f"{ROOT}/git/commits/{BASE}"] = {"tree": {"sha": BASE}}
    responses[f"{ROOT}/git/trees/{BASE}?recursive=1"] = {"truncated": False, "tree": []}
    responses[f"{ROOT}/git/trees/{TREE}?recursive=1"] = {
        "truncated": False, "tree": [{"path": path, "type": "blob", "mode": "100644"}]}
    api = lambda path, **kw: responses[path]
    assert evaluate(grant=grant, api=api) == QUEUE
    provider.review = lambda s, *, attester: ReviewEvidence(s, 44, "approved")
    assert evaluate(grant=grant, api=api) is None
    provider.review = lambda s, *, attester: ReviewEvidence(s, 33, "approved")
    review["base_sha"] = HEAD
    assert evaluate(grant=grant, api=api) is None
    review["base_sha"] = BASE
    responses[f"{ROOT}/git/trees/{TREE}?recursive=1"]["tree"][0]["mode"] = "100755"
    assert evaluate(grant=grant, api=api) is None
