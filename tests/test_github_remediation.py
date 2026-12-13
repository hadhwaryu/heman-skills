import subprocess

import pytest

from automation.github_remediation import preflight_fix
from automation.review_loop import Submission


@pytest.fixture
def repo(tmp_path):
    def git(*args):
        return subprocess.run(
            ["git", "-C", str(tmp_path), *args], text=True,
            capture_output=True, check=True, timeout=10,
        ).stdout.strip()

    git("init", "-b", "main")
    git("config", "user.name", "Pilot")
    git("config", "user.email", "pilot@example.invalid")
    (tmp_path / "README.md").write_text("base\n")
    (tmp_path / "policy.yml").write_text("base\n")
    git("add", ".")
    git("commit", "-m", "base")
    base = git("rev-parse", "HEAD")
    git("switch", "-c", "fix/pilot")
    (tmp_path / "README.md").write_text("broken\n")
    git("commit", "-am", "broken")
    head = git("rev-parse", "HEAD")
    return tmp_path, git, Submission("pilot/scratch", 1, head, base, 1)


def test_accepts_only_a_single_ordinary_document_commit(repo):
    path, git, submission = repo
    (path / "README.md").write_text("fixed\n")
    git("commit", "-am", "fix")
    fix = git("rev-parse", "HEAD")
    preflight_fix(path, submission, fix)
    (path / "README.md").write_text("another fix\n")
    git("commit", "-am", "second")
    with pytest.raises(ValueError):
        preflight_fix(path, submission, git("rev-parse", "HEAD"))


def test_rejects_sensitive_paths_and_symlinks(repo):
    path, git, submission = repo
    (path / "policy.yml").write_text("new\n")
    git("commit", "-am", "policy")
    with pytest.raises(ValueError):
        preflight_fix(path, submission, git("rev-parse", "HEAD"))
    git("reset", "--hard", submission.head)
    (path / "README.md").unlink()
    (path / "README.md").symlink_to("policy.yml")
    git("commit", "-am", "symlink")
    with pytest.raises(ValueError):
        preflight_fix(path, submission, git("rev-parse", "HEAD"))


def test_push_lease_binds_the_single_branch_and_stale_submission_blocks(repo):
    from automation.github_remediation import publish_fix

    path, git, submission = repo
    (path / "README.md").write_text("fixed\n")
    git("commit", "-am", "fix")
    fix = git("rev-parse", "HEAD")
    calls = []
    with pytest.raises(ValueError, match="changed"):
        publish_fix(path, "fix/pilot", submission, fix, lambda: None, lambda _: True,
                    run_git=lambda *args: calls.append(args))
    assert calls == []
    publish_fix(path, "fix/pilot", submission, fix, lambda: submission, lambda _: True,
                run_git=lambda *args: calls.append(args), pause=lambda _: None)
    assert calls == [(
        path, "push", "--porcelain", "--no-follow-tags", "--recurse-submodules=no",
        f"--force-with-lease=refs/heads/fix/pilot:{submission.head}",
        "--", "https://github.com/pilot/scratch.git", f"{fix}:refs/heads/fix/pilot",
    )]


def test_live_pr_diff_must_also_be_low_risk(repo):
    from automation.github_remediation import low_risk_submission

    _, _, submission = repo

    class Provider:
        branch = "fix/pilot"
        pull_endpoint = "repos/pilot/scratch/pulls/1"
        repo_endpoint = "repos/pilot/scratch"
        path = "README.md"
        default = "main"

        def current_submission(self):
            return submission

        def api(self, endpoint, pages=False):
            if endpoint == self.pull_endpoint:
                return {"head": {"repo": {"default_branch": self.default}}, "changed_files": 1}
            if pages:
                return [[{"filename": self.path, "status": "modified"}]]
            if "/git/commits/" in endpoint:
                return {"tree": {"sha": submission.head}}
            return {"tree": [{"type": "blob", "mode": "100644", "path": self.path}]}

    provider = Provider()
    assert low_risk_submission(provider, submission)
    provider.default = provider.branch
    assert not low_risk_submission(provider, submission)
    provider.default = "main"
    provider.path = "policy.yml"
    assert not low_risk_submission(provider, submission)


def test_shared_actions_bot_is_restricted_to_explicit_disposable_pilot():
    from automation.github_review import ACTIONS_BOT_ID, DISPOSABLE_PILOT, GitHubReview

    def provider(repository, opt_in):
        return GitHubReview(repository, 1, "main", "fix/pilot", {ACTIONS_BOT_ID}, "ci.yml",
                            pilot_actions_reviewer=opt_in)

    with pytest.raises(ValueError, match="restricted"):
        provider(DISPOSABLE_PILOT, False)
    with pytest.raises(ValueError, match="restricted"):
        provider("owner/production", True)
    assert provider(DISPOSABLE_PILOT, True).reviewers == {ACTIONS_BOT_ID}
