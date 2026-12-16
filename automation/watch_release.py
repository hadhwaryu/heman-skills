"""Poll GitHub for verified Heman Dev upgrades. Never run fetched code."""
import base64
import json
import os
from pathlib import Path
import re
import stat
import subprocess
import sys
import tempfile
import time

if __package__:
    from . import activate_release as engine, confirmed_skill
else:  # The installed pair is run with python3 -IBS
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    import activate_release as engine
    import confirmed_skill

REPO = "hadhwaryu/heman-skills"
CORE = "skills/heman-dev/SKILL.md"
GH = "/opt/homebrew/bin/gh"
REQUIRED = {"security", "secret-scan", "tests"}
DOCS = {"M\tREADME.md", "M\tCHANGELOG.md", "M\tCONTRIBUTING.md"}


class Halt(ValueError):
    """Only static messages from local policy may enter the status file."""


def require(ok, message):
    if not ok:
        raise Halt(message)


def oid(value):
    require(isinstance(value, str) and re.fullmatch("[0-9a-f]{40}", value), "invalid revision")
    return value


def release_fields(header):
    """Recognize ambiguous keys too, then accept only the canonical pair."""
    return [line for line in header.splitlines()
            if re.match(r"""^\s*['"]?(?:metadata|version)['"]?\s*:""", line)]


def read_version(text, name="heman-dev"):
    header = text.split("\n---\n", 1)
    require(len(header) == 2 and text.startswith(f"---\nname: {name}\n"), "invalid core")
    versions = re.findall(r'^  version: "([^"]+)"$', header[0], re.M)
    require(len(versions) == 1
            and release_fields(header[0]) == ["metadata:", f'  version: "{versions[0]}"']
            and f'\nmetadata:\n  version: "{versions[0]}"' in header[0]
            and re.fullmatch(
        r"(?:0|[1-9][0-9]{0,5})(?:\.(?:0|[1-9][0-9]{0,5})){2}", versions[0]),
        "invalid version")
    return versions[0]


def api(path):
    result = subprocess.run([GH, "api", "--hostname", "github.com", "repos/" + REPO + "/" + path],
                            capture_output=True, timeout=25, check=True)
    require(len(result.stdout) <= 8 * 1024 * 1024, "oversized API response")
    return json.loads(result.stdout)


def main_tip():
    data = api("commits/main")
    return oid(data["sha"]), oid(data["commit"]["tree"]["sha"])


def git(*args):
    return engine.git(*args).decode().removesuffix("\n")


def fetch():
    git("init", "--bare", "--template=")
    git("-c", "credential.helper=", "-c", f"credential.helper=!{GH} auth git-credential",
        "fetch", "--no-tags", "--depth=101", f"https://github.com/{REPO}.git",
        "refs/heads/main:refs/remotes/origin/main")


def _receipt(sha):
    # Only an external operator can install evidence, never the watcher or PR.
    folder = Path(os.environ.get("HEMAN_OPERATOR_RECEIPTS", ""))
    require(folder.is_absolute() and folder.resolve(strict=True) == folder, "operator path required")
    for parent in [*reversed(folder.parents), folder]:
        info = parent.lstat()
        require(stat.S_ISDIR(info.st_mode) and info.st_uid == 0 and not info.st_mode & 0o022,
                "untrusted operator directory")
    path = folder / (oid(sha) + ".json")
    info = path.lstat()
    require(stat.S_ISREG(info.st_mode) and info.st_uid == 0 and not info.st_mode & 0o222
            and info.st_size <= 4096, "untrusted receipt")
    return json.loads(path.read_bytes())


def receipt_reviewer(pr, base, sha, head, tree):
    receipt = _receipt(sha)
    reviewer = receipt.get("reviewer_id")
    require(type(reviewer) is int and reviewer > 0 and reviewer != pr["user"]["id"]
            and type(receipt.get("number")) is int
            and receipt.get("eligible") is True and receipt.get("counted_approval") is True
            and receipt.get("server_enforced") is True
            and receipt == dict(repository=REPO, number=pr["number"], base_ref="main",
                                base_sha=base, head_sha=head, merge_sha=sha, tree=tree,
                                method="SQUASH", eligible=True, server_enforced=True,
                                counted_approval=True, reviewer_id=reviewer), "invalid receipt")
    return reviewer


