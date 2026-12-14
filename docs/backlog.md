# Backlog

Track open work here. Remove completed items when their fixes are verified.
Tags: bug · gap · debt · security · refactor · ops. Priority: P1 (next) → P3 (someday).

| Pri | Tag | Item | Where | Notes |
|---|---|---|---|---|
| P2 | gap | Expand behavioral checks for read-only chat and coding guidelines beyond procedure tests | `skills/heman-dev/evals/` | Keep checks isolated |
| P2 | debt | Check orchestration scope for every extra | `tests/test_famous_phase_skills.py` | The banner test covers six extras |
| P3 | refactor | Optional: lint skill frontmatter in CI (stricter) | `.github/`, `tests/` | Frontmatter already tested; ask before CI change |
| P3 | debt | Clarify “Ami Skills specialist” naming in extras | `skills/*/SKILL.md` | Check current extras and attribution |

## Tool notes

| Date | Plan | What happened | Takeaway |
|---|---|---|---|
| 2026-11-24 | onboarding | E9 parallel agent stalled ~30m; interrupt + parent finish | Prefer parent-owned CI for kit `other` stack next onboard |

## v3 release verification

- Smoke test live skill discovery and invocation in Codex, Claude Code and Cursor.
- Validate cleanup end to end on a disposable GitHub PR and exercise Heman Whisper after human review.
- Review migration of the repository-local Cursor environment bootstrap and automatic handoff for host-managed workspace retirement.
