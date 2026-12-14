"""Read-only GitHub repository configuration and pull request inventory."""

import argparse
import json
import re
import subprocess
from urllib.parse import quote

OWNER = r"[A-Za-z0-9](?:[A-Za-z0-9-]{0,37}[A-Za-z0-9])?"
REPO = rf"{OWNER}/[A-Za-z0-9_.-]{{1,100}}"
PAGE_SIZE = 100
MAX_PAGES = 10
MAX_REPOSITORIES = 100
SETTINGS = ("allow_auto_merge", "allow_squash_merge", "delete_branch_on_merge")


class Unavailable(Exception):
    """GitHub did not provide usable evidence."""


def github_get(endpoint):
    try:
        result = subprocess.run(
            ["gh", "api", "--hostname", "github.com", "--method", "GET", endpoint],
            capture_output=True, timeout=20, check=True,
        )
        return json.loads(result.stdout)
    except (OSError, subprocess.SubprocessError, ValueError) as exc:
        raise Unavailable from exc


def get(request, endpoint, kind):
    try:
        result = request(endpoint)
    except Unavailable:
        return None
    return result if isinstance(result, kind) else None


def _boolean(value):
    return value if isinstance(value, bool) else None


def branch_rules(request, endpoint):
    rules = []
    for page in range(1, MAX_PAGES + 1):
        batch = get(request, f"{endpoint}?per_page={PAGE_SIZE}&page={page}", list)
        if batch is None or len(batch) > PAGE_SIZE:
            return None
        if any(not isinstance(rule, dict) or not isinstance(rule.get("type"), str)
               for rule in batch):
            return None
        rules.extend(batch)
        if len(batch) < PAGE_SIZE:
            return rules
    return None


def repository_configuration(repository, request, *, plan=False):
    base = f"repos/{repository}"
    metadata = get(request, base, dict) or {}
    branch_name = metadata.get("default_branch")
    branch = {}
    classic = None
    rules = None
    if isinstance(branch_name, str) and 0 < len(branch_name) <= 255:
        encoded_branch = quote(branch_name, safe="")
        branch = get(request, f"{base}/branches/{encoded_branch}", dict) or {}
        classic = get(request, f"{base}/branches/{encoded_branch}/protection", dict)
        rules = branch_rules(request, f"{base}/rules/branches/{encoded_branch}")
    else:
        branch_name = None
    permissions = metadata.get("permissions")
    admin = _boolean(permissions.get("admin")) if isinstance(permissions, dict) else None
    protected = _boolean(branch.get("protected"))
    settings = {key: _boolean(metadata.get(key)) for key in SETTINGS}
    available = protected is not None and rules is not None
    result = {
        "repository": repository,
        "available": available,
        "default_branch": branch_name,
        "default_branch_protected": protected,
        "visibility": metadata.get("visibility"),
        "administrator": admin,
        "archived": _boolean(metadata.get("archived")),
        "settings": settings,
        "classic_protection": classic,
        "active_rule_types": sorted({
            rule["type"] for rule in rules
        }) if rules is not None else None,
        "active_rules": rules,
    }
    if plan:
        proposals = {}
        if available and protected and admin and result["archived"] is False:
            proposals = {
                key: True for key in ("allow_auto_merge", "allow_squash_merge")
                if settings[key] is False
            }
        result["dry_run"] = {
            "requires_administrator_review": True,
            "proposed_settings": proposals,
            "verification_required": [
                "Verify required checks and their trusted sources.",
                "Verify independent review and dismissal of stale approvals.",
                "Verify ruleset scope, bypass actors and force-push protection.",
                "Pilot the exact configuration in a disposable repository.",
            ],
        }
    return result


def pull_requests(repository, request):
    rows = []
    complete = False
    for page in range(1, MAX_PAGES + 1):
        endpoint = f"repos/{repository}/pulls?state=open&per_page={PAGE_SIZE}&page={page}"
        batch = get(request, endpoint, list)
        if batch is None or len(batch) > PAGE_SIZE:
            break
        for item in batch:
            if not isinstance(item, dict):
                return _pull_report(repository, rows, False)
            number = item.get("number")
            if type(number) is not int or number < 1:
                return _pull_report(repository, rows, False)
            head = item.get("head")
            rows.append({
                "number": number,
                "url": f"https://github.com/{repository}/pull/{number}",
                "title": item.get("title"),
                "draft": _boolean(item.get("draft")),
                "updated_at": item.get("updated_at"),
                "head_sha": head.get("sha") if isinstance(head, dict) else None,
            })
        if len(batch) < PAGE_SIZE:
            complete = True
            break
    return _pull_report(repository, rows, complete)


def _pull_report(repository, rows, complete):
    return {"repository": repository, "complete": complete, "pull_requests": rows}


def _repository(value):
    if not re.fullmatch(REPO, value) or value.rsplit("/", 1)[-1] in {".", ".."}:
        raise argparse.ArgumentTypeError("expected a GitHub OWNER/REPO")
    return value


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("operation", choices=["audit", "plan", "dashboard"])
    parser.add_argument("repositories", type=_repository, nargs="+", metavar="OWNER/REPO")
    args = parser.parse_args(argv)
    repositories = dict.fromkeys(repository.lower() for repository in args.repositories)
    if len(repositories) > MAX_REPOSITORIES:
        parser.error(f"at most {MAX_REPOSITORIES} repositories are supported")
    if args.operation == "dashboard":
        reports = [pull_requests(repository, github_get) for repository in repositories]
        complete = all(report["complete"] for report in reports)
    else:
        reports = [
            repository_configuration(repository, github_get, plan=args.operation == "plan")
            for repository in repositories
        ]
        complete = all(report["available"] for report in reports)
    print(json.dumps(reports, indent=2))
    return 0 if complete else 1


if __name__ == "__main__":
    raise SystemExit(main())
