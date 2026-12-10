# Architecture

_Last updated: 2026-11-28 (skill README cards)_

## What this is

**heman-skills** is Himanshu’s **one private skills pack**: the `heman-dev` coding skill (gates, lanes, Craft, spec, ship, and Karpathy craft inside that skill), sectioned extras / situational / human skills, and shared Craft checklists under `references/`. It is not a runnable application. Former sibling heman-agent-skills is retired (stub only; situational skills live here under `skills/situational/`).

`humanizer` is a separate **Human scale** (`skills/human/humanizer/`, `/humanizer` only). It does not join the dev loop. It rewrites a dev-scale file only when the user names it.

## How it works

Agents discover skills by flat name (symlinked into `~/.cursor/skills` / `~/.claude/skills` from section paths). On an onboarded product repo, `heman-dev` owns lanes and wait-words; extras may be read during a matching phase but must not replace the loop. Karpathy craft is loaded with `heman-dev` (not installed as a Cursor always-on rule).

```mermaid
flowchart TB
  subgraph install [Install]
    R[heman-skills repo]
    R --> S["~/.cursor/skills/* flat names"]
    R --> C["~/.claude/skills/* flat names"]
  end

  subgraph loop [Coding loop on an onboarded product repo]
    Chat[Chat / ask — no branch]
    Park[Park — pick a lane]
    Fix[fix/slug]
    New[New: wip through spec]
    Upd[update/slug]
    Cln[refactor/slug]
    SpecGate[specs approved → feat/slug + plan]
    PlanGate[plan approved / let's build]
    Craft[Craft + fan-out of disjoint tasks]
    Ship[ship → PR]
    Merge[merge]
    Chat -.-> Park
    Park --> Fix & New & Upd & Cln
    New --> SpecGate --> PlanGate --> Craft
    Fix --> Craft
    Upd --> PlanGate
    Cln --> PlanGate
    Craft --> Ship --> Merge
  end

  S --> Chat
```

```mermaid
flowchart LR
  subgraph core [Core]
    HD[heman-dev]
  end
  subgraph extras [skills/extras]
    IR[idea-refine]
    CE[context-engineering]
    DDD[doubt-driven-development]
    II[incremental-implementation]
    TDD[test-driven-development]
    DBG[debugging-and-error-recovery]
    SEC[security-and-hardening]
    UI[frontend-ui-engineering]
    A11Y[accessibility-engineering]
    PERF[performance-optimization]
    DES[heman-design]
    moreX[api domain simplify browser…]
  end
  subgraph situational [skills/situational]
    CR[code-review]
    AR[architecture-review]
    HO[handoff]
    PR[prototype]
    more[...]
  end
  subgraph refs [references/]
    DoD[definition-of-done]
    TP[testing-patterns]
    SC[security-checklist]
    PC[performance-checklist]
    AC[accessibility-checklist]
  end
  subgraph human [skills/human]
    HZ[humanizer]
  end
  extras -.->|read in phase| HD
  refs -.->|Craft cites| HD
  situational -.->|other jobs| HD
```

## Modules

| Path | Responsibility |
|---|---|
| `skills/heman-dev/` | Orchestrator: Chat, Park/Promote, Hygiene, current-checkout branches, lanes, wait-words, Craft, fan-out; embeds spec, ship, Karpathy under `references/` |
| `skills/extras/*` | Phase deepeners (idea-refine, context, doubt, incremental, TDD, debugging, simplify, API/domain, security, UI/browser, a11y, perf, heman-design) |
| `skills/situational/*` | Non-coding jobs (review, RCA, career, meeting, tech-doc, handoff, prototype, …) |
| `skills/human/humanizer/` | Human scale: `/humanizer` only |
| `skills/**/README.md` | Human-facing cards (use when / not for / invoke); section indexes under `extras/`, `situational/`, `human/`; agents still follow `SKILL.md` |
| `archive/plan-and-loop/` | Archived; not installed; forbidden beside heman-dev on onboarded repos |
| `references/` | Shared Craft checklists (DoD, testing, security, perf, a11y) |
| `docs/` | Kit docs for this repo |
| `.cursor/` | Hooks, plan format, workflow rules, Bugbot config |

## External services

| Service | Used for | Env vars (names only) |
|---|---|---|
| GitHub (`hadhwaryu/heman-skills`) | Source of truth, PRs | none in-repo |
| Cursor / Claude Code | Skill consumption via local symlinks | none in-repo |

