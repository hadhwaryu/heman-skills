"""Exercise the installed watcher without live credentials or network."""
import json
import subprocess

import pytest

from automation import watch_release as w


BASE, HEAD, MERGE, TREE = (c * 40 for c in "abcd")


def docs_git(cmd, diff="M\tREADME.md"):
    return {"rev-parse": TREE, "rev-list": f"{MERGE} {BASE}", "diff": diff,
            "ls-tree": "100644 blob " + HEAD + "\tREADME.md"}[cmd]


@pytest.fixture
def evidence(monkeypatch):
    pr = dict(number=1, merged=True, merge_commit_sha=MERGE, auto_merge=None,
              merged_by=dict(login="hadhwaryu", type="User"), head=dict(sha=HEAD),
              base=dict(ref="main", repo=dict(full_name=w.REPO)), user=dict(id=1))
    rows = [dict(name=name, app=dict(slug="github-actions"), conclusion="success", head_sha=HEAD)
            for name in ("security", "secret-scan", "tests")]
    data = {
        f"commits/{MERGE}/pulls?per_page=100": [pr],
        "pulls/1": pr,
        f"commits/{HEAD}": dict(sha=HEAD, commit=dict(tree=dict(sha=TREE))),
        "pulls/1/reviews?per_page=100": [],
        f"commits/{HEAD}/check-runs?per_page=100": dict(total_count=3, check_runs=rows),
        f"commits/{HEAD}/status?per_page=100": dict(total_count=0),
    }
    monkeypatch.setattr(w, "api", data.__getitem__)
    monkeypatch.setattr(w, "git", lambda *args: docs_git(args[0]))
    monkeypatch.delenv("HEMAN_OPERATOR_RECEIPTS", raising=False)
    return data


def test_owner_review(evidence):
    assert w.review(MERGE, BASE) == 1
    evidence["pulls/1/reviews?per_page=100"].append(dict(state="CHANGES_REQUESTED", commit_id=BASE))
    with pytest.raises(ValueError):
        w.review(MERGE, BASE)


@pytest.mark.parametrize("defect", ["checks", "head", "status", "tree", "owner", "target", "duplicate"])
def test_invalid_evidence(evidence, defect):
    checks = evidence[f"commits/{HEAD}/check-runs?per_page=100"]["check_runs"]
    if defect == "checks":
        checks[1]["conclusion"] = "failure"
    elif defect == "head":
        checks[1]["head_sha"] = BASE
    elif defect == "status":
        evidence[f"commits/{HEAD}/status?per_page=100"].update(total_count=1, state="pending")
    elif defect == "tree":
        evidence[f"commits/{HEAD}"]["commit"]["tree"]["sha"] = HEAD
    elif defect == "owner":
        evidence["pulls/1"]["merged_by"]["login"] = "other"
    elif defect == "target":
        evidence["pulls/1"]["base"]["ref"] = "alternate"
    else:
        evidence[f"commits/{MERGE}/pulls?per_page=100"] *= 2
    with pytest.raises(ValueError):
        w.review(MERGE, BASE)


def test_automatic_requires_bound_operator_and_counted_review(evidence, monkeypatch):
    evidence["pulls/1"]["auto_merge"] = dict(merge_method="squash")
    with pytest.raises(ValueError):
        w.review(MERGE, BASE)
    receipt = dict(repository=w.REPO, number=1, base_ref="main", base_sha=BASE,
                   head_sha=HEAD, merge_sha=MERGE, tree=TREE, method="SQUASH", eligible=True,
                   server_enforced=True, counted_approval=True, reviewer_id=2)
    monkeypatch.setattr(w, "_receipt", lambda sha: receipt)
    with pytest.raises(ValueError):
        w.review(MERGE, BASE)
    approval = dict(state="APPROVED", commit_id=HEAD, body=f"Heman-Base: {BASE}", user=dict(id=2))
    evidence["pulls/1/reviews?per_page=100"].append(approval)
    assert w.review(MERGE, BASE) == 1
    for key in receipt:
        old, receipt[key] = receipt[key], None
        with pytest.raises(ValueError):
            w.review(MERGE, BASE)
        receipt[key] = old
    for diff in ["A\tREADME.md", "M\tskills/heman-dev/SKILL.md", "M\tREADME.md\nM\tother", ""]:
        monkeypatch.setattr(w, "git", lambda *a: docs_git(a[0], diff))
        with pytest.raises(ValueError):
            w.review(MERGE, BASE)


