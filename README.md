# Heman Skills

Personal Agent Skills for Cursor / Claude Code — **Approach A**.

## Layers

1. **Always-on craft** — Karpathy guidelines (`rules/karpathy-guidelines.mdc`, also installed at `~/.cursor/rules/`). Think, simplify, surgical edits, verify. Not a skill the agent has to pick.
2. **One coding orchestrator** — `heman-dev` (+ `spec` + `ship`). Lanes and wait-words. Light TDD / debug / security floor live *inside* `heman-dev` Craft.
3. **Situational skills** — live in [heman-agent-skills](https://github.com/hadhwaryu/heman-agent-skills) (reviews, RCA, exec briefs, office docs, etc.). Different jobs, low clash.

Do **not** install the full Addy catalog or parallel plan/build skills beside `heman-dev`.

## Install (loop only)

```bash
ROOT="$HOME/Desktop/Heman_Projects/heman-skills/skills"
for s in heman-dev spec ship; do
  ln -sfn "$ROOT/$s" "$HOME/.cursor/skills/$s"
  ln -sfn "$ROOT/$s" "$HOME/.claude/skills/$s"
done

# Always-on Karpathy (user-level Cursor rule)
mkdir -p "$HOME/.cursor/rules"
ln -sfn "$HOME/Desktop/Heman_Projects/heman-skills/rules/karpathy-guidelines.mdc" \
  "$HOME/.cursor/rules/karpathy-guidelines.mdc"
```

## heman-dev flow

```
hotfix + few sentences  →  patch  →  ship  →  continue (merge if clean)

feature + few sentences →  interview →  proposed spec
        →  "specs approved"  →  plan (each task has Done when)
        →  "plan approved" / "let's build"  →  implement (Craft)
        →  ship  →  continue
```

## Status words

| Waiting | You say |
|---|---|
| after proposed spec | `specs approved` |
| after plan | `plan approved` or `let's build` |
| after build / hotfix | `ship` |
| after PR | `continue` |
| anytime | `where are we` |

Related: `onboard-repo`, `security-audit` (Claude). Broader toolkit: `heman-agent-skills`.
