# Feature: install symlinks and Karpathy rule

- Status: deprecated
- Risk: low
- Key files: `README.md`, `rules/karpathy-guidelines.mdc`, `references/*`

## Problem and goal

**Deprecated by** [unified-skills-pack.md](unified-skills-pack.md): spec/ship/Karpathy live inside `heman-dev`; no always-on Karpathy rules install.


Make the pack usable: symlink skills into Cursor/Claude skill dirs and install the always-on Karpathy craft rule; keep Craft checklists in `references/` for citation.

## Requirements

- R1. When following README minimum install, the user shall get symlinks for `heman-dev`, `spec`, and `ship` under both `~/.cursor/skills` and `~/.claude/skills`. _(as-built)_
- R2. When following README minimum install, `rules/karpathy-guidelines.mdc` shall be symlinked to `~/.cursor/rules/karpathy-guidelines.mdc`. _(as-built)_
- R3. When Craft needs DoD / testing / security / perf / a11y detail, agents may read the matching file under `references/`. _(as-built)_

## Out of scope

Automated installer package; publishing to a skill marketplace; managing heman-agent-skills install.

## Experience

Shell snippets in README. Drift risk if only one of Cursor/Claude is updated.

## Data and interfaces

Local filesystem symlinks only. No env vars.

## Security

Install does not handle secrets. Symlink targets must remain this git checkout the user trusts.

## Verification

- Automated: none.
- Manual: `ls -l ~/.cursor/skills/heman-dev ~/.claude/skills/heman-dev ~/.cursor/rules/karpathy-guidelines.mdc`.

## Open questions

None.

---

## How it works

README documents `ln -sfn` loops; Karpathy is a Cursor rule; `references/` are cited from heman-dev Craft / specialists.

## Tests

| Req | Test |
|---|---|
| R1–R3 | None — backlog |

## History

2026-11-24 · onboarding E4 as-built
