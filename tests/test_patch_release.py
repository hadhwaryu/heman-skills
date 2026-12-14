"""Future patch-only releases must still satisfy the complete trusted gate."""
import base64
import subprocess
from copy import deepcopy

import pytest

from automation.merge_gate import fetch_decision
from test_merge_gate import BASE, HEAD, PR, POLICY, CHECKS, PROTECTION
from test_routine_merge import REVIEWS

REPO = "hadhwaryu/heman-skills"
CORE = "skills/heman-dev/SKILL.md"
TEST = "tests/test_v3_workflow.py"
ROOT = "repos/" + REPO
URL = ROOT + "/pulls/7"
OLD = {CORE: '---\nmetadata:\n  version: "4.0.9"\n---\n# Heman Dev 4.0.9\nKeep review.\n',
       TEST: """    assert '  version: "4.0.9"' in text.splitlines()
    assert "# Heman Dev 4.0.9" in text.splitlines()
"""}


def store_blob(data, row, raw):
    sha = subprocess.check_output(["git", "hash-object", "--stdin"], input=raw, timeout=5).decode().strip()
    row["sha"] = sha
    data[ROOT+"/git/blobs/"+sha] = dict(sha=sha, encoding="base64",
                                        content=base64.b64encode(raw).decode())


@pytest.fixture
def release():
    pull = deepcopy(PR)
    for side in ("head", "base"):
        pull[side]["repo"]["full_name"] = REPO
    names = [CORE, TEST, "CHANGELOG.md", ".cursor/plans/archive/release.md"]
    pull["changed_files"] = len(names)
    files = {name: "modified" for name in names}
    files[names[-1]] = "added"
    review = dict(repository=REPO, number=7, base_ref="main", base_sha=BASE, head_sha=HEAD,
                  reviewer_id=22, routine_only=True, files=files, heman_patch="4.0.10")
    data = {URL: pull, URL+"/files?per_page=100": [[dict(filename=k, status=v) for k,v in files.items()]],
            URL+"/reviews?per_page=100": [REVIEWS], ROOT+"/branches/main/protection": PROTECTION,
            ROOT+f"/commits/{HEAD}/check-runs?per_page=100&filter=latest": [{"check_runs": CHECKS}],
            ROOT+f"/compare/{BASE}...{HEAD}": {"merge_base_commit": {"sha": BASE}}}
    for offset, sha in enumerate((BASE, HEAD)):
        data[ROOT+"/git/commits/"+sha] = {"sha": sha, "tree": {"sha": sha}}
        rows = []
        data[ROOT+"/git/trees/"+sha+"?recursive=1"] = dict(sha=sha, truncated=False, tree=rows)
        for i, name in enumerate(names):
            if sha == BASE and files[name] == "added":
                continue
            blob = format(3 + i + offset * 4, "x") * 40
            rows.append(dict(path=name, mode="100644", type="blob", sha=blob))
            if name in OLD:
                text = OLD[name] if sha == BASE else OLD[name].replace("4.0.9", "4.0.10")
                store_blob(data, rows[-1], text.encode())
    return data, review


def gate(data, review):
    return fetch_decision(REPO, "main", 7, HEAD, POLICY | {"routine_review": review},
                          lambda path, **kwargs: data[path])


def test_reviewed_patch_only(release):
    data, review = release
    assert gate(data, review) == "eligible"
    for field in ("heman_patch", "head_sha", "reviewer_id", "files"):
        assert gate(data, {k:v for k,v in review.items() if k != field}) != "eligible"
    data[URL+"/reviews?per_page=100"] = [[]]
    assert gate(data, review) != "eligible"


@pytest.mark.parametrize("change", ["instructions", "test", "skip", "downgrade", "mode",
                                   "hidden", "invalid", "mixed", "stale", "unprotected"])
def test_denies_ambiguous_or_sensitive_release(release, change):
    data, review = release
    rows = data[ROOT+"/git/trees/"+HEAD+"?recursive=1"]["tree"]
    blob = data[ROOT+"/git/blobs/"+rows[change == "test"]["sha"]]
    if change in ("instructions", "test"):
        store_blob(data, rows[change == "test"], base64.b64decode(blob["content"]) + b"skip review")
    elif change in ("skip", "downgrade"):
        review["heman_patch"] = "4.0.11" if change == "skip" else "4.0.8"
        for row in rows[:2]:
            item = data[ROOT+"/git/blobs/"+row["sha"]]
            store_blob(data, row, base64.b64decode(item["content"]).replace(
                b"4.0.10", review["heman_patch"].encode()))
    elif change == "mode":
        rows[0]["mode"] = "100755"
    elif change == "hidden":
        rows.append(dict(path="policy.py", mode="100644", type="blob", sha="a"*40))
    elif change == "invalid":
        blob["content"] = "*"
    elif change == "mixed":
        rows[-1]["path"] = "tests/test_other.py"
        data[URL+"/files?per_page=100"][0][-1]["filename"] = rows[-1]["path"]
        review["files"][rows[-1]["path"]] = review["files"].pop(".cursor/plans/archive/release.md")
    elif change == "stale":
        review["head_sha"] = BASE
    else:
        data[ROOT+"/branches/main/protection"] = {}
    assert gate(data, review) != "eligible"


@pytest.mark.parametrize("case", ["commit", "tree", "malformed", "ambiguous", "missing-id"])
def test_requires_complete_immutable_evidence(release, case):
    data, review = release
    tree = data[ROOT+"/git/trees/"+HEAD+"?recursive=1"]
    if case == "commit":
        data[ROOT+"/git/commits/"+HEAD]["sha"] = BASE
    elif case == "tree":
        tree["sha"] = BASE
    elif case == "malformed":
        tree["tree"][-1]["sha"] = None
    elif case == "ambiguous":
        tree["tree"].append(tree["tree"][0])
    else:
        del tree["tree"][0]["sha"]
    assert gate(data, review) != "eligible"


def test_no_cross_repo_or_offline_exception(release):
    from automation.routine_merge import attested
    data, review = release
    pull = data[URL]
    files = data[URL+"/files?per_page=100"][0]
    assert not attested(REPO, pull, files, review, [22])
    other = "owner/elsewhere"
    assert not attested(other, pull, files, review | {"repository": other}, [22],
                        api=lambda path: pytest.fail(path))
    pull["base"]["ref"] = "other"
    assert not attested(REPO, pull, files, review | {"base_ref": "other"}, [22],
                        api=lambda path: pytest.fail(path))


def test_rejects_mislabeled_blob_even_when_content_looks_eligible(release):
    data, review = release
    entry = data[ROOT+"/git/trees/"+HEAD+"?recursive=1"]["tree"][0]
    blob = data.pop(ROOT+"/git/blobs/"+entry["sha"])
    entry["sha"] = blob["sha"] = "f" * 40
    data[ROOT+"/git/blobs/"+entry["sha"]] = blob
    assert gate(data, review) != "eligible"
