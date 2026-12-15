"""Verify external owner consent in the protected production operator only."""
import hashlib
import json
import re
import subprocess
from pathlib import Path
from time import time

ROOT = Path("/etc/heman-sensitive")
REPOS = {"claimiq", "engineering-portfolio", "heman-whisper", "hisaab-ai", "streamops-ai"}
PREFIX = "owner-sensitive-v1 "
FIELDS = ("repository", "session", "base_branch", "base_commit", "scope", "mode",
          "operations", "eligible_merge", "issued_at", "expires_at")


def require(ok):
    if not ok:
        raise ValueError("missing or mismatched sensitive delivery evidence")


def unique(items):
    result = dict(items)
    require(len(result) == len(items))
    return result


def identity(repo, session, base):
    name = repo.removeprefix("hadhwaryu/")
    require(name in REPOS and repo == "hadhwaryu/" + name
            and re.fullmatch("[a-f0-9]{32}", session) and re.fullmatch("[a-f0-9]{40}", base))
    return name


def authorize(grant, repo, session, base):
    """Re-read on every operation. Removing the external grant revokes consent."""
    name = identity(repo, session, base)
    record = ROOT / name / (session + ".json")
    signed = read_signed(record, "heman-sensitive-v1")
    return validate(signed, grant, repo, session, base)


def read_signed(record, namespace):
    with record.open("rb") as stream:
        data = stream.read(16385)
    require(0 < len(data) <= 16384)
    subprocess.run(
        ["/usr/bin/ssh-keygen", "-Y", "verify", "-f", str(record.parent / "owners"),
         "-I", "hadhwaryu", "-n", namespace, "-s", str(record) + ".sig"],
        input=data, capture_output=True, check=True, timeout=10, env={"PATH": "/usr/bin:/bin"})
    return json.loads(data.decode("utf-8"), object_pairs_hook=unique)


def validate(signed, grant, repo, session, base, *, required_prefix=PREFIX):
    require(type(signed) is dict)
    paths = signed.pop("paths", None)
    require(signed == {k: grant[k] for k in FIELDS}
            and signed["repository"] == repo and signed["session"] == session
            and signed["base_branch"] == "main" and signed["base_commit"] == base
            and signed["mode"] == "autonomous" and signed["eligible_merge"] is True
            and sorted(signed["operations"]) == ["merge-request", "publish", "remediate"]
            and signed["scope"].startswith(required_prefix)
            and signed["scope"][len(required_prefix):].strip()
            and signed["scope"].isprintable() and len(signed["scope"]) <= 4000)
    start, end = signed["issued_at"], signed["expires_at"]
    require(type(start) is type(end) is int and start <= time() < end <= start + 86400)
    require(type(paths) is list and 1 <= len(paths) <= 32 and len(set(paths)) == len(paths))
    for path in paths:
        require(isinstance(path, str) and len(path) <= 220 and ".." not in path
                and re.fullmatch(r"[\w-][\w.-]*(?:/[\w-][\w.-]*)*", path, re.ASCII)
                and not re.search(r"policy|operator|approval|workflow|\.env|credential|secret|"
                                  r"deploy|signing|migration|infra|AGENTS\.md", path, re.I))
    if repo == "hadhwaryu/heman-whisper":
        native = {"src-tauri/src/shortcut/native_keys.rs",
                  "src-tauri/src/shortcut/native_keys/finish.rs"}
        coordinator = "src-tauri/src/transcription_coordinator.rs"
        prefix = PREFIX + "native-hotkeys "
        if native.intersection(paths) or coordinator in paths or signed["scope"].startswith(prefix):
            require(signed["scope"].startswith(prefix) and signed["scope"][len(prefix):].strip()
                    and native.intersection(paths))
    return set(paths)


def review(grant, state, head, tree, reviewer, paths):
    suite = state["coordination"]["checks"]["suite"]
    base = grant["base_commit"]
    require(state["verified"] is True and state["held"] is False
            and suite[:4] == [state["revision"], "main", base, head] and suite[4]
            and re.fullmatch("[a-f0-9]{40}", head) and re.fullmatch("[a-f0-9]{40}", tree)
            and re.fullmatch("[a-zA-Z0-9_-]{3,64}", reviewer) and reviewer != "hadhwaryu")
    return dict(repository=grant["repository"], session=grant["session"], branch=state["branch"],
                target="main", base=base, head=head, tree=tree, reviewer=reviewer,
                verdict="approved", risk="owner-sensitive", paths=sorted(paths), suite=suite,
                scope_digest=hashlib.sha256(grant["scope"].encode()).hexdigest(),
                issued=grant["issued_at"], expires=grant["expires_at"])


def proposal(state, paths):
    require(state["phase"] in ("spec", "plan", "build") and state["revision"] == 1
            and state["held"] is False and state["pr"] is None)
    grant = state["delivery_authorization"]
    require(grant["session"] == state["id"])
    repo, session, base = grant["repository"], state["id"], grant["base_commit"]
    identity(repo, session, base)
    payload = dict({k: grant[k] for k in FIELDS}, paths=paths)
    validate(payload.copy(), grant, repo, session, base)
    require(len(json.dumps(payload, sort_keys=True, indent=2)) < 16384)
    return payload


def main():
    import argparse

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=("propose", "check"))
    parser.add_argument("session")
    parser.add_argument("paths", nargs="*")
    args = parser.parse_args()
    require(re.fullmatch("[0-9a-f]{32}", args.session))
    helper = Path.home() / ".agents/skills/heman-dev/scripts/session.py"
    result = subprocess.run(["/opt/homebrew/bin/python3", "-EBS", helper, "status", args.session],
                            capture_output=True, timeout=25, check=True)
    state = json.loads(result.stdout)
    require(state["id"] == args.session and state["held"] is False
            and Path(state["workspace"]).resolve() == Path.cwd())
    if args.command == "propose":
        import sys
        sys.path.insert(0, str(Path(__file__).resolve().parent))
        import routine
        payload = proposal(state, args.paths)
        paths = set(args.paths)
        docs = {"README.md", "CHANGELOG.md", "CONTRIBUTING.md"}
        require(paths - docs and all(routine.eligible(payload["repository"], path, docs, paths)
                                     for path in paths))
        print(json.dumps(payload, sort_keys=True, indent=2))
    else:
        require(not args.paths)
        grant = state["delivery_authorization"]
        authorize(grant, grant["repository"], args.session, grant["base_commit"])
        print("Signature verified. Session and provider checks remain required.")


if __name__ == "__main__":
    main()