def selected_record(head):
    """Read only the installed operator's private, completed result."""
    def unique(pairs):
        require(len(dict(pairs)) == len(pairs), "duplicate operator field")
        return dict(pairs)

    folder = Path.home()
    try:
        for component in (".local", "share", "heman-production", "selected-heman-skills-reviews"):
            folder /= component
            info = folder.lstat()
            require(stat.S_ISDIR(info.st_mode) and info.st_uid == os.getuid()
                    and not info.st_mode & 0o022, "unsafe operator directory")
        require(folder.resolve() == folder, "unexpected operator path")
        fd = os.open(folder / ("verified-" + oid(head)), os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK)
        with os.fdopen(fd, "rb") as stream:
            info = os.fstat(fd)
            require(stat.S_ISREG(info.st_mode) and info.st_uid == os.getuid()
                    and info.st_nlink == 1 and not info.st_mode & 0o077, "unsafe operator record")
            data = stream.read(4097)
        require(len(data) <= 4096, "oversized operator record")
        return json.loads(data, object_pairs_hook=unique)
    except (OSError, json.JSONDecodeError) as exc:
        raise Halt("missing or invalid selected operator record") from exc


def selected_reviewer(pr, base, sha, head, tree, reviews, rows):
    actor = pr["merged_by"]
    require(actor.get("id") == 369138438 and actor["type"] == "Bot"
            and actor["login"] == "heman-production-merge-4483675[bot]"
            and pr["user"]["id"] == 4483675 and pr["auto_merge"] is None
            and pr["base"]["sha"] == base
            and all(pr[side]["repo"]["id"] == 1466995471
                    and pr[side]["repo"]["full_name"] == REPO for side in ("base", "head")),
            "unexpected selected merger or repository")
    record = selected_record(head)
    require(isinstance(record, dict) and record.get("mode") in ("docs", "confirmed")
            and record.get("merge") == sha and isinstance(record.get("job"), dict)
            and type(record.get("review")) is int and type(record.get("check")) is int
            and isinstance(record.get("session"), str) and isinstance(record.get("reviewer"), str)
            and re.fullmatch("[a-f0-9]{32}", record["session"])
            and re.fullmatch(r"[A-Za-z0-9_/-]{2,96}", record["reviewer"]),
            "invalid selected docs record")
    job = record["job"]
    reviewer = 369138152
    expected = dict(repo=REPO, repo_id=1466995471, number=pr["number"],
                    branch=pr["head"]["ref"], base=base, head=head, tree=tree,
                    app_id=6219893, reviewer_id=reviewer)
    require(all(type(job.get(k)) is type(v) and job[k] == v for k, v in expected.items())
            and job.get("checks") == ["tests", "security", "secret-scan"],
            "selected job mismatch")
    gates = [row for row in rows if row["name"] == "heman-production-gate"]
    require(len(gates) == 1 and gates[0]["app"]["id"] == job["app_id"]
            and gates[0]["id"] == record["check"], "missing selected gate")
    label = confirmed_skill.LABEL if record["mode"] == "confirmed" else "low-risk docs"
    require(len(reviews) == 1 and reviews[0]["id"] == record["review"]
            and reviews[0]["body"].splitlines()[:1] ==
            [f"Independent review by {record['reviewer']} for {label}."],
            "selected review mismatch")
    return reviewer, record["mode"]


def automatic(pr, base, sha, head, tree, reviews, rows):
    if "HEMAN_OPERATOR_RECEIPTS" not in os.environ and pr["merged_by"].get("id") == 369138438:
        reviewer, mode = selected_reviewer(pr, base, sha, head, tree, reviews, rows)
    else:
        mode = "docs"
        reviewer = receipt_reviewer(pr, base, sha, head, tree)
    if pr["auto_merge"] is not None:
        require(pr["auto_merge"]["merge_method"] == "squash", "expected squash")
    require(any(r["state"] == "APPROVED" and r["commit_id"] == head
                and r["user"]["id"] == reviewer and f"Heman-Base: {base}" in r["body"].splitlines()
                for r in reviews), "missing independent review")
    require(git("rev-list", "-1", "--parents", sha) == f"{sha} {base}", "expected single parent")
    changes = git("diff", "--no-renames", "--name-status", base, sha, "--").splitlines()
    if mode == "confirmed":
        require(len(changes) == 2 and all(re.fullmatch(
            r"M\tskills/situational/[a-z-]+/(?:README|SKILL)\.md", row) for row in changes),
            "unexpected confirmed paths")
    else:
        require(mode == "docs" and changes and set(changes) <= DOCS, "human merge required")
    blobs = {}
    for row in changes:
        for rev in (base, sha):
            require(git("ls-tree", rev, "--", row[2:]).startswith("100644 blob "),
                    "expected ordinary documentation")
            if mode == "confirmed":
                spec = rev + ":" + row[2:]
                require(int(git("cat-file", "-s", spec)) <= 65536, "oversized guide")
                blobs.setdefault(row[2:], []).append(engine.git("show", spec).decode())
    if mode == "confirmed":
        confirmed_skill.validate(blobs)


