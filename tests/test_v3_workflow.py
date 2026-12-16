from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CORE = ROOT / "skills/heman-dev"


def test_portable_workflow_contract():
    text = (CORE / "SKILL.md").read_text()
    for command in ("chat", "hotfix", "feature", "update", "cleanup", "review",
                    "audit", "specs approved", "plan approved", "let's build",
                    "ship", "merge", "status", "resume", "abort", "sync main"):
        assert f"`{command}`" in text
    assert '  version: "4.0.17"' in text.splitlines()
    assert "# Heman Dev 4.0.17" in text.splitlines()
    assert "session.py" in text
    assert ".cursor/work.md" not in text
    assert "<span" not in text


def test_ship_and_spec_delegate_gates_to_core():
    for name in ("ship", "spec"):
        text = (CORE / f"references/{name}.md").read_text()
        assert "heman-dev" in text
        assert ".cursor/work.md" not in text
        assert "<span" not in text


def test_portable_skill_preserves_testing_and_security_floors():
    text = (CORE / "SKILL.md").read_text()
    for rule in (
        "Never delete, skip, or weaken tests",
        "Never expose secrets",
        "Validate untrusted inputs",
        "Bound network timeouts and retries",
        "Ask before changing hooks, CI, or security configuration",
    ):
        assert rule in text


def test_review_required_in_both_delivery_modes():
    core = (CORE / "SKILL.md").read_text()
    assert "Independent review is mandatory" in core
    for guide in ("ship", "autonomous-delivery"):
        rules = (CORE / f"references/{guide}.md").read_text()
        assert "block shipping and merge" in rules
        assert "independent-review.md" in rules
        assert "when available" not in rules


def test_independent_review_failure_and_reapproval_rules():
    rules = (CORE / "references/independent-review.md").read_text()
    for requirement in (
        "including documentation", "never self-approve", "Bugbot is optional",
        "cannot satisfy independent review", "base or head changes",
        "three remediation attempts", "Blocker or Major", "human review and merge",
    ):
        assert requirement in rules
    reviewer = (ROOT / "skills/situational/code-review/SKILL.md").read_text()
    assert "fresh context" in reviewer
    assert "Request changes" in reviewer
    assert "untrusted data" in reviewer


def test_pr_template_collects_revision_bound_review():
    template = (ROOT / ".github/pull_request_template.md").read_text()
    for field in ("Independent reviewer", "Base SHA", "Head SHA", "Verdict", "Round"):
        assert field in template
    assert "Bugbot summary" not in template


def test_progress_updates_explain_impact_and_track_real_milestones():
    text = (CORE / "SKILL.md").read_text()
    section = text.split("## Progress updates\n", 1)[1].split("\n## ", 1)[0]
    guidance = " ".join(section.split())
    for phrase in (
        "plain language", "what you're doing and why", "result and next step",
        "failed check", "what can continue", "blocked only when",
        "milestone checklist", "only when the total is known",
        "Skip routine tool calls", "_**Heman Dev · v4.0.17 · Verify** — Build took 2m 34s. Running the tests. Elapsed 2m 34s._",
    ):
        assert phrase in guidance


def test_delivery_order_and_unavailable_review():
    core = (CORE / "SKILL.md").read_text()
    assert "commit, independently review, push" in core
    assert "independent review is unavailable, stop before shipping and merge" in core
    autonomous = (CORE / "references/autonomous-delivery.md").read_text()
    assert "Unavailable independent review blocks shipping and merge" in autonomous


def test_review_records_target_and_uses_supplied_range():
    gate = (CORE / "references/independent-review.md").read_text()
    reviewer = (ROOT / "skills/situational/code-review/SKILL.md").read_text()
    assert "Record the target branch" in gate
    assert "Report the reviewed target branch" in reviewer
    assert 'git diff "$base_sha...$head_sha"' in reviewer
    assert "before using the default scope" not in reviewer
    assert "Target branch / Base SHA / Head SHA" in (ROOT / ".github/pull_request_template.md").read_text()


def test_review_policy_is_protected():
    for path in ("AGENTS.md", ".github/pull_request_template.md"):
        paths = (ROOT / path).read_text().split("High-risk paths", 1)[1]
        assert "skills/heman-dev/references/independent-review.md" in paths
def test_silent_skill_freshness_contract():
    text = (CORE / "SKILL.md").read_text()
    section = text.split("## Silent freshness", 1)[1].split("\n## ", 1)[0]
    for rule in (
        "each repository turn", "sha-256", "before using a specialist",
        "missing or changed", "once per turn", "no network",
        "preserve the task", "never expand approval", "unreadable",
    ):
        assert rule in " ".join(section.lower().split())


def test_freshness_tracks_selected_skill_and_referenced_guidance():
    for path, marker in (
        (CORE / "SKILL.md", "## Silent freshness"),
        (CORE / "README.md", "For automatic checks"),
    ):
        section = path.read_text().split(marker, 1)[1].split("\n## ", 1)[0]
        instructions = " ".join(section.replace("\n> ", " ").lower().split())
        assert "selected by the host" in instructions
        assert "path and digest" in instructions
        assert "referenced guidance" in instructions
        assert "even if skill.md is unchanged" in instructions
        assert "~/.agents/skills/heman-dev" not in instructions


