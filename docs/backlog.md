# Backlog

What's left to do. Start an item with Plan mode; /ship removes it when its PR is ready.
Tags: bug · gap · debt · security · refactor · ops. Priority: P1 (next) → P3 (someday).

| Pri | Tag | Item | Where | Notes |
|---|---|---|---|---|
| P2 | gap | Procedure tests for heman-dev R1 and R6 (Chat no-edit, Craft section) beyond the isolation locks | `tests/test_heman_dev_loop.py` | R2 and R7–R13 are locked; R1/R6 still prose-only |
| P1 | bug | CI `COV_MIN` is 79 but hook coverage measures 70 (default-allow branch and `__main__` in `guard_read` / `guard_shell` untested). Floor was raised in #11; the confirming run was cancelled and `main` CI is red. | `.github/workflows/ci.yml`, `.cursor/hooks/` | Do not lower the floor here. Separate test PR. Blocks #17. |
| P1 | security | CI bandit fails on `skills/situational/tech-doc/scripts/md_to_pdf.py` B310 (`urlopen`). | `skills/situational/tech-doc/scripts/md_to_pdf.py` | Pre-existing after unified pack; separate PR. Blocks #17. |
| P2 | refactor | Delete empty skill stub directories | `skills/{ami,api-and-interface-design,browser-testing-with-devtools,code-review-and-quality,code-simplification,debugging-and-error-recovery,test-driven-development}/` | Roadmap R1; cleanup PR only |
| P2 | debt | Assert every extra SKILL.md has heman-dev orchestration banner | `tests/` | coding-specialists R1 |
| P2 | verify | Document PATH tools for a11y/idea-refine scripts | `docs/operations.md` | [VERIFY] |
| P3 | refactor | Optional: lint skill frontmatter in CI (stricter) | `.github/`, `tests/` | Frontmatter already tested; ask before CI change |
| P3 | debt | Clarify “Ami Skills specialist” naming in extras | `skills/*/SKILL.md` | Roadmap R5 |

## Tool notes

| Date | Plan | What happened | Takeaway |
|---|---|---|---|
| 2026-11-24 | onboarding | E9 parallel agent stalled ~30m; interrupt + parent finish | Prefer parent-owned CI for kit `other` stack next onboard |

## v3 release verification

- Smoke test live skill discovery and invocation in Codex, Claude Code and Cursor.
- Validate cleanup end to end on a disposable GitHub PR and exercise Heman Whisper after human review.
- Review migration of the repository-local Cursor environment bootstrap and automatic handoff for host-managed workspace retirement.