def review(sha, base):
    prs = api(f"commits/{sha}/pulls?per_page=100")
    matches = [p for p in prs if p["merge_commit_sha"] == sha and p["base"]["ref"] == "main"]
    require(len(prs) < 100 and len(matches) == 1, "missing unique merged PR")
    number = matches[0]["number"]
    require(type(number) is int and number > 0, "invalid PR number")
    pr = api(f"pulls/{number}")
    head = oid(pr["head"]["sha"])
    submission = api("commits/" + head)
    tree = oid(submission["commit"]["tree"]["sha"])
    require(pr["merged"] is True and pr["number"] == number and pr["merge_commit_sha"] == sha
            and pr["base"]["ref"] == "main" and pr["base"]["repo"]["full_name"] == REPO
            and submission["sha"] == head and git("rev-parse", sha + "^{tree}") == tree,
            "merge or reviewed tree mismatch")
    reviews = api(f"pulls/{number}/reviews?per_page=100")
    require(isinstance(reviews, list) and len(reviews) < 100
            and not any(r["state"] == "CHANGES_REQUESTED" for r in reviews), "review veto")
    checks = api(f"commits/{head}/check-runs?per_page=100")
    rows = checks["check_runs"]
    require(len(rows) == checks["total_count"] < 100
            and REQUIRED <= {r["name"] for r in rows if r["app"]["slug"] == "github-actions"}
            and all(r["head_sha"] == head and r["conclusion"] == "success" for r in rows),
            "CI pending, missing or failed")
    status = api(f"commits/{head}/status?per_page=100")
    require(type(status["total_count"]) is int and (status["total_count"] == 0
            or (status["total_count"] > 0 and status["state"] == "success")), "commit status failed")
    # This is owner-account sign-off. GitHub cannot prove an interactive click.
    actor = pr["merged_by"]
    if pr["auto_merge"] is not None or actor["login"] != "hadhwaryu" or actor["type"] != "User":
        automatic(pr, base, sha, head, tree, reviews, rows)
    return number


def save(path, data):
    with tempfile.NamedTemporaryFile(dir=path.parent, mode="w", delete=False) as stream:
        json.dump(data, stream)
    os.replace(stream.name, path)


def recover(home, pending, old, previous, current):
    """An interrupted final write must never turn into a silent no-op."""
    if not pending.exists():
        return
    source = home / ".agents/skill-sources"
    require(not (source / ".activation-lock").exists(), "inspect interrupted activation lock")
    record = json.loads(pending.read_bytes())
    if record["previous"] == previous:
        # No switch or verified rollback. Re-evaluate normally.
        pending.unlink()
        return
    require(record["active"] == previous and record["version"] == current,
            "pending activation does not match installed release")
    active = source / "heman-skills-active"
    cwd = Path.cwd()
    with tempfile.TemporaryDirectory(dir=home / ".agents") as temp:
        os.chdir(temp)
        try:
            fetch()
            require(git("rev-parse", previous + "^{tree}") == record["tree"], "pending tree changed")
            files = engine.manifest(previous)
            snapshot = active.readlink()
            require(snapshot == old, "active release moved")
            engine.verify(snapshot, files, expected_version=current, allow_rebuild=True)
            engine.check_links(home, active, files)
            require(active.readlink() == snapshot, "active release moved")
        finally:
            os.chdir(cwd)
    save(home / ".agents/heman-last-activation.json", record)
    pending.unlink()


def catalog(files):
    roots = {}
    for path in files:
        if path == Path(CORE) or (len(path.parts) == 4 and path.parts[0] == "skills"
                                  and path.parts[1] in ("extras", "human", "situational")
                                  and path.name == "SKILL.md"):
            name = path.parent.name
            require(re.fullmatch("[a-z0-9]+(?:-[a-z0-9]+)*", name) and name not in roots,
                    "ambiguous skill catalog")
            roots[name] = path.parent
    require("heman-dev" in roots, "missing core")
    return roots


def skill_version(files, folder):
    blob = files[folder / "SKILL.md"][0]
    require(int(git("cat-file", "-s", blob)) <= 1024 * 1024, "oversized skill")
    text = engine.git("cat-file", "blob", blob).decode()
    if folder.name == "heman-dev":
        return read_version(text)
    header, end, _ = text.partition("\n---\n")
    require(end and header.startswith("---\n")
            and re.findall(r"^name: (.*)$", header, re.M) == [folder.name], "invalid skill name")
    if not release_fields(header):
        return None
    return read_version(text, folder.name)