def test_untrusted_receipt(monkeypatch, tmp_path):
    monkeypatch.setenv("HEMAN_OPERATOR_RECEIPTS", str(tmp_path))
    path = tmp_path / (MERGE + ".json")
    path.write_text("{}")
    path.chmod(0o666)
    with pytest.raises(ValueError):
        w._receipt(MERGE)


def test_status_sanitized_and_notified_once(tmp_path, monkeypatch):
    calls = []
    monkeypatch.setattr(w, "run", lambda home: (_ for _ in ()).throw(ValueError("private data")))
    monkeypatch.setattr(subprocess, "run", lambda *a, **kw: calls.append(a))
    status = tmp_path / "status.json"
    assert w.poll(tmp_path, status) == w.poll(tmp_path, status) == 1
    assert len(calls) == 1
    assert "private data" not in status.read_text()
    assert json.loads(status.read_text())["error"]


@pytest.mark.parametrize("value", ["4", "04.0.4", "4.0.4-dev", "4.０.4"])
def test_bad_version(value):
    with pytest.raises(ValueError):
        w.read_version(f'---\nname: heman-dev\nmetadata:\n  version: "{value}"\n---\n')


@pytest.mark.parametrize("problem", ["merge", "mode"])
def test_auto_squash_requires_regular_docs_and_one_parent(evidence, monkeypatch, problem):
    evidence["pulls/1"]["auto_merge"] = dict(merge_method="squash")
    evidence["pulls/1/reviews?per_page=100"].append(dict(
        state="APPROVED", commit_id=HEAD, body=f"Heman-Base: {BASE}", user=dict(id=2)))
    monkeypatch.setattr(w, "_receipt", lambda sha: dict(
        repository=w.REPO, number=1, base_ref="main", base_sha=BASE,
        head_sha=HEAD, merge_sha=MERGE, tree=TREE, method="SQUASH", eligible=True,
        server_enforced=True, counted_approval=True, reviewer_id=2))

    def fake(*args):
        return {"rev-parse": TREE, "rev-list": f"{MERGE} {BASE}" + (" " + HEAD if problem == "merge" else ""),
                "diff": "M\tREADME.md", "ls-tree": "100755 blob " + HEAD + "\tREADME.md"}[args[0]]

    monkeypatch.setattr(w, "git", fake)
    with pytest.raises(ValueError):
        w.review(MERGE, BASE)


