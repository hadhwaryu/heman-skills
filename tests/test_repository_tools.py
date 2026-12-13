import json
from pathlib import Path
import subprocess
import sys

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "automation"))
import repository_tools as tools


def test_audit_reports_missing_data_and_dry_run_never_claims_eligibility():
    def request(endpoint):
        if endpoint == "repos/one/project":
            return {
                "default_branch": "release/next", "allow_auto_merge": False, "archived": False,
                "allow_squash_merge": True, "delete_branch_on_merge": False,
                "permissions": {"admin": True},
            }
        if endpoint == "repos/one/project/branches/release%2Fnext":
            return {"protected": True}
        if endpoint == "repos/one/project/rules/branches/release%2Fnext?per_page=100&page=1":
            return [{"type": "required_status_checks"}]
        raise tools.Unavailable

    result = tools.repository_configuration("one/project", request, plan=True)
    assert result["default_branch"] == "release/next"
    assert result["default_branch_protected"] is True
    assert result["classic_protection"] is None
    assert result["active_rule_types"] == ["required_status_checks"]
    assert result["dry_run"]["proposed_settings"] == {"allow_auto_merge": True}
    assert result["dry_run"]["requires_administrator_review"] is True
    assert "merge_eligible" not in result


def test_unknown_configuration_produces_no_proposed_settings():
    def request(endpoint):
        if endpoint == "repos/one/project":
            return {"default_branch": "main", "allow_auto_merge": False}
        raise tools.Unavailable

    result = tools.repository_configuration("one/project", request, plan=True)
    assert result["default_branch_protected"] is None
    assert result["dry_run"]["proposed_settings"] == {}


def test_dashboard_pages_and_marks_failed_repositories_incomplete():
    rows = [{"number": n, "title": "test", "draft": False} for n in range(1, 101)]
    def request(endpoint):
        if endpoint == "repos/one/project/pulls?state=open&per_page=100&page=1":
            return rows
        if endpoint == "repos/one/project/pulls?state=open&per_page=100&page=2":
            return [{"number": 101, "title": "<img>", "draft": True}]
        raise tools.Unavailable

    report = tools.pull_requests("one/project", request)
    assert report["complete"]
    assert len(report["pull_requests"]) == 101
    assert report["pull_requests"][-1]["url"] == "https://github.com/one/project/pull/101"
    assert report["pull_requests"][-1]["title"] == "<img>"
    assert not tools.pull_requests("two/project", request)["complete"]


@pytest.mark.parametrize("name", ["../name", "one/../../two", "-R/project", "one/.", "one/x?state=all"])
def test_rejects_invalid_repository_names(name):
    with pytest.raises(SystemExit) as exc:
        tools.main(["dashboard", name])
    assert exc.value.code == 2


def test_cli_uses_only_get_and_does_not_echo_provider_errors(monkeypatch, capsys):
    calls = []

    def run(args, **kwargs):
        calls.append((args, kwargs))
        if args[-1] == "repos/one/project":
            return subprocess.CompletedProcess(args, 0, '{"default_branch":"main"}', "")
        return subprocess.CompletedProcess(args, 1, "", "private failure details")

    monkeypatch.setattr(tools.subprocess, "run", run)
    assert tools.main(["plan", "one/project"]) == 1
    out = capsys.readouterr().out
    assert "private failure details" not in out
    assert json.loads(out)[0]["available"] is False
    assert all(args[:5] == ["gh", "api", "--hostname", "github.com", "--method"] and
               args[5] == "GET" and opts["timeout"] > 0 for args, opts in calls)


def test_rules_truncation_is_not_reported_as_complete(monkeypatch):
    monkeypatch.setattr(tools, "MAX_PAGES", 2)

    def request(endpoint):
        if endpoint == "repos/one/project":
            return {"default_branch": "main", "archived": False,
                    "permissions": {"admin": True}, "allow_auto_merge": False}
        if endpoint == "repos/one/project/branches/main":
            return {"protected": True}
        if "/rules/branches/main?" in endpoint:
            return [{"type": "required_status_checks"}] * 100
        raise tools.Unavailable

    report = tools.repository_configuration("one/project", request, plan=True)
    assert report["available"] is False
    assert report["active_rules"] is None
    assert report["dry_run"]["proposed_settings"] == {}