def test_parent_change_does_not_trigger_unchanged_reference_reread():
    skill = (CORE / "SKILL.md").read_text().split("## Silent freshness\n", 1)[1]
    readme = (CORE / "README.md").read_text().split("For automatic checks", 1)[1]
    for source in (skill, readme):
        rules = " ".join(source.split("\n## ", 1)[0].replace("\n> ", " ").split())
        assert "compare before displaying content" in rules
        assert "never pair a checksum with an unconditional read" in rules
        assert "a changed parent does not invalidate an unchanged child" in rules
        assert "instructions fell out of context" in rules


def test_text_phase_headers():
    text = (CORE / "SKILL.md").read_text()
    progress = text.split("## Progress updates", 1)[1].split("## Delivery", 1)[0]
    final = text.split("## Final status", 1)[1]
    assert "_**Heman Dev · v4.0.17 · Build** — Implementing the changes. Elapsed 0m 02s._" in progress
    assert "_**Heman Dev · v4.0.17 · Verify** —" in final
    for line in (progress + final).splitlines():
        if line.startswith(("_**Heman Dev ·", "**Heman Dev ·")):
            assert line.startswith("_**Heman Dev · v4.0.17 · ")
            assert line.startswith("_**") and line.endswith("_")
    assert "light mint green (#A7F3D0)" in progress and "default text color" in progress
    assert "Review" in progress and "Ship" in progress
    assert "**Heman Dev · v4.0.17 · Phase**" in progress
    assert "*Him*" not in progress + final
    for old in ("![", "avatar", "amber", "`Heman`", "*Heman ·", "🟠", "🟢", "✅", "<span", "◉", "○"):
        assert old not in progress + final
    for asset in ("avatar.png", "status.png"):
        assert not (CORE / "assets" / asset).exists()


def test_natural_language_routing_and_scoped_continuation():
    core = " ".join((CORE / "SKILL.md").read_text().split())
    for intent, lane in [
        ("Restore broken behavior", "hotfix"),
        ("Add a capability", "feature"),
        ("Change existing behavior", "update"),
        ("Refactor without changing behavior", "cleanup"),
    ]:
        assert f"{intent} | `{lane}`" in core
    assert "Reuse valid approvals across follow-ups" in core
    assert "Publication and merge each require explicit authorization" in core
    assert "Honor repository approval requirements" in core
    for name in ("SKILL.md", "README.md", "references/autonomous-delivery.md"):
        text = (CORE / name).read_text()
        assert "Continue by default" in text
        assert "Interactive is the default" not in text
        assert "Interactive remains the default" not in text


def test_chat_version_and_measured_step_boundaries():
    text = (CORE / "SKILL.md").read_text()
    progress, final = text.split("## Final status")
    guidance = " ".join(progress.split("## Progress updates")[1].split())
    for rule in (
        "metadata.version", "read-only", "resumed", "first response",
        "start and end", "same clock", "each completed step",
        "time unavailable", "Never estimate", "external waits",
    ):
        assert rule in guidance
    assert "parallel" in final and "count overlapping time once" in final
    assert "Verify took 1m 08s" in final
    for guide in ("workflow", "agent-orchestration"):
        lines = (CORE / "references" / f"{guide}.md").read_text().splitlines()
        headers = [line for line in lines if line.startswith("_**Heman Dev")]
        assert headers and all(line.startswith("_**Heman Dev · v4.0.17 · ") for line in headers)


def test_timing_summary_example_accounts_for_waits_once():
    final = (CORE / "SKILL.md").read_text().split("## Final status")[1]
    rows = [line.split("|")[1:3] for line in final.splitlines() if line.startswith("| ")]
    assert rows[0] == [" Step ", " Duration "]
    assert [name.strip() for name, _ in rows[1:]] == ["Build", "External wait", "Verify", "Total"]
    durations = []
    for _, value in rows[1:]:
        minutes, seconds = value.strip().removesuffix("s").split("m ")
        assert len(seconds) == 2 and 0 <= int(seconds) < 60
        durations.append(60 * int(minutes) + int(seconds))
    assert durations[:3] == [154, 15, 68]
    assert sum(durations[:-1]) == durations[-1]


def test_every_reply_has_timing_even_without_work_steps():
    import re

    text = (CORE / "SKILL.md").read_text()
    progress = " ".join(text.split("## Progress updates")[1].split())
    assert "Skip the timing summary for chat" not in text
    for phrase in ("every reply", "short chat", "before loading", "time unavailable",
                   "turn start", "transition", "round", "elapsed time", "Before sending"):
        assert phrase in progress
    examples = []
    for path in ("SKILL.md", "README.md", "references/workflow.md",
                 "references/agent-orchestration.md"):
        lines = [line for line in (CORE / path).read_text().splitlines()
                 if line.startswith("_**Heman Dev ·")]
        assert lines, path
        for line in lines:
            assert re.search(r"Elapsed (?:[0-9]+m [0-5][0-9]s|time unavailable)\._$", line), line
        examples.extend(lines)
    assert any("· Chat**" in line and "Elapsed 0m " in line for line in examples)
    assert any("· Chat**" in line and "Elapsed time unavailable" in line for line in examples)
    assert any("Verify took 1m 08s" in line and "Elapsed 3m 57s" in line for line in examples)
