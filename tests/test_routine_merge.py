"""Operator evidence can extend the merge gate without extending repair permissions."""
import pytest

from automation.merge_gate import fetch_decision
from test_merge_gate import BASE, HEAD, REPO, PR, POLICY, CHECKS, PROTECTION, REVIEWS as ORIGINAL_REVIEWS, decision

REVIEWS = [ORIGINAL_REVIEWS[0] | {"body": f"Heman-Base: {BASE}"}]
FILES = {"skills/extras/demo/README.md": "modified", "docs/images/example.svg": "added",
         "tests/test_form.py": "modified", "src/views/Form.tsx": "added"}
REVIEW = dict(repository=REPO, number=7, base_ref="main", base_sha=BASE, head_sha=HEAD,
              reviewer_id=22, routine_only=True, files=FILES)
PULL = PR | {"changed_files": len(FILES)}
CHANGES = [dict(filename=k, status=v) for k, v in FILES.items()]


def assess(review=REVIEW, **kwargs):
    return decision(**(dict(pr=PULL, files=CHANGES, reviews=REVIEWS, policy=POLICY | {"routine_review": review}) | kwargs))


def test_exact_routine_review():
    assert assess() == "eligible"
    assert assess(reviews=[]) != "eligible"
    assert assess(checks=[]) != "eligible"
    assert assess(protection={}) != "eligible"
    assert assess(files=CHANGES[:-1]) != "eligible"
    assert assess(files=CHANGES[:-1] + CHANGES[:1]) != "eligible"


@pytest.mark.parametrize("key,value", [
    ("repository", "other/project"), ("number", 8), ("base_ref", "other"),
    ("base_sha", HEAD), ("head_sha", BASE), ("reviewer_id", 11),
    ("routine_only", 1), ("files", {}), ("reviewer_id", 99),
])
def test_stale_or_malformed_review(key, value):
    assert assess(REVIEW | {key: value}) != "eligible"


@pytest.mark.parametrize("name", [
    "src/AuthProvider.ts", "src/payments/card.ts", "src/secrets.py", "src/executeTrade.swift",
    "src/infra/deploy.ts", "src/migrations/foo.py", "src/security.py", "src/permissions.ts",
    "src/approval.py", "src/config.ts", "src/../form.py", "src/.env", ".github/workflows/ci.yml",
    "skills/heman-dev/SKILL.md", "automation/merge_gate.py", "unknown.py", "src/a.sh",
])
def test_sensitive_or_unknown_paths_cannot_be_attested(name):
    assert assess(REVIEW | {"files": {name: "modified"}}, pr=PR,
                  files=[dict(filename=name, status="modified")]) != "eligible"


def test_tree_checks_for_new_and_nested_paths():
    root = f"repos/{REPO}"
    pull = root + "/pulls/7"
    trees = {sha: {"truncated": False, "tree": [
        {"path": k, "type": "blob", "mode": "100644"}
        for k,v in FILES.items() if sha == HEAD or v == "modified"]} for sha in (BASE, HEAD)}
    data = {pull: PULL, pull+"/files?per_page=100": [CHANGES], pull+"/reviews?per_page=100": [REVIEWS],
            root+"/branches/main/protection": PROTECTION,
            root+f"/commits/{HEAD}/check-runs?per_page=100&filter=latest": [{"check_runs": CHECKS}],
            root+f"/compare/{BASE}...{HEAD}": {"merge_base_commit": {"sha": BASE}}}
    for sha in trees:
        data[root+"/git/commits/"+sha] = {"tree": {"sha": sha}}
        data[root+"/git/trees/"+sha+"?recursive=1"] = trees[sha]

    def check():
        return fetch_decision(REPO, "main", 7, HEAD, POLICY | {"routine_review": REVIEW},
                              lambda path, **kw: data[path])
    assert check() == "eligible"
    trees[HEAD]["truncated"] = True
    assert check() != "eligible"
    trees[HEAD]["truncated"] = False
    trees[BASE]["tree"].append(trees[HEAD]["tree"][1])
    assert check() != "eligible"
    trees[BASE]["tree"].pop()
    trees[HEAD]["tree"][1]["mode"] = "120000"
    assert check() != "eligible"


def test_trusted_reviewer_must_approve_the_current_commit():
    policy = POLICY | {"routine_review": REVIEW, "reviewers": [22, 23]}
    assert assess(policy=policy, reviews=[REVIEWS[0] | {"user": {"id": 23}}]) != "eligible"
    assert assess(policy=policy, reviews=[REVIEWS[0] | {"commit_id": BASE}]) != "eligible"


@pytest.mark.parametrize("name", [
    "app/features/Notes.swift", "src/forms/SaveButton.tsx", "lib/format.py",
    "tests/test_save.py", "docs/images/layout.svg", ".cursor/plans/archive/notes.md",
    "skills/heman-dev/README.md",
])
def test_routine_examples_need_trusted_evidence(name):
    files = [{"filename": name, "status": "modified"}]
    assert decision(files=files) != "eligible"
    assert assess(REVIEW | {"files": {name: "modified"}}, pr=PR, files=files) == "eligible"


@pytest.mark.parametrize("status", ["deleted", "renamed", "removed", "copied", "unknown"])
def test_unexpected_status_is_denied(status):
    assert assess(REVIEW | {"files": {"src/a.ts": status}}, pr=PR,
                  files=[dict(filename="src/a.ts", status=status)]) != "eligible"


@pytest.mark.parametrize("name", ["src/stripe.ts", "app/login.ts", "src/credentials.ts",
                                  "src/risk_classification.py", "src/apiKey.ts", "lib/passwords.py",
                                  "src/ci/jobs.ts", "app/middleware.ts", "src/webhooks.ts", "src/db/index.ts"])
def test_privileged_subsystems_remain_manual(name):
    assert assess(REVIEW | {"files": {name: "modified"}}, pr=PR,
                  files=[dict(filename=name, status="modified")]) != "eligible"


@pytest.mark.parametrize("body", [None, "", f"Heman-Base: {HEAD}",
                                 f"Heman-Base: {BASE}\nHeman-Base: {HEAD}",
                                 f"Heman-Base: {BASE}\nHeman-Base: {BASE}"])
def test_operator_requires_one_exact_review_marker(body):
    assert assess(reviews=[REVIEWS[0] | {"body": body}]) != "eligible"
