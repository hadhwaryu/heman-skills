import json
import subprocess
from types import SimpleNamespace

import pytest

from automation import owner_sensitive as gate


@pytest.fixture
def job(tmp_path, monkeypatch):
    grant = dict(session="a"*32, repository="hadhwaryu/claimiq", base_branch="main",
                 base_commit="b"*40, scope="owner-sensitive-v1 Redact private fields",
                 issued_at=100, expires_at=500, eligible_merge=True, mode="autonomous",
                 operations=["publish", "remediate", "merge-request"])
    directory = tmp_path / "claimiq"
    directory.mkdir()
    monkeypatch.setattr(gate, "ROOT", tmp_path)
    monkeypatch.setattr(gate, "time", lambda: 120)
    calls = []

    def verify(args, **kwargs):
        calls.append((args, kwargs))
    monkeypatch.setattr(subprocess, "run", verify)
    path = directory / (grant["session"] + ".json")
    manifest = dict(grant, paths=["claimiq/retrieval.py"])
    path.write_text(json.dumps(manifest))
    return SimpleNamespace(grant=grant, manifest=manifest, path=path, calls=calls)


def check(job):
    return gate.authorize(job.grant, "hadhwaryu/claimiq", "a"*32, "b"*40)


def test_signature_and_revocation(job):
    assert check(job) == {"claimiq/retrieval.py"}
    args, kw = job.calls[0]
    assert args[:3] == ["/usr/bin/ssh-keygen", "-Y", "verify"]
    assert "hadhwaryu" in args and "heman-sensitive-v1" in args
    assert kw["input"] == job.path.read_bytes() and kw["check"] and kw["timeout"] <= 10
    job.path.unlink()
    with pytest.raises(OSError):
        check(job)


def test_untrusted_signature(job, monkeypatch):
    def reject(*args, **kw):
        raise subprocess.CalledProcessError(1, "verify")
    monkeypatch.setattr(subprocess, "run", reject)
    with pytest.raises(subprocess.CalledProcessError):
        check(job)


@pytest.mark.parametrize("field,value", [
    ("session", "../other"), ("repository", "hadhwaryu/heman-skills"),
    ("base_branch", "other"), ("base_commit", "e"*40), ("scope", "other"),
    ("issued_at", 130), ("expires_at", 120), ("expires_at", 90000),
    ("eligible_merge", False), ("operations", ["publish"]), ("mode", "strict"),
])
def test_invalid_even_when_signed(job, field, value):
    job.grant[field] = job.manifest[field] = value
    job.path.write_text(json.dumps(job.manifest))
    with pytest.raises(ValueError):
        check(job)


@pytest.mark.parametrize("path", ["../a", ".github/workflows/ci.yml", "AGENTS.md",
                                  "src/policy.py", "claimiq/../auth.py", "a\nfile"])
def test_untrusted_path(job, path):
    job.manifest["paths"].append(path)
    job.path.write_text(json.dumps(job.manifest))
    with pytest.raises(ValueError):
        check(job)


def test_changed_scope_and_duplicate_fields(job):
    job.grant["scope"] += " and export"
    with pytest.raises(ValueError):
        check(job)
    job.path.write_text('{"scope":"other",' + json.dumps(job.manifest)[1:])
    with pytest.raises(ValueError):
        check(job)


def test_review_binding(job):
    head = "c"*40
    state = dict(verified=True, held=False, revision=1, branch="feat/redact",
                 coordination={"checks": {"suite": [1, "main", "b"*40, head, "test"]}})
    key = gate.review(job.grant, state, head, "d"*40, "reviewer", check(job))
    assert key["head"] == head and key["tree"] == "d"*40 and key["risk"] == "owner-sensitive"
    for change in ({"held": True}, {"revision": 2}, {"verified": False}):
        with pytest.raises(ValueError):
            gate.review(job.grant, dict(state, **change), head, "d"*40, "reviewer", check(job))
    with pytest.raises(ValueError):
        gate.review(job.grant, state, "e"*40, "d"*40, "reviewer", check(job))


def test_proposal_is_only_the_signed_payload(job):
    state = dict(delivery_authorization=dict(job.grant, version=1), id="a"*32,
                 held=False, revision=1, phase="spec", pr=None)
    paths = job.manifest["paths"]
    assert gate.proposal(state, paths) == job.manifest
    for change in (dict(phase="shipped"), dict(revision=2), dict(held=True), dict(pr={})):
        with pytest.raises(ValueError):
            gate.proposal(dict(state, **change), paths)


