# AGENTS.md

Always-on context for any coding agent (Cursor, Claude Code). Keep under 100 lines.

## Project
Himanshu’s **one private skills pack**: `heman-dev` (coding loop + spec + ship + Karpathy craft), sectioned extras / situational / human skills, and Craft checklists under `references/`. Not a runnable app — agents discover skills by flat symlink. Former sibling `heman-agent-skills` is retired (stub only).

## Stack
Markdown skills pack (other). Optional bash under `skills/**/scripts/`. Hygiene tests: pytest (when `tests/` exists). No app runtime, package manager, or deploy.

## Commands
Only commands verified or intended as noted.
- Install: walk `skills/heman-dev`, `skills/extras/*`, `skills/situational/*`, `skills/human/*` and symlink each by **flat** name into `~/.cursor/skills/` and `~/.claude/skills/` (see README). Do **not** install Karpathy into `~/.cursor/rules/`.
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
- Product skills: `skills/heman-dev/`, `skills/extras/<name>/`, `skills/situational/<name>/`, `skills/human/<name>/`, each with YAML frontmatter `name` + `description`.
- `heman-dev` owns the coding loop (lanes, wait-words, Craft, spec, ship, Karpathy craft in its `references/`).
- Extras deepen a phase only. Situational skills are non-coding jobs in this same pack.
- `humanizer` is under `skills/human/humanizer/` (`/humanizer` only). It is not a heman-dev extra.
- Shared Craft checklists live in repo-root `references/`.
- Do not run archived `plan-and-loop` (`archive/plan-and-loop/`) beside `heman-dev` on onboarded repos.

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
- `skills/heman-dev/references/ship.md`
- `skills/heman-dev/references/spec.md`
- `.cursor/hooks/*`
- `.github/workflows/*`
- `.pre-commit-config.yaml`

## Docs map
- docs/architecture.md: what this is, how it works, modules, tech debt, refactor roadmap, decisions
- docs/features/: one doc per feature: its spec before it's built, its living doc after
- docs/security.md: threat model and required security tests
- docs/operations.md: environments, deploy, rollback, monitoring
- docs/backlog.md: what's left to do, plus tool notes
- .cursor/plans/: one plan per change (archive/ when shipped)