def changed_versions(previous, sha):
    before, after = engine.manifest(previous), engine.manifest(sha)
    roots = catalog(before)
    require(roots == catalog(after), "catalog change requires operator inspection")
    changed = {path for path in before.keys() | after.keys() if before.get(path) != after.get(path)}
    versions = {}
    for name, folder in roots.items():
        if any(path.is_relative_to(folder) for path in changed):
            old = skill_version(before, folder)
            new = skill_version(after, folder)
            require(new and tuple(map(int, new.split("."))) > tuple(map(int, (old or "0.0.0").split("."))),
                    "changed skill requires a newer version")
            versions[name] = new
    return versions


def run(home):
    source = home / ".agents/skill-sources"
    old = (source / "heman-skills-active").readlink()
    match = re.fullmatch("heman-skills-([0-9a-f]{40})(?:-[0-9a-f]{32})?", old.name)
    require(match and old.parent == source and old.is_dir() and old.resolve() == old,
            "unknown active snapshot")
    previous = match[1]
    current = read_version((old / CORE).read_text())
    pending = home / ".agents/heman-pending-activation.json"
    recover(home, pending, old, previous, current)
    sha, tree = main_tip()
    record = dict(active=previous, main=sha, version=current)
    if sha == previous:
        return record
    # Reuse a negative result only for the same installed revision and live
    # GitHub commit/tree. This shortcut can never authorize a switch.
    try:
        last = json.loads(Path(__file__).with_name("status.json").read_bytes())
    except (OSError, ValueError):
        last = {}
    if isinstance(last, dict):
        last.pop("checked", None)
        if last == dict(record, unchanged_tree=tree):
            return last
    content = api(f"contents/{CORE}?ref={sha}")
    require(content["encoding"] == "base64" and len(content["content"]) <= 524288, "invalid core")
    candidate = read_version(base64.b64decode(content["content"].replace("\n", ""), validate=True).decode())
    require(tuple(map(int, candidate.split("."))) >= tuple(map(int, current.split("."))),
            "version rollback")

    def last_check():
        require(main_tip() == (sha, tree), "main moved")

    cwd = Path.cwd()
    with tempfile.TemporaryDirectory(dir=home / ".agents") as temp:
        os.chdir(temp)
        try:
            fetch()
            engine.confirm(sha, tree)
            chain = git("rev-list", "--first-parent", sha).splitlines()
            require(previous in chain and chain.index(previous) <= 100, "unrelated or long history")
            versions = changed_versions(previous, sha)
            if not versions:
                return dict(record, unchanged_tree=tree)
            prs = [review(chain[i], chain[i+1]) for i in reversed(range(chain.index(previous)))]
            require(read_version(engine.git("show", sha + ":" + CORE).decode()) == candidate, "version mismatch")
            record.update(previous=previous, active=sha, version=candidate, prs=prs, tree=tree,
                          skill_versions=versions)
            save(pending, record)
            engine.activate(home, old, sha, tree, expected_version=candidate, last_check=last_check)
        finally:
            os.chdir(cwd)
    save(home / ".agents/heman-last-activation.json", record)
    pending.unlink()
    return record


def poll(home, status):
    try:
        result = run(home)
    except Exception as exc:
        reason = str(exc) if isinstance(exc, Halt) else type(exc).__name__
        result = dict(error=reason)
        try:
            prior = json.loads(status.read_bytes())
        except (OSError, ValueError):
            prior = {}
        if not isinstance(prior, dict) or prior.get("error") != reason:
            try:
                subprocess.run(["/usr/bin/osascript", "-e",
                                'display notification "Check watcher status.json" '
                                'with title "Heman Dev activation paused"'],
                               timeout=10, capture_output=True)
            except (OSError, subprocess.SubprocessError):
                pass
    save(status, dict(result, checked=int(time.time())))
    return int("error" in result)


if __name__ == "__main__":
    os.umask(0o077)
    for name in list(os.environ):
        if name.startswith("GIT_"):
            del os.environ[name]
    os.environ.update(GIT_CONFIG_NOSYSTEM="1", GIT_CONFIG_GLOBAL="/dev/null",
                      GIT_TERMINAL_PROMPT="0", GH_PROMPT_DISABLED="1", GH_NO_UPDATE_NOTIFIER="1")
    sys.exit(poll(Path.home(), Path(__file__).resolve().with_name("status.json")))
