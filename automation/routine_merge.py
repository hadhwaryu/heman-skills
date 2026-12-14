"""Additional merge eligibility from a trusted operator's exact content review."""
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


def attested(repository, pull, files, review, reviewers):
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
    actual = {}
    for item in files:
        name = item["filename"]
        if (not routine_path(name) or name in actual or "previous_filename" in item
                or item["status"] not in ("added", "modified")):
            return False
        actual[name] = item["status"]
    return actual == review.get("files")


def verified_trees(api, endpoint, base, head, files):
    """Require an up-to-date diff of ordinary, non-executable files."""
    comparison = api(f"{endpoint}/compare/{base}...{head}")
    if comparison["merge_base_commit"]["sha"] != base:
        return False
    for sha in (base, head):
        tree = api(f"{endpoint}/git/commits/{sha}")["tree"]["sha"]
        if not SHA.fullmatch(tree):
            return False
        result = api(f"{endpoint}/git/trees/{tree}?recursive=1")
        if result.get("truncated") is not False or not isinstance(result["tree"], list):
            return False
        entries = {item["path"]: item for item in result["tree"]}
        for item in files:
            name = item["filename"]
            if sha == base and item["status"] == "added":
                if name in entries:
                    return False
            elif (name not in entries or entries[name]["type"] != "blob"
                  or entries[name]["mode"] != "100644"):
                return False
    return True


def reviewed_base(body, sha):
    return isinstance(body, str) and [
        line for line in body.splitlines() if line.startswith("Heman-Base:")
    ] == [f"Heman-Base: {sha}"]
