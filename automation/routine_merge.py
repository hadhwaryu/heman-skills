"""Additional merge eligibility from a trusted operator's exact content review."""
import base64
import hashlib
import re


# Path checks can veto a review. They cannot determine the purpose of code.
SENSITIVE = re.compile(
    r"auth|login|session|access|permission|approval|policy|roles?|credential|password|"
    r"secret|token|crypto|encrypt|signing|privatekey|security|payment|billing|checkout|"
    r"stripe|paypal|api.?key|middleware|/(?:ci|db|iam|acl|ops|sql)[/._-]|"
    r"bank|wallet|trade|trading|order|broker|execution|migration|schema|database|"
    r"deploy|infra|terraform|docker|kubernetes|config|settings|pipeline|webhook|"
    r"dependenc|lockfile|manifest|merge.gate|risk.class|guard|conftest|setup[.]py",
    re.IGNORECASE,
)
SOURCE = re.compile(r"(?:src|app|lib|tests|Sources|Tests)/.+[.](?:py|js|jsx|ts|tsx|swift|rs|go|css|html|java|kt)")
SHA = re.compile("[0-9a-f]{40}")


def routine_path(name):
    if not isinstance(name, str) or not 0 < len(name) <= 512:
        return False
    if re.fullmatch(r"[.]cursor/plans/archive/[a-z0-9-]+[.]md", name):
        return True
    if not all(re.fullmatch(r"[A-Za-z0-9_][A-Za-z0-9_.-]*", part) for part in name.split("/")):
        return False
    if name in {"README.md", "CONTRIBUTING.md", "CHANGELOG.md"}:
        return True
    if re.fullmatch(r"skills/(?:[a-z0-9-]+/){1,2}README[.]md", name):
        return True
    if SENSITIVE.search(name):
        return False
    return bool(SOURCE.fullmatch(name) or re.fullmatch(r"docs/.+[.](?:md|svg|png|jpg|webp)", name))


CORE = "skills/heman-dev/SKILL.md"
PINS = "tests/test_v3_workflow.py"
PATCH_DOCS = {"README.md", "CHANGELOG.md", "skills/heman-dev/README.md"}


def patch_scope(repository, pull, files):
    if repository != "hadhwaryu/heman-skills" or pull["base"]["ref"] != "main":
        return False
    if files.get(CORE) != "modified" or files.get(PINS) != "modified":
        return False
    for name, status in files.items():
        if name in PATCH_DOCS | {CORE, PINS}:
            if status != "modified":
                return False
        elif status != "added" or not re.fullmatch(r"[.]cursor/plans/archive/[a-z0-9-]+[.]md", name):
            return False
    return True


def read_blob(api, endpoint, sha):
    if not SHA.fullmatch(sha):
        raise ValueError("invalid blob id")
    blob = api(f"{endpoint}/git/blobs/{sha}")
    text = blob["content"]
    if (blob["sha"] != sha or blob["encoding"] != "base64"
            or not isinstance(text, str) or len(text) > 131072):
        raise ValueError("invalid release blob")
    raw = base64.b64decode(text.replace("\n", ""), validate=True)
    # Match Git's object format for the 40-hex identifiers accepted by this gate.
    header = f"blob {len(raw)}\0".encode("ascii")
    if hashlib.sha1(header + raw, usedforsecurity=False).hexdigest() != sha:
        raise ValueError("release blob content mismatch")
    return raw.decode("utf-8")


