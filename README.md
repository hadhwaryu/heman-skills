# Heman Skills

Himanshu’s **one private pack** for agent skills. [Source](https://github.com/hadhwaryu/heman-skills).

`heman-dev` is the coding skill: lanes, wait-words, Craft, **spec**, **ship**, and the **Karpathy** craft floor (inside the skill — not a Cursor rules symlink). Extras, situational jobs, and `/humanizer` live in sections of this same repo. Do not run archived `plan-and-loop` or Addy `/plan` / `/build` beside `heman-dev` on onboarded repos. Former [heman-agent-skills](https://github.com/hadhwaryu/heman-agent-skills) is retired (stub only).

## Sections

| Section | Path | Role |
|---|---|---|
| Core | `skills/heman-dev/` | Only coding orchestrator (loop + spec + ship + Karpathy under its `references/`) |
| Extras | `skills/extras/<name>/` | Deepen one coding phase; never replace `heman-dev` |
| Situational | `skills/situational/<name>/` | Reviews, RCA, career, office-style jobs |
| Human | `skills/human/humanizer/` | `/humanizer` only |
| Checklists | `references/` | Shared Craft DoD / testing / security / perf / a11y |
| Archive | `archive/plan-and-loop/` | Not installed; forbidden beside `heman-dev` on onboarded repos |

## How a coding chat moves

A question stays in Chat: no branch, no worktree, no edits. A new Agent window with coding intent parks in its own git worktree on `wip/` plus a 6-digit random id. You name the lane. A feature stays on that `wip/` through the interview and the proposed spec. `feat/<slug>` is created only when you say `specs approved`, inside the same worktree.

```mermaid
flowchart LR
  Chat["Chat<br/>no branch"]
  Park["Park<br/>worktree wip/######"]
  Fix["fix/slug"]
  New["New<br/>interview, then spec"]
  Upd["update/slug"]
  Cln["refactor/slug"]
  Spec["specs approved<br/>feat/slug + plan"]
  Plan["plan approved<br/>or let's build"]
  Build["Build<br/>disjoint tasks fan out"]
  Ship[ship]
  Merge[merge]

  Chat -.-> Park
  Park --> Fix & New & Upd & Cln
  New --> Spec --> Plan --> Build
  Fix --> Build
  Upd --> Plan
  Cln --> Plan
  Build --> Ship --> Merge
```

1. **Dev skill** — `heman-dev`: Chat, Park/Promote, Hygiene, wait-words, Craft, spec, ship, Karpathy craft (`skills/heman-dev/references/`).
2. **Extra skills** — under `skills/extras/` (idea-refine, doubt, slices, security, UI/a11y/perf, heman-design). Deepen a phase; do **not** replace `heman-dev`.
3. **Situational** — under `skills/situational/` (code-review, RCA, career, …).
4. **Human scale** — `humanizer` (`/humanizer` only).
5. **Loop references** — repo-root `references/` checklists Craft may cite.

During a build, tasks that do not share files and do not depend on each other run together, at most four at a time. High-risk tasks stay on the parent.

## What you say

| You are here | You say |
|---|---|
| Just talking | `chat`, `ask`, or `explain` |
| Parked, lane not chosen | `hotfix`, `feature`, `update`, or `cleanup` |
| Questions still open | Answer them. The spec is not proposed yet. |
| Spec is proposed | `specs approved` |
| Plan is written | `plan approved` or `let's build` |
| Build or hotfix is done | `ship` |
| Pull request is open | `merge` (`continue`, `merge it`, `land it`) |
| Tree is dirty or behind | `sync main` |
| Any time | `where are we` |

`approved` or `go` alone is not a gate. Ask which one.

## What you see

Every coding reply ends with the path. Finished gates have a tick. The word you say is the large green line. Steps still ahead stay plain.

**New** · `wip/482913`

- ✅ Parked
- ✅ Spec proposed

### 🟢 **Next:** say `specs approved`

- Plan
- Build
- Ship
- Merge

## What you can run

`heman-dev` is the only coding orchestrator. Karpathy craft loads with that skill. Checklists in `references/` are not separate skills.

```mermaid
flowchart LR
  subgraph core [Core]
    HD[heman-dev]
  end
  subgraph extras [skills/extras]
    IR[idea-refine]
    CE[context-engineering]
    DD[doubt-driven-development]
    II[incremental-implementation]
    SEC[security-and-hardening]
    UI[frontend-ui-engineering]
    A11Y[accessibility-engineering]
    PERF[performance-optimization]
    DES[heman-design]
  end
  subgraph situational [skills/situational]
    CR[code-review]
    RCA[incident-rca]
    more[...]
  end
  subgraph human [skills/human]
    HZ[humanizer]
  end
  extras -.-> HD
  situational -.->|other jobs| HD
```

**Extra skills** (phase deepeners): `idea-refine`, `context-engineering`, `doubt-driven-development`, `incremental-implementation`, `security-and-hardening`, `frontend-ui-engineering`, `accessibility-engineering`, `performance-optimization`, `heman-design` (`/heman-design`).

**Human scale:** type `/humanizer`. It does not run during the dev loop unless you name a file (`update dev of <thing>`).

## Install

From this clone, symlink every product skill by **flat** name into Cursor and Claude Code. Do **not** install Karpathy into `~/.cursor/rules/` — craft lives inside `heman-dev`.

```bash
ROOT="$HOME/Desktop/Heman_Projects/heman-skills"
mkdir -p "$HOME/.cursor/skills" "$HOME/.claude/skills"

link_skill() {
  local name="$1" src="$2"
  ln -sfn "$src" "$HOME/.cursor/skills/$name"
  ln -sfn "$src" "$HOME/.claude/skills/$name"
}

link_skill heman-dev "$ROOT/skills/heman-dev"
for d in "$ROOT/skills/extras"/* "$ROOT/skills/situational"/* "$ROOT/skills/human"/*; do
  [ -d "$d" ] && [ -f "$d/SKILL.md" ] || continue
  link_skill "$(basename "$d")" "$d"
done
```

Do not symlink `archive/plan-and-loop`. After linking, type `/heman-design` or `/humanizer` when you want those slash skills.

## Still ahead

Tracked in [docs/backlog.md](docs/backlog.md).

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
