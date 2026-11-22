# Heman Skills

Personal Agent Skills for Cursor / Claude Code — **[Approach A](https://github.com/hadhwaryu/heman-skills)**.

Repo: https://github.com/hadhwaryu/heman-skills

## Layers

1. **Always-on craft** — Karpathy guidelines (`rules/karpathy-guidelines.mdc`, also at `~/.cursor/rules/`). Think, simplify, surgical edits, verify. Not a skill the agent has to pick.
2. **One coding orchestrator** — `heman-dev` (+ `spec` + `ship`). Lanes, wait-words, Chat, Park/Promote, Hygiene. **Craft inside `heman-dev`** folds TDD, thin slices, doubt on non-trivial claims, security floor, and a done bar (distilled from the specialist skills in this repo).
3. **Specialists (optional, same repo)** — deepen a phase when named (`idea-refine`, `doubt-driven-development`, `incremental-implementation`, `context-engineering`, `security-and-hardening`, …). They must not replace `heman-dev` / `spec` / `ship`.
4. **Situational toolkit** — [heman-agent-skills](https://github.com/hadhwaryu/heman-agent-skills) (reviews, RCA, exec briefs, office docs, …). Different jobs, low clash.

Do **not** install the full specialist catalog or Addy plan/build skills as always-on peers beside `heman-dev`.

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

Optional: symlink a specialist only when you want it invocable by name (still not a second orchestrator).

## heman-dev flow

```
chat / ask / explain     →  answer only (no branch, no park, no edits, no git)

new Agent window / coding intent, lane unclear
        →  hygiene → wip/<timestamp> (Park) → you name the lane → Promote

hotfix + few sentences  →  hygiene → fix/<slug> → Craft patch → Done bar → ship → merge

feature + few sentences →  hygiene → feat/<slug> → sharpen if vague → interview → proposed spec
        →  "specs approved"  →  plan (each task has Done when)
        →  "plan approved" / "let's build"  →  Craft (slices + tests + doubt + security)
        →  Done bar → ship → merge
```

Hygiene **reports** dirty/behind and waits; it does not auto-clean. Say `sync main` for the clean/pull/prune ritual (also drops empty local `wip/*`).

**Promote:** rename `wip/…` → `fix|feat|update|refactor/<slug>` if it has this job's commits; otherwise create the named branch from `main` and delete the empty `wip/*`.

## Status words

| Waiting | You say |
|---|---|
| just talking | `chat` / `ask` / `explain` (or a plain question) |
| parked on `wip/…` | `hotfix` / `feature` / `update` / `cleanup` (Promotes) |
| tree dirty / behind | `sync main` |
| after proposed spec | `specs approved` (writes the plan) |
| after plan | `plan approved` or `let's build` (same gate — starts build) |
| after build / hotfix | `ship` |
| after PR | **`merge`** (aliases: `continue`, `merge it`, `land it`) |
| anytime | `where are we` |

## Craft sources (folded into heman-dev)

| Habit in Craft | Deeper skill / ref (optional) |
|---|---|
| Context load order | `context-engineering` |
| Thin vertical slices | `incremental-implementation` |
| Red → green tests | `references/testing-patterns.md` |
| Doubt on non-trivial claims | `doubt-driven-development` |
| Security floor | `security-and-hardening`, `references/security-checklist.md` |
| Done bar before ship | `references/definition-of-done.md` |
| Vague idea before New | `idea-refine` |

Related: `onboard-repo`, `security-audit` (Claude). Broader toolkit: `heman-agent-skills`.
