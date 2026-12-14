from automation.merge_gate import evaluate

HEAD = "1" * 40
BASE = "2" * 40
REPO = "owner/project"
POLICY = {"reviewers": [22], "checks": {"trusted-ci": 55}}
PR = {
    "number": 7, "state": "open", "draft": False, "changed_files": 1,
    "user": {"id": 11},
    "head": {"sha": HEAD, "repo": {"full_name": REPO}},
    "base": {"sha": BASE, "ref": "main", "repo": {"full_name": REPO}},
}
FILES = [{"filename": "README.md", "status": "modified"}]
REVIEWS = [{"id": 1, "state": "APPROVED", "commit_id": HEAD, "user": {"id": 22}}]
CHECKS = [{"name": "trusted-ci", "head_sha": HEAD, "status": "completed",
           "conclusion": "success", "app": {"id": 55}}]
PROTECTION = {
    "enforce_admins": {"enabled": True}, "allow_force_pushes": {"enabled": False},
    "allow_deletions": {"enabled": False},
    "required_pull_request_reviews": {
        "dismiss_stale_reviews": True, "require_last_push_approval": True,
        "required_approving_review_count": 1,
    },
    "required_status_checks": {"strict": True, "checks": [{"context": "trusted-ci", "app_id": 55}]},
}


def decision(**overrides):
    inputs = dict(repository=REPO, base="main", head=HEAD, policy=POLICY,
                  pr=PR, files=FILES, reviews=REVIEWS, checks=CHECKS, protection=PROTECTION)
    return evaluate(**(inputs | overrides))


def test_reviewed_exact_head_can_pass():
    assert decision() == "eligible"


def test_scope_and_protection_are_required():
    assert decision(head=BASE) != "eligible"
    assert decision(pr=PR | {"draft": True}) != "eligible"
    assert decision(protection={}) != "eligible"
    assert decision(protection=PROTECTION | {"enforce_admins": {"enabled": False}}) != "eligible"


def test_incomplete_or_sensitive_diff_is_denied():
    assert decision(files=[]) != "eligible"
    assert decision(files=[{"filename": ".github/workflows/ci.yml", "status": "modified"}]) != "eligible"


def test_stale_self_dismissed_and_forged_evidence_are_denied():
    for reviews in (
        [REVIEWS[0] | {"commit_id": BASE}],
        [REVIEWS[0] | {"user": {"id": 11}}],
        REVIEWS + [REVIEWS[0] | {"id": 2, "state": "DISMISSED"}],
    ):
        assert decision(reviews=reviews) != "eligible"
    for checks in (
        [CHECKS[0] | {"app": {"id": 56}}],
        [CHECKS[0] | {"conclusion": "neutral"}],
        CHECKS + [CHECKS[0] | {"conclusion": "failure"}],
    ):
        assert decision(checks=checks) != "eligible"


def test_provider_rechecks_head_after_fetching_evidence():
    from automation.merge_gate import fetch_decision

    prefix = f"repos/{REPO}"
    pull = f"{prefix}/pulls/7"
    commit = lambda sha: {"tree": {"sha": sha}}
    tree = {"tree": [{"path": "README.md", "mode": "100644", "type": "blob"}]}
    responses = {
        f"{pull}/files?per_page=100": [FILES],
        f"{pull}/reviews?per_page=100": [REVIEWS],
        f"{prefix}/commits/{HEAD}/check-runs?per_page=100&filter=latest": [{"check_runs": CHECKS}],
        f"{prefix}/branches/main/protection": PROTECTION,
        f"{prefix}/git/commits/{HEAD}": commit(HEAD),
        f"{prefix}/git/commits/{BASE}": commit(BASE),
        f"{prefix}/git/trees/{HEAD}": tree,
        f"{prefix}/git/trees/{BASE}": tree,
    }

    def check(latest):
        pull_snapshots = iter([PR, latest])

        def api(endpoint, pages=False):
            return next(pull_snapshots) if endpoint == pull else responses[endpoint]

        return fetch_decision(REPO, "main", 7, HEAD, POLICY, api)

    assert check(PR) == "eligible"
    assert check(PR | {"head": PR["head"] | {"sha": BASE}}) != "eligible"
    responses[f"{prefix}/git/trees/{HEAD}"] = {
        "tree": [{"path": "README.md", "mode": "120000", "type": "blob"}],
    }
    assert check(PR) != "eligible"


def test_shared_github_actions_app_is_not_trusted_evidence():
    assert decision(policy=POLICY | {"checks": {"trusted-ci": 15368}}) != "eligible"
    assert decision(checks=[CHECKS[0] | {"app": {"id": 55, "slug": "github-actions"}}]) != "eligible"
