# Heman Skills

Himanshu’s **one private pack** for agent skills. [Source](https://github.com/hadhwaryu/heman-skills).

`heman-dev` owns coding on onboarded repos (lanes, Craft, spec, ship, Karpathy inside the skill). Situational skills cover non-coding jobs. Do not run archived `plan-and-loop` or Addy `/plan` / `/build` beside `heman-dev`. Former [heman-agent-skills](https://github.com/hadhwaryu/heman-agent-skills) is retired (stub only).

**Extra skills** deepen one coding phase only; they never replace `heman-dev`.

**Human scale** is `/humanizer` only — not a heman-dev extra.

Each skill folder has a short `README.md` card (use when / not for / invoke). Agents still follow `SKILL.md`.

## Catalog

### Core

| Skill | What it does |
|---|---|
| [heman-dev](skills/heman-dev/) | Coding orchestrator: lanes, wait-words, Craft, spec, ship, Karpathy |

### Extras — `skills/extras/`

| Skill | What it does |
|---|---|
| [idea-refine](skills/extras/idea-refine/) | Sharpen a vague idea before the spec (grill mode) |
| [context-engineering](skills/extras/context-engineering/) | Fix cold sessions and invented patterns |
| [doubt-driven-development](skills/extras/doubt-driven-development/) | Adversarial review of a non-trivial claim |
| [incremental-implementation](skills/extras/incremental-implementation/) | Thin, verifiable implementation slices |
| [test-driven-development](skills/extras/test-driven-development/) | Red-green slices at agreed test seams |
| [debugging-and-error-recovery](skills/extras/debugging-and-error-recovery/) | Tight-loop diagnosis before the fix |
| [code-simplification](skills/extras/code-simplification/) | Shrink a correct but noisy diff |
| [api-and-interface-design](skills/extras/api-and-interface-design/) | Deep modules / stable public seams |
| [domain-modeling](skills/extras/domain-modeling/) | Shared glossary / ubiquitous language |
| [security-and-hardening](skills/extras/security-and-hardening/) | OWASP-depth hardening pass |
| [frontend-ui-engineering](skills/extras/frontend-ui-engineering/) | Production UI quality (+ React craft) |
| [browser-testing-with-devtools](skills/extras/browser-testing-with-devtools/) | Live browser confirmation of UI paths |
| [accessibility-engineering](skills/extras/accessibility-engineering/) | WCAG 2.2 AA audit and fix |
| [performance-optimization](skills/extras/performance-optimization/) | Speed, CWV, query bottlenecks |
| [heman-design](skills/extras/heman-design/) | One-shot desk/product design (`/heman-design` only) |

Section index: [skills/extras/README.md](skills/extras/README.md).

### Situational — `skills/situational/`

| Skill | What it does |
|---|---|
| [architecture-review](skills/situational/architecture-review/) | Scored design / architecture review |
| [code-review](skills/situational/code-review/) | Diff / PR review with ranked findings |
| [exec-summary](skills/situational/exec-summary/) | One-page brief for leadership |
| [handoff](skills/situational/handoff/) | Compact brief so another agent can continue |
| [incident-rca](skills/situational/incident-rca/) | Blameless RCA from raw incident material |
| [linkedin-profile-writer](skills/situational/linkedin-profile-writer/) | LinkedIn profile for a 6-second skim |
| [meeting-followup](skills/situational/meeting-followup/) | Recap, owners, sendable follow-up email |
| [migration-runbook](skills/situational/migration-runbook/) | Phased migration with rollback and gates |
| [prototype](skills/situational/prototype/) | Throwaway spike to answer a design question |
| [star-story-bank](skills/situational/star-story-bank/) | STAR interview stories |
| [tech-doc](skills/situational/tech-doc/) | Structured tech docs, optional PDF |

Section index: [skills/situational/README.md](skills/situational/README.md).

### Human — `skills/human/`

| Skill | What it does |
|---|---|
| [humanizer](skills/human/humanizer/) | De-AI prose (`/humanizer` only) |

Section index: [skills/human/README.md](skills/human/README.md).

### Also in the repo

| Path | Role |
|---|---|
| `references/` | Shared Craft checklists (DoD, testing, security, perf, a11y) |
| `archive/plan-and-loop/` | Not installed; forbidden beside `heman-dev` on onboarded repos |

## Sections

| Section | Path | Role |
|---|---|---|
| Core | `skills/heman-dev/` | Only coding orchestrator |
| Extras | `skills/extras/<name>/` | Deepen one coding phase |
| Situational | `skills/situational/<name>/` | Reviews, RCA, career, office-style jobs |
| Human | `skills/human/<name>/` | `/humanizer` only |

## How a coding chat moves

A question stays in Chat: no branch, no edits. A new Agent window with coding intent Parks and asks which lane — look at the green **Next** line. Work stays in the current checkout on a normal branch. A feature uses `wip/<6-digit id>` through the interview and the proposed spec. `feat/<slug>` is created only when you say `specs approved`.

```mermaid
flowchart LR
  Chat["Chat<br/>no branch"]
  Park["Park<br/>pick a lane"]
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

During a build, disjoint tasks run together (at most four). High-risk tasks stay on the parent.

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

## Install

Symlink every product skill by **flat** name into Cursor and Claude Code. Do **not** install Karpathy into `~/.cursor/rules/` — craft lives inside `heman-dev`.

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
