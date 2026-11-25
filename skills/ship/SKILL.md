---
name: ship
description: >-
  Finish any change - verify tests, coverage, security tests and scans, check
  nothing was weakened, confirm every spec requirement has a passing test,
  update the docs, and prepare the PR. Use when the user types /ship, says
  ship it or ready for PR, or a build from a plan is complete. When driven by
  heman-dev with Waiting: ship, commit/push/PR without asking again.
---

# Ship

Runs in Agent mode after the work is done, for every change size. Nothing new gets designed here: either everything passes and the docs and PR are ready, or the user hears exactly what's blocking.

`ship` means land the change (verify → docs → commit → push → PR). It is not deploy. Deploy stays in `docs/operations.md` when a repo has it.

When `heman-dev` set `Waiting: ship` and the user said `ship`, skip the "ask before committing" step: saying ship is the yes.

## 1. Preflight (stop if any fails)
- Not on `main`/`master`. If so, create a branch named after the change and move the work there. (Agents running in a worktree already have their own branch.)
- Find the plan in `.cursor/plans/` and, if it references one, the spec in `docs/features/`.
  - No plan: fine for a Tiny change (small diff, one behavior) or a hotfix from `heman-dev`. For anything bigger, ask the user to save the plan, or paste it, and save it to `.cursor/plans/<name>.md`.
  - With a plan: every task is ticked. If not, list what's left and stop.
- Guardrails intact: `echo '{"file_path":"/x/.env"}' | python3 .cursor/hooks/guard_read.py` and `echo '{"command":"cat .env"}' | python3 .cursor/hooks/guard_shell.py` both answer deny. If not, stop and suggest `/onboard-repo` → "update the kit".

## 2. Nothing was weakened (diff against the base branch)
- No deleted test files or removed tests without replacements.
- No new skip, xfail, `.only`, or `todo` markers unless the plan lists them with a backlog ID.
- Coverage floor not lowered.
- No changes to `.cursor/hooks*`, `.claude/settings.json`, CI or deploy workflows, `scripts/`, or `.gitignore` the plan didn't call for.
- No dependencies the user didn't approve; each new name checked against typos of popular packages.
- One change type: if the diff mixes dependency upgrades, formatting, refactoring, and behavior changes, propose splitting.
- New env vars are in `.env.example`.
If anything is found: stop and show it.

## 3. Verify (fix failures within this change's scope, up to 3 attempts, then stop)
Using the commands in AGENTS.md:
- Full test suite with coverage, at or above the floor.
- `tests/security/`.
- UI tests if the repo has them.
- Lint and typecheck.
- Scanners: secrets (`gitleaks detect --source . --log-opts="--all" --redact`, plus `--config .gitleaks.toml` when that file exists, or `pre-commit run gitleaks --all-files`); bandit and pip-audit (Python); npm audit and semgrep (Node). Skip one that isn't installed and say so; CI runs it anyway.
- These scanners are the every-change leak check. Do not start the security-audit skill during /ship. A whole-repo sweep or a full audit runs only when the user asks, monthly, or before the repo is made public or deployed.
- **Spec coverage:** if there's a spec, every requirement (R1, R2…) maps to at least one passing test. List the mapping. A requirement with no test is a blocker; write the test.
- **Plan coverage:** security items in the plan have tests.
Show evidence (commands run and their results), not just "passed". If coverage rose, raise the floor to the new value, rounded down.

## 4. Review in a fresh context
Run `/review-bugbot` if available, otherwise ask the user to. For High-risk changes, also have a subagent review the diff against the spec and plan: every requirement implemented, edge cases tested, nothing out of scope changed. Report correctness gaps only, not style preferences. Fix real findings.

## 5. Update the docs (what the plan lists, plus anything this change made wrong)
- `docs/features/<feature>.md`: status → `built`; fill How it works, Tests (requirement → test), and a History line. For a change to an existing feature, update what changed. Create one from the template only for a genuinely new feature that skipped /spec.
- `docs/architecture.md`: if modules, flow, or services changed; a Decisions entry for any choice made between options.
- `docs/security.md`: new inputs, outputs, secrets, or external writes, with their tests.
- `docs/operations.md`: new env vars, secrets, migrations, or deploy changes.
- `docs/backlog.md`: remove completed items; add anything found but out of scope.
- `AGENTS.md`: new or changed commands.
Don't create doc files outside this set.

## 6. Learn
- If the user corrected you during this change, propose one line for AGENTS.md (coding) or `.cursor/BUGBOT.md` (reviews). Add it only with their OK.
- Ask once: "Anything about how the tools behaved this time worth noting?" If yes, add a row to Tool notes in `docs/backlog.md`.

## 7. PR
- Mark the plan done and move it to `.cursor/plans/archive/`.
- PR description from `.github/pull_request_template.md`: link the spec and plan, the requirement → test mapping, risk tier (High if any ⚠ task or high-risk path changed), tests run.
- If invoked alone (not via `heman-dev` with Waiting `ship`): show the summary and ask before committing and pushing.
- If invoked because the user said `ship` under `heman-dev`: commit, push, and open the PR without asking again. Do not stage `.cursor/work.md`.
- Open the PR with `gh pr create` if available; otherwise tell the user to open it from the Agents Window's diffs view (or give the GitHub compare link).

## Tell the user how to review
- Low: merge on green checks plus the Bugbot summary. Medium: read the diff of changed logic. High: every changed line.
- PR comments: `bugbot run` (re-review), `bugbot run verbose=true` (rules used), `@cursor remember <rule>` (teach Bugbot).
- If the repo deploys: after merge, staging deploys automatically; approve production in the GitHub Actions run. Roll back per `docs/operations.md`.
- After a `heman-dev` ship: put these review notes above the status block. **Now** is the lane · PR open. The green **Next** line is `merge` (aliases: `continue`, `merge it`, `land it`) and is the last line of the reply. Auto-merge only if risk is Low, checks green, Bugbot clean.
