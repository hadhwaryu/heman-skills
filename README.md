# Heman Skills

The coding pack for agent work on onboarded repos. [Source](https://github.com/hadhwaryu/heman-skills).

Non-coding jobs (reviews, RCA, career, office docs) live in [heman-agent-skills](https://github.com/hadhwaryu/heman-agent-skills). On an onboarded repo, `heman-dev` owns the loop. Do not run `plan-and-loop` or Addy `/plan` / `/build` beside it.

## How a coding chat moves

A question stays in Chat: no branch, no worktree, no edits. A new Agent window with coding intent parks in its own git worktree on `wip/` plus a 6-digit random id, so two chats do not share a checkout. You name the lane. A feature stays on that `wip/` through the interview and the proposed spec. `feat/<slug>` is created only when you say `specs approved`, inside the same worktree.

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

1. **Karpathy** — always-on craft (`rules/karpathy-guidelines.mdc` → `~/.cursor/rules/`).
2. **Dev loop** — `heman-dev` (+ `spec` + `ship`): Chat, Park/Promote, Hygiene, wait-words, Craft.
3. **Extra skills you can run while coding** — e.g. `idea-refine`, `doubt-driven-development`, `incremental-implementation`, `context-engineering`, `security-and-hardening`, UI/a11y/performance, **`heman-design`** (`/heman-design` one-shot desk visual pass). They deepen a phase; they do **not** replace `heman-dev`.
4. **Human scale** — `humanizer` (`/humanizer` only). Rewrites prose you paste, or a file you name. Separate from the dev loop. It does not edit the dev scale unless you say `update dev of <thing>` or give a path.
5. **Loop references** — `references/` checklists Craft may cite.
During a build, tasks that do not share files and do not depend on each other run together, at most four at a time. High-risk tasks stay on the parent. `sync main` leaves a `wip/` that was never pushed, including another chat's park.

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

While the interview is open, only Parked is ticked, and the green line is **answer the questions**. A spec written with no worktree yet does not tick Parked and does not invent a `wip/` id.

## What you can run

`heman-dev` is the orchestrator. The others deepen one phase. Karpathy (`rules/karpathy-guidelines.mdc`) is always on as a Cursor rule. Checklists in `references/` (done, testing, security, performance, accessibility) are cited from Craft. They are not separate skills.

```mermaid
flowchart LR
  subgraph core [The loop]
    HD[heman-dev]
    SP[spec]
    SH[ship]
  end
  subgraph phase [One phase, when that is the job]
    IR[idea-refine]
    CE[context-engineering]
    DD[doubt-driven-development]
    II[incremental-implementation]
    SEC[security-and-hardening]
    UI[frontend-ui-engineering]
    A11Y[accessibility-engineering]
    PERF[performance-optimization]
    DES["heman-design<br/>only when you name it"]
  end
  HD --> SP
  HD --> SH
  phase -.-> HD
```

Then type `/heman-design` in a coding chat.

**humanizer (human scale, slash-only):**

```bash
ln -sfn "$ROOT/humanizer" "$HOME/.cursor/skills/humanizer"
ln -sfn "$ROOT/humanizer" "$HOME/.claude/skills/humanizer"
```

Then type `/humanizer`. It does not run during the dev loop. To rewrite one dev file, say `update dev of <thing>` in that same request.

## heman-dev flow
| Skill | Use it when |
|---|---|
| `heman-dev` | Any coding chat. Lanes, worktrees, wait-words, Craft. |
| `spec` | The shape of `docs/features/<slug>.md`. The gates stay in `heman-dev`. |
| `ship` | Tests, docs, commit, push, pull request. |
| `idea-refine` | The ask is still a vibe, before the spec interview. |
| `context-engineering` | A cold session, or the agent starts inventing patterns. |
| `doubt-driven-development` | A non-trivial claim needs a fresh adversary. |
| `incremental-implementation` | A slice is about to become a wide dump. |
| `security-and-hardening` | The job is an OWASP pass, not the everyday floor. |
| `frontend-ui-engineering` | Production UI is the job. |
| `accessibility-engineering` | A WCAG audit or remediation. |
| `performance-optimization` | Speed is the job. |
| `heman-design` | You type `/heman-design`. One desk or product pass. It does not load on ordinary CSS edits. |

## Install

From this clone, link the loop into both Cursor and Claude Code:

```bash
ROOT="$HOME/Desktop/Heman_Projects/heman-skills"
for s in heman-dev spec ship; do
  ln -sfn "$ROOT/skills/$s" "$HOME/.cursor/skills/$s"
  ln -sfn "$ROOT/skills/$s" "$HOME/.claude/skills/$s"
done

mkdir -p "$HOME/.cursor/rules"
ln -sfn "$ROOT/rules/karpathy-guidelines.mdc" \
  "$HOME/.cursor/rules/karpathy-guidelines.mdc"
```

Link any other folder under `skills/` the same way when you want it by name. `heman-design` is one of those. After the link, type `/heman-design`.

## Still ahead

Tracked in [docs/backlog.md](docs/backlog.md). Next, in that order:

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
- Hook tests so CI meets the coverage floor of 79. The floor stays. The tests job is red until those lines are covered.
- Procedure tests for the Chat rule and the Craft section.
- Delete the empty skill folders left from an older layout.
- Rename the old "Ami" banner inside the specialist skills.
- Write down which tools the accessibility and idea-refine scripts expect.
