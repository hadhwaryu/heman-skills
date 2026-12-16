# AGENTS.md

Always-on context for any coding agent (Codex, Cursor, Claude Code). Keep under 100 lines.

## Project
Himanshu’s **one private skills pack**: `heman-dev` (coding loop + spec + ship + Karpathy craft), sectioned extras / situational / human skills, and Craft checklists under `references/`. Not a runnable app — agents discover skills by flat symlink. Former sibling `heman-agent-skills` is retired (stub only).

## Stack
Markdown skills with Python 3.10+ and Git helpers under `skills/heman-dev/scripts/`. Tests use pytest. No deploy.

## Commands
Only commands verified or intended as noted.
- Install: `python3 skills/heman-dev/scripts/install.py install`. Verify links with the same command using `doctor`.
- Run: workspace CLI in `skills/heman-dev/scripts/session.py` (see workspace guide).
- Prepare the environment once in the stable checkout: `python3 -m venv .venv && .venv/bin/pip install -e ".[dev]"`
- Test from the worktree root with the stable environment: `/path/to/stable/.venv/bin/python tools/test_worktree.py`. Keep virtual environments outside disposable worktrees.
- Test (security): same command (includes `tests/security/`).
- Test (UI, web apps): N/A.
- Lint / typecheck: N/A.
- Security scans:
  - `echo '{"file_path":".env"}' | python3 .cursor/hooks/guard_read.py` → deny permission (verified).
  - `gitleaks detect --source . --log-opts="--all" --redact` (verified; no leaks).

## How work happens
Use `heman-dev` for repository work. Infer the lane and carry valid approvals forward. One bounded request can approve the spec and plan together. Continue through authorized steps without routine prompts. Read-only discussion and review leave Git and files alone.
- Hotfix: isolated workspace, reproduction, failing test, minimal fix, verification.
- Feature: approved spec under `docs/features/`, then an approved implementation plan.
- Update or cleanup: approved plan. Start cleanup with characterization tests.
- Ship: verify, review and open a PR. Merge requires explicit authorization and required review. Only retire session-owned resources or hand host-owned cleanup to the host.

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
- `skills/heman-dev/SKILL.md` except the exact patch-only case below
- `skills/heman-dev/references/ship.md`
- `skills/heman-dev/references/independent-review.md`
- `skills/heman-dev/references/spec.md`
- `.cursor/hooks/*`
- `.github/workflows/*`
- `.pre-commit-config.yaml`

### Future routine patch releases
Only for new hadhwaryu/heman-skills jobs targeting main, the [patch policy](automation/README.md#heman-dev-patch-releases) can classify a metadata-only patch increment with matching test pins as routine. Require user delivery authority at start, trusted independent content review, exact verified blobs, passing CI and server-enforced target binding. A verified routine release needs no repeated approval. Any instruction, policy, security or uncertain change requires human review and merge. Never apply this exception to its own adoption or an existing PR.

## Docs map
- docs/architecture.md: what this is, how it works, modules, tech debt, refactor roadmap, decisions
- docs/features/: one doc per feature: its spec before it's built, its living doc after
- docs/security.md: threat model and required security tests
- docs/operations.md: environments, deploy, rollback, monitoring
- docs/backlog.md: what's left to do, plus tool notes
- .cursor/plans/: one plan per change (archive/ when shipped)

## Signed application delivery
The owner-sensitive-v1 application route cannot authorize changes in this
repository. Its adoption, operator, instructions and policies always require
human review and merge. Keep production activation separate.
