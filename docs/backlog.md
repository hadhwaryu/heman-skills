# Backlog

What's left to do. Start an item with Plan mode; /ship removes it when its PR is ready.
Tags: bug · gap · debt · security · refactor · ops. Priority: P1 (next) → P3 (someday).

| Pri | Tag | Item | Where | Notes |
|---|---|---|---|---|
| P1 | gap | Expand README: flow diagrams, skill-set explanation | `README.md` | User Feature after onboard; `/spec` → Plan → Build → `/ship` |
| P1 | gap | Procedure/checklist tests for feature R* beyond hygiene | `tests/` | E7 covered frontmatter + hooks + secret hygiene |
| P2 | refactor | Delete empty skill stub directories | `skills/{ami,api-and-interface-design,browser-testing-with-devtools,code-review-and-quality,code-simplification,debugging-and-error-recovery,test-driven-development}/` | Roadmap R1; cleanup PR only |
| P2 | debt | Assert every extra SKILL.md has heman-dev orchestration banner | `tests/` | coding-specialists R1 |
| P2 | verify | Document PATH tools for a11y/idea-refine scripts | `docs/operations.md` | [VERIFY] |
| P3 | refactor | Optional: lint skill frontmatter in CI (stricter) | `.github/`, `tests/` | Frontmatter already tested; ask before CI change |
| P3 | debt | Clarify “Ami Skills specialist” naming in extras | `skills/*/SKILL.md` | Roadmap R5 |

## Tool notes

| Date | Plan | What happened | Takeaway |
|---|---|---|---|
| 2026-11-24 | onboarding | E9 parallel agent stalled ~30m; interrupt + parent finish | Prefer parent-owned CI for kit `other` stack next onboard |