def test_workflow_requires_separate_approval_and_protected_delivery():
    from pathlib import Path
    root = Path(__file__).resolve().parents[1]
    skill = root / "skills/heman-dev"
    for file in ("SKILL.md", "references/ship.md", "references/independent-review.md",
                 "references/autonomous-delivery.md"):
        assert "owner-sensitive-v1" in (skill / file).read_text()
    template = (root / "automation/owner-sensitive/global.md").read_text()
    for marker in ("verify-sensitive", "attest-sensitive", "deliver-sensitive",
                   "check-delivery", "human review and merge", "counted approval"):
        assert marker in template


@pytest.mark.parametrize("paths", [[], ["AGENTS.md"], ["../bad"], ["x", "x"]])
def test_invalid_proposal_before_signing(job, paths):
    state = dict(delivery_authorization=job.grant, id="a"*32, held=False,
                 revision=1, phase="build", pr=None)
    with pytest.raises(ValueError):
        gate.proposal(state, paths)
    job.grant["expires_at"] = 115
    with pytest.raises(ValueError):
        gate.proposal(state, job.manifest["paths"])
    assert not job.calls


def test_native_keys_require_explicit_purpose(job):
    grant = dict(job.grant, repository="hadhwaryu/heman-whisper")
    paths = ["src-tauri/src/shortcut/native_keys.rs", "src-tauri/src/transcription_coordinator.rs"]
    state = dict(delivery_authorization=grant, id=grant["session"], held=False,
                 revision=1, phase="plan", pr=None)
    with pytest.raises(ValueError):
        gate.proposal(state, paths)
    grant["scope"] = gate.PREFIX + "native-hotkeys Finish locked dictation"
    assert gate.proposal(state, paths)["paths"] == paths
    with pytest.raises(ValueError):
        gate.proposal(state, paths[1:])


def test_pilot_is_separate_and_revocable(job, monkeypatch):
    from automation import sensitive_pilot as pilot

    grant = dict(job.grant, repository=pilot.REPO, scope=pilot.SCOPE)
    with pytest.raises(ValueError):
        gate.identity(pilot.REPO, grant["session"], grant["base_commit"])
    with pytest.raises(ValueError):
        pilot.proposal(job.grant)
    payload = pilot.proposal(grant)
    assert payload == dict(grant, paths=["README.md"])
    monkeypatch.setattr(pilot, "ROOT", job.path.parent)
    job.path.write_text(json.dumps(payload))
    pilot.authorize(grant)
    assert "heman-sensitive-pilot-v1" in job.calls[-1][0]
    for change in [dict(paths=["src/main.rs"]), dict(scope=gate.PREFIX+"other"),
                   dict(session="../bad"), dict(expires_at=120)]:
        job.path.write_text(json.dumps(dict(payload, **change)))
        with pytest.raises(ValueError):
            pilot.authorize(grant)
    job.path.unlink()
    with pytest.raises(OSError):
        pilot.authorize(grant)


def test_pilot_binding_and_withdrawal(job, monkeypatch):
    from automation import sensitive_pilot as pilot

    head = "c"*40
    pr = dict(number=8, repository=pilot.REPO, head=head)
    grant = dict(job.grant, repository=pilot.REPO, scope=pilot.SCOPE, pull_request=pr)
    state = dict(id=grant["session"], phase="shipped", pr=pr, verified=True, held=False,
                 revision=1, branch="update/fixture",
                 coordination={"checks": {"suite": [1, "main", "b"*40, head, "tests"]}})
    candidate = dict(pr, session=state["id"], base=grant["base_commit"], branch=state["branch"],
                     tree="d"*40, reviewer="independent", verdict="Approve", expires=500)
    monkeypatch.setattr(pilot, "ROOT", job.path.parent)
    job.path.write_text(json.dumps(pilot.proposal(grant)))
    pilot.check_candidate(grant, state, candidate)
    for change in [dict(held=True), dict(revision=2), dict(phase="build"), dict(branch="main")]:
        with pytest.raises(ValueError):
            pilot.check_candidate(grant, dict(state, **change), candidate)
    for change in [dict(head="e"*40), dict(number=9), dict(reviewer="hadhwaryu"), dict(verdict="Reject")]:
        with pytest.raises(ValueError):
            pilot.check_candidate(grant, state, dict(candidate, **change))
    job.path.unlink()
    with pytest.raises(OSError):
        pilot.check_candidate(grant, state, candidate)


def test_no_cross_route_scope(job):
    from automation import sensitive_pilot as pilot

    assert pilot.SCOPE.startswith("owner-sensitive-pilot-v1 ")
    with pytest.raises(ValueError):
        pilot.proposal(dict(job.grant, repository=pilot.REPO))
    wrong = dict(job.grant, scope=pilot.SCOPE)
    with pytest.raises(ValueError):
        gate.validate(dict(wrong, paths=["claimiq/retrieval.py"]), wrong,
                      wrong["repository"], wrong["session"], wrong["base_commit"])