No runtime APIs, databases, or deploy targets.

## Tech debt (highest risk first)

| Item | Where | Risk | Notes |
|---|---|---|---|
| Coverage floor red on `main` | `.github/workflows/ci.yml` | Med | Hook coverage vs COV_MIN — separate test PR |
| Dual symlink targets | `~/.cursor/skills` and `~/.claude/skills` | Low | Install must keep both |
| Optional community pins | — | Low | Out of scope for unified pack; later feature |
| Legacy `rules/karpathy-guidelines.mdc` | `rules/` | Low | Superseded by heman-dev references; not installed |

## Refactor roadmap

Proposal only. Do not drive-by in unrelated PRs.

### Target layout

```
heman-skills/
  skills/heman-dev/     # core coding skill + references/{spec,ship,karpathy}
  skills/extras/        # phase deepeners
  skills/situational/   # non-coding jobs
  skills/human/         # humanizer
  archive/              # not installed
  references/           # shared Craft checklists
  docs/
  .cursor/
  tests/
  .github/
```

### Module boundaries (keep)

| Boundary | Owns | Must not |
|---|---|---|
| Core (`heman-dev`) | Lanes, wait-words, Craft, gates, spec, ship, Karpathy craft | Be replaced by a specialist or plan-and-loop |
| Extras (`skills/extras/`) | Deepen one phase only | Own branching, spec/ship, or the loop |
| Situational (`skills/situational/`) | Non-coding jobs | Replace heman-dev on onboarded coding work |
| `references/` | Shared checklists | Duplicate long copies inside every skill |
| Human scale (`skills/human/humanizer/`) | Prose rewrite on `/humanizer` | Join heman-dev lanes or extras |

## Decisions

<!-- Append-only, newest last. -->
2026-11-24 · Stack treated as `other` (docs/skills pack, not python/node app) · No application runtime; kit flags omit `--web` / `--deploy` · Alternatives: pretend Node/Python just for CI — rejected as misleading.
2026-11-24 · Coding orchestration stays in this repo; non-coding jobs stay in heman-agent-skills · Keep packs separable · Alternatives: one mega-skills repo — rejected per README split.
2026-11-24 · New feature lane defers `feat/<slug>` until `specs approved` · Slug locked; branch cut from fresh main · Alternatives: Promote to feat at lane start — superseded by PR #5.
2026-11-24 · Each coding chat gets a linked worktree and a 6-digit random `wip/` id; `feat/<slug>` is still created only on `specs approved`, inside that worktree. Disjoint build tasks fan out to at most 4 subagents; gates stay single-threaded. · Alternatives: unique branch in the shared checkout (still one working tree); fan-out during spec/ship (races the wait-words).
2026-11-27 · Drop linked worktrees from `heman-dev`. Coding stays in the current checkout on a normal branch; Park asks which lane; the green **Next** status block is the user-facing step. · Alternatives: keep Isolate for multi-chat safety — rejected as too confusing for the operator.
2026-11-25 · `humanizer` is a separate human scale, invoked only by `/humanizer`. It is not a heman-dev extra. It rewrites a dev-scale file only when the user names the target. · Alternatives: fold it into heman-dev extras — rejected; put it only in heman-agent-skills — rejected because this pack should hold the slash skill beside the dev scale, still unwired.
2026-11-28 · One private unified pack in heman-skills; section dirs; heman-dev embeds spec, ship, and Karpathy (no Cursor rules install); situational absorbed; plan-and-loop archived; heman-agent-skills stubbed · Alternatives: keep two repos; keep always-on Karpathy rule — rejected per unified-skills-pack spec (option A).
2026-11-29 · Famous phase skills adapted in-pack (extras + handoff/prototype); heman-dev Extra skills table wired; no second orchestrator · Alternatives: `npx skills add` upstream only — rejected so the pack stays one voice with banners/tests.

## Heman Dev v3 runtime

The core skill routes natural language and approval gates to three small CLI
modules. `session.py` owns Git workspace setup, the session journal and state
transitions. `cleanup.py` retrieves GitHub evidence and checks branch identity
before retiring local and remote resources. `install.py` validates and links the
same skill catalog to the three host paths.

The common Git directory is the repository-local state root and remains
available across linked worktrees. Each session owns one journal and workspace.
GitHub attestation uses the submitted head to verify squash and rebase merges,
where a simple ancestry check cannot prove that the PR landed. Keep merge
eligibility and human review in the host workflow.
