# AGENTS.md

Always-on context for any coding agent (Cursor, Claude Code). Keep under 100 lines.

## Project
Himanshu’s coding pack: Karpathy craft rule, `heman-dev` gate loop (`spec` / `ship`), optional specialist skills, and Craft checklists under `references/`. Not a runnable app — agents discover skills by symlink. Sibling pack heman-agent-skills holds non-coding jobs.

## Stack
Markdown skills pack (other). Optional bash under `skills/*/scripts/`. Hygiene tests: pytest (when `tests/` exists). No app runtime, package manager, or deploy.

## Commands
Only commands verified or intended as noted.
- Install: symlink `skills/<name>` into `~/.cursor/skills/` and `~/.claude/skills/`; symlink `rules/karpathy-guidelines.mdc` → `~/.cursor/rules/` (see README).
- Run: N/A (not an application).
- Test (all, with coverage): `python3 -m venv .venv && .venv/bin/pip install -e ".[dev]" && .venv/bin/python -m pytest -q`
- Test (security): same command (includes `tests/security/`).
- Test (UI, web apps): N/A.
- Lint / typecheck: N/A.
- Security scans:
  - `echo '{"file_path":".env"}' | python3 .cursor/hooks/guard_read.py` → deny permission (verified).
  - `gitleaks detect --source . --log-opts="--all" --redact` (verified; no leaks).

## How work happens
Three sizes:
- **Tiny** (the diff fits in one sentence): Agent mode, with a test → `/ship`.
- **Change** (several files or unclear approach): Plan mode → save plan to `.cursor/plans/` → Build → `/ship`.
- **Feature** (new capability with real unknowns): one worktree agent: `/spec` → approve `docs/features/<feature>.md` → same agent, Plan mode from the spec → Build → `/ship`.
One change type per PR (dependencies, formatting, refactor, behavior). If a build goes wrong, fix the plan or spec and rebuild; don't patch with follow-up prompts.

## Testing policy
- Tests first: write failing tests, then the code that makes them pass.
- Every behavior change ships with tests: happy path, edge cases, failures, and the security categories in docs/security.md.
- Mock external services. Tests never use real secrets or hit live accounts.
- Coverage floor lives in CI (COV_MIN or the test runner's threshold). Raise it when coverage rises. Never lower it.
- Before refactoring code with thin coverage, add characterization tests that pin current behavior.

## Security rules
- Secrets only from environment variables. Never hardcode, log, print, or include them in messages, errors, responses, or files.
- Treat every external input as untrusted: validate type, size, and format before use.
- Every network call has a timeout. Every retry has a ceiling.
- Never build shell commands, SQL, HTML, file paths, or eval input from untrusted data without escaping or parameterizing.
- Any new input, output, secret, or external write is added to docs/security.md with a test.
- Ask before adding a dependency. Confirm the package name and publisher are real.

## Conventions
- Each skill: `skills/<name>/SKILL.md` with YAML frontmatter `name` + `description`.
- `heman-dev` owns the coding loop (lanes, wait-words, Craft); extras deepen a phase only.
- `humanizer` is a separate human scale (`/humanizer` only). It is not a heman-dev extra. It rewrites a dev-scale file only when the user names it (`update dev of <thing>` or a path).
- Shared Craft checklists live in `references/`; Karpathy is always-on via `rules/karpathy-guidelines.mdc`.

## Never do
- Never commit secrets, API keys, or .env files.
- Never weaken, skip, or delete a test to make it pass.
- Never change dependencies, CI, hooks, or security config without asking first.
- Never push to main directly.
- Never work around a block from .cursor/hooks. Ask the user instead.
- Never replace `heman-dev` with `plan-and-loop` (or Addy `/plan`/`/build`) on onboarded repos.
- Never delete the user’s own Cursor/Claude rules without asking.

## High-risk paths
Ask before changing; full human review on PRs:
- `skills/heman-dev/SKILL.md`
- `skills/ship/SKILL.md`
- `.cursor/hooks/*`
- `.github/workflows/*`
- `.pre-commit-config.yaml`
- `rules/karpathy-guidelines.mdc`

## Docs map
- docs/architecture.md: what this is, how it works, modules, tech debt, refactor roadmap, decisions
- docs/features/: one doc per feature: its spec before it's built, its living doc after
- docs/security.md: threat model and required security tests
- docs/operations.md: environments, deploy, rollback, monitoring
- docs/backlog.md: what's left to do, plus tool notes
- .cursor/plans/: one plan per change (archive/ when shipped)