def patch_matches(api, endpoint, trees, files, version):
    """Compare complete blobs. A partial PR patch cannot establish eligibility."""
    old, new = trees
    changed = {path for path in old.keys() | new.keys() if old.get(path) != new.get(path)}
    if changed != {item["filename"] for item in files}:
        return False
    before = read_blob(api, endpoint, old[CORE][1])
    matches = re.findall(r'^  version: "([0-9]{1,6}[.][0-9]{1,6}[.][0-9]{1,6})"$', before, re.M)
    if len(matches) != 1:
        return False
    previous = matches[0]
    major, minor, patch = map(int, previous.split("."))
    if version != f"{major}.{minor}.{patch + 1}":
        return False
    for path, lines in (
        (CORE, [f'  version: "{previous}"', f"# Heman Dev {previous}"]),
        (PINS, [f"""    assert '  version: "{previous}"' in text.splitlines()""",
                f'    assert "# Heman Dev {previous}" in text.splitlines()']),
    ):
        expected = before if path == CORE else read_blob(api, endpoint, old[path][1])
        for line in lines:
            if expected.split("\n").count(line) != 1:
                return False
            expected = re.sub("^" + re.escape(line) + "$", line.replace(previous, version), expected, flags=re.M)
        if read_blob(api, endpoint, new[path][1]) != expected:
            return False
    return True


def attested(repository, pull, files, review, reviewers, *, api=None):
    """The trusted policy/grant is external to the PR. Never accept a PR-supplied review."""
    if not isinstance(review, dict) or review.get("routine_only") is not True:
        return False
    reviewer = review.get("reviewer_id")
    if (type(reviewer) is not int or reviewer not in reviewers or reviewer == pull["user"]["id"]
            or review.get("repository") != repository
            or type(review.get("number")) is not int or review["number"] != pull["number"]
            or review.get("base_ref") != pull["base"]["ref"]
            or any(not SHA.fullmatch(pull[side]["sha"])
                   or review.get(side + "_sha") != pull[side]["sha"] for side in ("base", "head"))
            or not isinstance(files, list) or not 0 < len(files) <= 100
            or len(files) != pull["changed_files"]):
        return False
    release = "heman_patch" in review
    actual = {}
    for item in files:
        name = item["filename"]
        if (not (routine_path(name) or (release and name == CORE)) or name in actual or "previous_filename" in item
                or item["status"] not in ("added", "modified")):
            return False
        actual[name] = item["status"]
    if actual != review.get("files"):
        return False
    if release and (not isinstance(review["heman_patch"], str) or not patch_scope(repository, pull, actual)):
        return False
    if api is None:
        return not release
    return verified_trees(api, f"repos/{repository}", review["base_sha"], review["head_sha"],
                          files, review.get("heman_patch"))


def verified_trees(api, endpoint, base, head, files, version=None):
    """Require an up-to-date diff of ordinary, non-executable files."""
    comparison = api(f"{endpoint}/compare/{base}...{head}")
    if comparison["merge_base_commit"]["sha"] != base:
        return False
    trees = []
    for sha in (base, head):
        commit = api(f"{endpoint}/git/commits/{sha}")
        tree = commit["tree"]["sha"]
        if not SHA.fullmatch(tree):
            return False
        result = api(f"{endpoint}/git/trees/{tree}?recursive=1")
        if result.get("truncated") is not False or not isinstance(result["tree"], list):
            return False
        entries = {item["path"]: item for item in result["tree"]}
        if version is not None:
            if (commit["sha"] != sha or result["sha"] != tree
                    or len(entries) != len(result["tree"])
                    or any(not SHA.fullmatch(row["sha"]) for row in entries.values())):
                return False
            trees.append({name: (row["mode"], row["sha"]) for name, row in entries.items()
                          if row["type"] != "tree"})
        for item in files:
            name = item["filename"]
            if sha == base and item["status"] == "added":
                if name in entries:
                    return False
            elif (name not in entries or entries[name]["type"] != "blob"
                  or entries[name]["mode"] != "100644"):
                return False
    if version is not None:
        return patch_matches(api, endpoint, trees, files, version)
    return True


def reviewed_base(body, sha):
    return isinstance(body, str) and [
        line for line in body.splitlines() if line.startswith("Heman-Base:")
    ] == [f"Heman-Base: {sha}"]
