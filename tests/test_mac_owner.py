"""Offline interop. The production executable never receives a valid signing request."""
import json
from pathlib import Path
import subprocess
import sys
import time

import pytest

from automation import owner_sensitive as gate

ROOT = Path(__file__).resolve().parents[1]
MAC = ROOT / "automation/owner-sensitive/mac"


def test_mac_signer_boundary():
    native = (MAC / "main.swift").read_text()
    for control in ("kSecAttrTokenIDSecureEnclave", "kSecUseDataProtectionKeychain",
                    ".userPresence", ".privateKeyUsage", "SecKeyCreateSignature",
                    "kSecAttrAccessibleWhenUnlockedThisDeviceOnly", "LAContext()"):
        assert control in native
    assert "P256.Signing.PrivateKey(" not in native
    assert "Process(" not in native
    assert "review: { true }" not in native
    assert "task.approve(review: { review(task, digest: digest) }" in native


@pytest.mark.skipif(sys.platform != "darwin", reason="Apple SDK and CryptoKit required")
def test_mac_approval(tmp_path, monkeypatch):
    def run(*args, data=None, success=True):
        result = subprocess.run(args, input=data, capture_output=True, timeout=90, cwd=tmp_path)
        if success:
            assert result.returncode == 0, result.stderr.decode()
        else:
            expected = (1, 255) if args[0] == "/usr/bin/ssh-keygen" else (1,)
            assert result.returncode in expected, result.stderr.decode()
        return result.stdout

    native, test = tmp_path / "owner", tmp_path / "fixture"
    shared = MAC / "Approval.swift"
    for output, entry in [(native, MAC / "main.swift"), (test, ROOT / "tests/mac/Fixture.swift")]:
        run("/usr/bin/swiftc", "-module-cache-path", tmp_path / "cache", shared, entry, "-o", output)
    assert not run(native, "sign", data=b"{}", success=False)
    start = int(time.time()) - 1
    grant = dict(session="a"*32, repository="hadhwaryu/claimiq", base_branch="main",
                 base_commit="b"*40, scope='owner-sensitive-v1 Redact "private" fields',
                 issued_at=start, expires_at=start + 86400, eligible_merge=True, mode="autonomous",
                 operations=["merge-request", "publish", "remediate"])
    proposal = gate.proposal(dict(phase="build", revision=1, held=False, pr=None,
                                  delivery_authorization=grant, id=grant["session"]),
                             ["claimiq/retrieval.py", "tests/test_demo.py"])
    data = (json.dumps(proposal, sort_keys=True, indent=2) + "\n").encode()
    directory = tmp_path / "claimiq"
    directory.mkdir()
    path = directory / (grant["session"] + ".json")
    path.write_bytes(data)
    run(test, data=data)
    (directory / "owners").write_bytes((tmp_path / "owners").read_bytes())
    sig = directory / (path.name + ".sig")
    sig.write_bytes((tmp_path / "signature").read_bytes())
    monkeypatch.setattr(gate, "ROOT", tmp_path)
    args = (grant, grant["repository"], grant["session"], grant["base_commit"])
    assert gate.authorize(*args) == set(proposal["paths"])
    run("/usr/bin/ssh-keygen", "-Y", "verify", "-f", directory / "owners",
        "-I", "hadhwaryu", "-n", "other", "-s", sig, data=data, success=False)
    path.write_bytes(data + b" ")
    with pytest.raises(subprocess.CalledProcessError):
        gate.authorize(*args)
    for change in [dict(scope="other"), dict(base_branch="release"), dict(eligible_merge=False),
                   dict(repository="hadhwaryu/heman-skills"), dict(operations=["publish"]),
                   dict(paths=["../src"]), dict(paths=["AGENTS.md"]), dict(paths=["a", "a"]),
                   dict(scope="owner-sensitive-v1 hidden\u202e"), dict(issued_at=start+500),
                   dict(expires_at=start), dict(expires_at=start+86401), dict(extra="yes")]:
        invalid = (json.dumps(dict(proposal, **change), sort_keys=True, indent=2) + "\n").encode()
        assert not run(test, data=invalid, success=False)
    for bad in (b"\n" * 500 + data, b" " * 16385 + data, b'{"session":"other",' + data[1:], data + b"{}"):
        assert not run(test, data=bad, success=False)
