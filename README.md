# Heman Skills

Personal Agent Skills for Cursor / Claude Code. Grow this repo one skill at a time.

## Install

Copy or symlink each skill you want into your agent skills folders:

```bash
# Cursor
ln -sfn "$PWD/skills/heman-dev" ~/.cursor/skills/heman-dev
ln -sfn "$PWD/skills/ship" ~/.cursor/skills/ship
ln -sfn "$PWD/skills/spec" ~/.cursor/skills/spec

# Claude Code
ln -sfn "$PWD/skills/heman-dev" ~/.claude/skills/heman-dev
ln -sfn "$PWD/skills/ship" ~/.claude/skills/ship
ln -sfn "$PWD/skills/spec" ~/.claude/skills/spec
```

Remove the old `agent-work` skill if it is still installed — it was renamed to `heman-dev`.

## Skills in this set

| Skill | Role |
|---|---|
| **heman-dev** | Main loop: hotfix → feature interview → gates → build → ship |
| **spec** | Standalone `/spec` interview + proposed feature doc |
| **ship** | Verify, docs, commit, push, open PR (`ship` ≠ deploy) |

Related tools that stay elsewhere for now: `onboard-repo`, `security-audit`.

## heman-dev flow

```
hotfix + few sentences  →  patch  →  ship  →  continue (merge if clean)

feature + few sentences →  interview →  proposed spec
        →  "specs approved"  →  plan
        →  "plan approved" / "let's build"  →  implement
        →  ship  →  continue
```

Update / cleanup skip the spec gate and wait for `plan approved`.

## Status words

| Waiting | You say |
|---|---|
| after proposed spec | `specs approved` |
| after plan | `plan approved` or `let's build` |
| after build / hotfix | `ship` |
| after PR | `continue` |
| anytime | `where are we` |