@pytest.mark.parametrize("fault", [
    None, "missing", "symlink", "writable", "oversized", "duplicate", "parent",
    "mode", "merge", "tree", "base", "head", "branch", "number", "repo_id",
    "actor", "author", "fork", "review", "reviewer", "check", "gate", "app",
    "ci", "code", "configured", "label",
])
def test_selected_docs_operator(evidence, monkeypatch, tmp_path, fault):
    monkeypatch.setenv("HOME", str(tmp_path))
    folder = tmp_path / ".local/share/heman-production/selected-heman-skills-reviews"
    folder.mkdir(parents=True, mode=0o700)
    pr = evidence["pulls/1"]
    pr["merged_by"] = dict(id=369138438, type="Bot", login="heman-production-merge-4483675[bot]")
    pr["user"]["id"] = 4483675
    pr["base"].update(sha=BASE, repo=dict(id=1466995471, full_name=w.REPO))
    pr["head"].update(ref="fix/link", repo=pr["base"]["repo"].copy())
    approval = dict(id=45, state="APPROVED", commit_id=HEAD, user=dict(id=369138152),
                    body=f"Independent review by /root/review for low-risk docs.\n\nHeman-Base: {BASE}")
    evidence["pulls/1/reviews?per_page=100"].append(approval)
    checks = evidence[f"commits/{HEAD}/check-runs?per_page=100"]
    gate = dict(id=47, name="heman-production-gate", head_sha=HEAD,
                app=dict(id=6219893, slug="operator"), conclusion="success")
    checks["check_runs"].append(gate)
    checks["total_count"] += 1
    job = dict(repo=w.REPO, repo_id=1466995471, head=HEAD, tree=TREE, base=BASE,
               branch="fix/link", number=1, reviewer_id=369138152, app_id=6219893,
               checks=["tests", "security", "secret-scan"])
    record = dict(mode="docs", session="a"*32, reviewer="/root/review",
                  merge=MERGE, job=job, review=45, check=47)
    if fault == "label":
        approval["body"] = approval["body"].replace("low-risk docs", "owner-confirmed skill guide")
    elif fault in job:
        job[fault] = "wrong"
    elif fault in record:
        record[fault] = "wrong"
    elif fault == "actor":
        pr["merged_by"]["id"] += 1
    elif fault == "author":
        pr["user"]["id"] += 1
    elif fault == "fork":
        pr["head"]["repo"]["id"] += 1
    elif fault == "gate":
        gate["id"] += 1
    elif fault == "app":
        gate["app"]["id"] += 1
    elif fault == "ci":
        checks["check_runs"][0]["conclusion"] = "failure"
    elif fault == "code":
        monkeypatch.setattr(w, "git", lambda *args: docs_git(args[0], "M\ttools/code.py"))
    elif fault == "configured":
        monkeypatch.setenv("HEMAN_OPERATOR_RECEIPTS", "invalid")
    path = folder / ("verified-" + HEAD)
    raw = json.dumps(record)
    if fault == "duplicate":
        raw = '{"mode":"app",' + raw[1:]
    path.write_text(raw + (" " * 4096 if fault == "oversized" else ""))
    path.chmod(0o666 if fault == "writable" else 0o600)
    if fault == "parent":
        folder.chmod(0o777)
    if fault == "symlink":
        path.symlink_to(path.rename(folder / "other"))
    if fault == "missing":
        path.unlink()
    if fault is None:
        assert w.review(MERGE, BASE) == 1
    else:
        with pytest.raises(ValueError):
            w.review(MERGE, BASE)


@pytest.mark.parametrize("fault", [None, "diff", "metadata", "other"])
def test_owner_confirmed_activation(monkeypatch, fault):
    from automation import confirmed_skill as c

    root = "skills/situational/meeting-followup/"
    name = root + "SKILL.md"
    old = "---\nname: meeting-followup\ndescription: Sample\n---\nbody"
    new = old.replace("\n---\n", '\nmetadata:\n  version: "1.0.0"\n---\n')
    before = {name: old, root+"README.md": "Old"}
    after = {name: new, root+"README.md": "New"}
    if fault == "metadata":
        after[name] += "body"
    if fault == "diff":
        after["automation/file.py"] = "extra"

    def git(cmd, *args):
        if cmd == "diff":
            return "\n".join("M\t" + path for path in after)
        if cmd == "show":
            rev, path = args[0].split(":", 1)
            return (before if rev == BASE else after).get(path, "")
        if cmd == "cat-file":
            return "100"
        return docs_git(cmd)
    monkeypatch.setattr(w, "git", git)
    monkeypatch.setattr(w.engine, "git", lambda *args: git(*args).encode())
    monkeypatch.delenv("HEMAN_OPERATOR_RECEIPTS", raising=False)
    monkeypatch.setattr(w, "selected_record", lambda head: {"mode": "confirmed" if fault != "other" else "manual"})
    monkeypatch.setattr(w, "selected_reviewer", lambda *args: (369138152, "confirmed" if fault != "other" else "manual"))
    reviews = [dict(user=dict(id=369138152), state="APPROVED", commit_id=HEAD,
                    body=f"Heman-Base: {BASE}")]
    pr = dict(auto_merge=None, merged_by=dict(id=369138438))
    if fault:
        with pytest.raises(ValueError):
            w.automatic(pr, BASE, MERGE, HEAD, TREE, reviews, [])
    else:
        w.automatic(pr, BASE, MERGE, HEAD, TREE, reviews, [])
