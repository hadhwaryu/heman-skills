# Operations

**Not deployed.** This repo is a local coding pack (markdown skills, Cursor rules, optional shell helpers). It is not hosted as an application. No staging/production environments, no `scripts/deploy.sh`, no `/health`.

## Environments

| Environment | URL | Deploys when | Secrets live in |
|---|---|---|---|
| local checkout | n/a | you `git pull` / merge PRs | none required for the pack |
| GitHub | https://github.com/hadhwaryu/heman-skills | merge to `main` via PR | GitHub account / `gh` auth (user machine) |

## Merging changes

Open a pull request against `main`. The `solo-main-v1` ruleset requires an up-to-date branch, resolved review threads, and passing `tests`, `security`, and `secret-scan` checks. No reviewer approval is required. GitHub uses squash merges and automatically deletes eligible merged branches.

## Install (local)

Symlink skills and the Karpathy rule per `README.md` (both `~/.cursor/skills` and `~/.claude/skills`). After pull, re-run or rely on existing `ln -sfn` targets (they point at this checkout).

Once per clone (after onboard gates land): `pip install pre-commit && pre-commit install` (see hand-off).

## Optional scripts

| Script | Purpose | Requires |
|---|---|---|
| `skills/accessibility-engineering/scripts/audit-a11y.sh` | axe + pa11y audit | `bash`, `npx`, network for first fetch of pinned packages |
| `skills/idea-refine/scripts/idea-refine.sh` | ensure `docs/ideas/` exists | `bash` |

## Roll back

Revert or revert-PR on `main` for bad skill text. Relink if you moved the checkout path.

## Config and data changes

No app env vars. Do not add real secrets to this repo. Kit templates may add `.env.example` only if a future script needs named vars.

## Health and monitoring

N/A (not deployed). Watch GitHub PR checks once CI exists (E9).

## When it breaks

1. Confirm symlinks still resolve (`ls -l ~/.cursor/skills/heman-dev`).
2. `git status` / `git pull` on this checkout.
3. Fix via Plan → Build → `/ship` (or Tiny Agent → `/ship`).
4. Log ops gaps in `docs/backlog.md` (tag `ops`).

## Heman Dev v3 operations

Install from a stable checkout, then run doctor. For recovery, use the CLI from
a surviving checkout. Run `list`, identify the session and use `resume` with
its ID. Inspect any stale lock before removing it. After a verified merge,
retry cleanup if a network or permission error interrupts it. Use the host
controls for a host-owned worktree after checking its state. See the
[migration guide](migration-v3.md).
