"""Read-only GitHub native auto-merge policy for Heman production delivery."""
import json
import subprocess

PRODUCTION = frozenset("hadhwaryu/" + name for name in (
    "engineering-portfolio", "claimiq", "streamops-ai", "whisperpace", "hisaab-ai",
))
AUDIT_ONLY = "hadhwaryu/heman-skills"


def _get(repository, suffix="", *options):
    try:
        result = subprocess.run(
            ["gh", "api", "--hostname", "github.com", f"repos/{repository}{suffix}", *options],
            capture_output=True, timeout=30, check=True,
        )
        if len(result.stdout) > 8 * 1024 * 1024:
            raise ValueError("oversized evidence")
        return json.loads(result.stdout)
    except (OSError, subprocess.SubprocessError, ValueError, RecursionError):
        raise ValueError(f"{repository} native auto-merge evidence unavailable") from None


def _enabled(repository):
    data = _get(repository)
    if (not isinstance(data, dict) or data.get("full_name") != repository
            or (repository == "hadhwaryu/whisperpace" and data.get("id") != 1491977027)
            or type(data.get("allow_auto_merge")) is not bool):
        raise ValueError(f"{repository} invalid auto-merge settings")
    return data["allow_auto_merge"]


def require_disabled(repository):
    if repository == "hadhwaryu/heman-whisper":
        raise ValueError("retired repository name, update origin to hadhwaryu/whisperpace")
    if repository not in PRODUCTION:
        return
    if _enabled(repository):
        raise ValueError(f"{repository} native auto-merge enabled")
    rules = _get(repository, "/rules/branches/main")
    if not isinstance(rules, list) or not all(
        isinstance(rule, dict) and isinstance(rule.get("type"), str) and rule["type"] for rule in rules
    ):
        raise ValueError(f"{repository} invalid main rules")
    if any(rule["type"] == "merge_queue" for rule in rules):
        raise ValueError(f"{repository} main merge queue requires human review")

    # Disabling the repository setting leaves previously queued requests intact.
    pages = _get(repository, "/pulls?state=open&base=main&per_page=100", "--paginate", "--slurp")
    if not isinstance(pages, list) or not pages or not all(isinstance(page, list) for page in pages):
        raise ValueError(f"{repository} invalid PR listing")
    for page in pages:
        for pr in page:
            if (not isinstance(pr, dict) or type(pr.get("number")) is not int
                    or pr["number"] < 1 or "auto_merge" not in pr):
                raise ValueError(f"{repository} invalid PR evidence")
            if pr["auto_merge"] is not None:
                raise ValueError(f"{repository}#{pr['number']} native auto-merge queued")


def audit():
    failed = False
    for repository in sorted(PRODUCTION | {AUDIT_ONLY}):
        try:
            if repository == AUDIT_ONLY:
                print(repository, "audit only, allow_auto_merge =", _enabled(repository))
            else:
                require_disabled(repository)
                print(repository, "native auto-merge disabled, main clear")
        except ValueError as error:
            print(error)
            failed = True
    return int(failed)


if __name__ == "__main__":
    raise SystemExit(audit())
