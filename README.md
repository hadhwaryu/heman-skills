# Heman Skills

**Your coding pack.** Repo: https://github.com/hadhwaryu/heman-skills

Keep this **separate** from [heman-agent-skills](https://github.com/hadhwaryu/heman-agent-skills) (other work: career, RCA, exec briefs, office docs — not this pack).

## What lives here

1. **Karpathy** — always-on craft (`rules/karpathy-guidelines.mdc` → `~/.cursor/rules/`).
2. **Dev loop** — `heman-dev` (+ `spec` + `ship`): Chat, Park/Promote, Hygiene, wait-words, Craft.
3. **Extra skills you can run while coding** — e.g. `idea-refine`, `doubt-driven-development`, `incremental-implementation`, `context-engineering`, `security-and-hardening`, UI/a11y/performance, **`heman-design`** (`/heman-design` one-shot desk visual pass). They deepen a phase; they do **not** replace `heman-dev`.
4. **Human scale** — `humanizer` (`/humanizer` only). Rewrites prose you paste, or a file you name. Separate from the dev loop. It does not edit the dev scale unless you say `update dev of <thing>` or give a path.
5. **Loop references** — `references/` checklists Craft may cite.

## What does *not* live here

Reviews, RCA, exec summaries, meeting follow-up, LinkedIn/STAR, office docs, trading pack, community installer — that is **[heman-agent-skills](https://github.com/hadhwaryu/heman-agent-skills)**.

Do **not** run `plan-and-loop` (or Addy `/plan`/`/build`) as a peer of `heman-dev` on onboarded repos.

## Install

**Minimum (loop):**

```bash
ROOT="$HOME/Desktop/Heman_Projects/heman-skills/skills"
for s in heman-dev spec ship; do
  ln -sfn "$ROOT/$s" "$HOME/.cursor/skills/$s"
  ln -sfn "$ROOT/$s" "$HOME/.claude/skills/$s"
done

mkdir -p "$HOME/.cursor/rules"
ln -sfn "$HOME/Desktop/Heman_Projects/heman-skills/rules/karpathy-guidelines.mdc" \
  "$HOME/.cursor/rules/karpathy-guidelines.mdc"
```

**Extras:** symlink any other folder under `skills/` the same way when you want it invocable by name.

**heman-design (slash-only):**

```bash
ln -sfn "$ROOT/heman-design" "$HOME/.cursor/skills/heman-design"
ln -sfn "$ROOT/heman-design" "$HOME/.claude/skills/heman-design"
```

Then type `/heman-design` in a coding chat.

**humanizer (human scale, slash-only):**

```bash
ln -sfn "$ROOT/humanizer" "$HOME/.cursor/skills/humanizer"
ln -sfn "$ROOT/humanizer" "$HOME/.claude/skills/humanizer"
```

Then type `/humanizer`. It does not run during the dev loop. To rewrite one dev file, say `update dev of <thing>` in that same request.

## heman-dev flow

```
chat / ask / explain     →  answer only (no branch, no park, no edits, no git)

new Agent window / coding intent, lane unclear
        →  hygiene → new worktree on wip/<6-digit random> (Park) → you name the lane → Promote

hotfix + few sentences  →  hygiene → worktree on fix/<slug> → Craft patch → Done bar → ship → merge

feature + few sentences →  hygiene → worktree on wip/<random> (no feat/ yet) → sharpen if vague → interview → proposed spec
        →  "specs approved"  →  Promote feat/<slug> in that worktree + plan (each task has Done when)
        →  "plan approved" / "let's build"  →  Craft; disjoint tasks fan out to subagents
        →  Done bar → ship → merge
```

Hygiene **reports** dirty/behind; say `sync main` to clean. After PR, say **`merge`** (aliases: `continue`, `merge it`, `land it`).

Each coding reply ends with the path. Finished steps have a tick. The word you say is green and larger. Steps still ahead sit under it, plain:

**New** · `wip/482913`

- ✅ Parked
- ✅ Spec proposed

### <span style="color:#3fb950">🟢 **Next:** say `specs approved`</span>

- Plan
- Build
- Ship
- Merge

## Status words

| Waiting | You say |
|---|---|
| just talking | `chat` / `ask` / `explain` |
| parked on `wip/…` | `hotfix` / `feature` / `update` / `cleanup` |
| tree dirty / behind | `sync main` |
| after proposed spec | `specs approved` |
| after plan | `plan approved` or `let's build` |
| after build / hotfix | `ship` |
| after PR | **`merge`** |
| anytime | `where are we` |

## Split at a glance

| Repo | For |
|---|---|
| **heman-skills** | Coding loop (`heman-dev` + extras + Karpathy) and a separate human scale (`/humanizer`) |
| **heman-agent-skills** | Other unrelated jobs |
