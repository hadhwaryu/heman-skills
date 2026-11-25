# Architecture

_Last updated: 2026-11-25_

## What this is

**heman-skills** is Himanshu’s coding pack for agent-assisted software work: the always-on Karpathy craft rule, the `heman-dev` gate loop (`spec` / `ship`), optional specialist skills that deepen a phase, and shared Craft checklists under `references/`. It is not a runnable application. Sibling pack [heman-agent-skills](https://github.com/hadhwaryu/heman-agent-skills) holds non-coding jobs (reviews, RCA, career, office docs, etc.).

`humanizer` is a separate **Human scale** in this repo (`skills/humanizer/`, `/humanizer` only). It does not join the dev loop. It rewrites a dev-scale file only when the user names it.

## How it works

Agents discover skills by name (symlinked into `~/.cursor/skills` / `~/.claude/skills`). On an onboarded product repo, `heman-dev` owns lanes and wait-words; specialists may be read during a matching phase but must not replace the loop. Karpathy lives as a Cursor rule and is always on.

```mermaid
flowchart TB
  subgraph install [Install]
    R[heman-skills repo]
    R --> S["~/.cursor/skills/*"]
    R --> C["~/.claude/skills/*"]
    R --> K["~/.cursor/rules/karpathy-guidelines.mdc"]
  end

  subgraph loop [Coding loop on an onboarded product repo]
    Chat[Chat / ask — no branch]
    Park[Park worktree wip/random]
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
  K -.-> Craft
```

```mermaid
flowchart LR
  subgraph core [Core — always the loop]
    HD[heman-dev]
    SP[spec]
    SH[ship]
  end
  subgraph extras [Extras — deepen a phase only]
    IR[idea-refine]
    CE[context-engineering]
    DDD[doubt-driven-development]
    II[incremental-implementation]
    SEC[security-and-hardening]
    UI[frontend-ui-engineering]
    A11Y[accessibility-engineering]
    PERF[performance-optimization]
  end
  subgraph refs [references/]
    DoD[definition-of-done]
    TP[testing-patterns]
    SC[security-checklist]
    PC[performance-checklist]
    AC[accessibility-checklist]
  end
  subgraph human [Human scale — /humanizer only]
    HZ[humanizer]
  end
  HD --> SP
  HD --> SH
  extras -.->|read in phase| HD
  refs -.->|Craft cites| HD
```

## Modules

| Path | Responsibility |
|---|---|
| `skills/heman-dev/` | Orchestrator: Chat, Isolate (worktree + random wip), Park/Promote, Hygiene, New/Fix/Update/Cleanup, wait-words, Craft, build fan-out |
| `skills/spec/` | Spec interview shape and `docs/features/<slug>.md` writing (gates stay in heman-dev) |
| `skills/ship/` | Verify → docs → commit → push → PR |
| `skills/idea-refine/` | Pre-spec ideation when the ask is still a vibe |
| `skills/context-engineering/` | Session context hygiene when quality drops |
| `skills/doubt-driven-development/` | Fresh-context adversarial review for non-trivial claims |
| `skills/incremental-implementation/` | Thin vertical slice detail |
| `skills/security-and-hardening/` | Deep hardening / OWASP specialist |
| `skills/frontend-ui-engineering/` | Production UI specialist |
| `skills/accessibility-engineering/` | WCAG audit/remediation (+ `scripts/audit-a11y.sh`) |
| `skills/performance-optimization/` | Perf specialist (+ patterns under its `references/`) |
| `skills/humanizer/` | Human scale: prose rewrite on `/humanizer` only. Not a dev-loop extra. Edits a dev-scale file only when the user names it (`update dev of <thing>` or a path) |
| `rules/karpathy-guidelines.mdc` | Always-on craft floor (think / simple / surgical / goal-driven) |
| `references/` | Shared Craft checklists (DoD, testing, security, perf, a11y) |
| `docs/` | Kit docs for *this* repo (architecture, security, ops, backlog, features) |
| `.cursor/` | Hooks, plan format, workflow rules, Bugbot config (from onboard kit) |

Empty dirs under `skills/` with no `SKILL.md` (stubs left from an older layout): `ami/`, `api-and-interface-design/`, `browser-testing-with-devtools/`, `code-review-and-quality/`, `code-simplification/`, `debugging-and-error-recovery/`, `test-driven-development/` — treat as debt, not product.

## External services

| Service | Used for | Env vars (names only) |
|---|---|---|
| GitHub (`hadhwaryu/heman-skills`) | Source of truth, PRs | none in-repo |
| Cursor / Claude Code | Skill + rule consumption via local symlinks | none in-repo |

No runtime APIs, databases, or deploy targets. [VERIFY] whether any specialist script expects tools on PATH (e.g. axe/pa11y) — document in operations when confirmed.

## Tech debt (highest risk first)

| Item | Where | Risk | Notes |
|---|---|---|---|
| Empty skill stub directories | `skills/{ami,api-and-interface-design,…}/` | Med | Confusing inventory; remove or fill in a dedicated cleanup |
| README | `README.md` | Low | Flow and skill map shipped. Keep it aligned when a lane or wait-word changes. |
| Coverage floor red on `main` | `.github/workflows/ci.yml` | Med | Hygiene tests and CI exist. Hook coverage measures 70 against `COV_MIN` 79. Do not lower the floor. |
| Dual symlink targets | `~/.cursor/skills` and `~/.claude/skills` | Low | Easy to drift if only one side is updated; install docs must keep both |
| Naming “Ami Skills specialist” in extras | several `SKILL.md` banners | Low | Historical; clarify ownership in README/docs [VERIFY] |

## Refactor roadmap

Proposal only (onboarding E8). Do **not** move or delete code, or empty directories, in this PR — each step is its own later change, one change type per PR.

### Target layout

```
heman-skills/
  skills/           # product: one dir per skill, each with SKILL.md (+ optional scripts/references)
  rules/            # always-on Cursor rules (karpathy)
  references/       # shared Craft checklists cited by heman-dev
  docs/             # kit docs for this repo
  .cursor/          # hooks, workflow/plan rules, Bugbot (onboard kit)
  tests/            # hygiene / characterization (once E7 lands)
  .github/          # CI gates (once E9 lands)
```

Empty stub dirs under `skills/` (no `SKILL.md`) are **not** part of the target inventory — remove them in a dedicated cleanup PR, then keep the table in Modules in sync.

### Module boundaries (keep)

| Boundary | Owns | Must not |
|---|---|---|
| Core (`heman-dev`, `spec`, `ship`) | Lanes, wait-words, Craft, gates, verify→PR | Be replaced by a specialist |
| Extras (specialists under `skills/`) | Deepen one phase only | Own branching, spec/ship, or the loop |
| `rules/karpathy-guidelines.mdc` | Always-on craft floor | Live only inside a skill |
| `references/` | Shared checklists | Duplicate long copies inside every skill |
| Sibling `heman-agent-skills` | Non-coding jobs | Absorb coding orchestration |
| Human scale (`humanizer`) | Prose rewrite when the user types `/humanizer` | Join heman-dev lanes or extras; edit the dev scale unless the user names the file |

No runtime app modules. Scripts stay colocated under their skill (`scripts/`, skill-local `references/`).

### Steps (ordered; one change type each)

| # | Step | Change type | Status | Notes |
|---|---|---|---|---|
| 1 | Delete empty skill stub directories (`ami`, `api-and-interface-design`, `browser-testing-with-devtools`, `code-review-and-quality`, `code-simplification`, `debugging-and-error-recovery`, `test-driven-development`) | cleanup / refactor | todo | Single cleanup PR; update Modules + backlog when gone |
| 2 | Add CI + hygiene tests (skill inventory, no secrets, basic path checks) | behavior / tests + CI | partial | E7 (tests) and E9 (gates/CI) in flight on `chore/onboarding` — finish there or follow-up Tiny/Change; do not duplicate |
| 3 | Expand README with flow diagrams and skill-set explanation | docs | done | README has the lane diagram, the skill map, the status list, and the backlog that is still open |
| 4 | Optional: lint skill frontmatter (`name`, `description`) in CI | behavior / CI | todo | After step 2 baseline exists; ask before changing CI |
| 5 | Clarify “Ami Skills specialist” banner naming in extras | docs / tiny rename | todo | Historical banner in eight specialist `SKILL.md` files; pick heman-skills wording, keep orchestration sentence |

Out of scope for this roadmap: merging packs, moving specialists to/from `heman-agent-skills`, emptying or relocating `references/`, or drive-by refactors of `heman-dev` / `spec` / `ship` content.

## Decisions

<!-- Append-only, newest last. -->
2026-11-24 · Stack treated as `other` (docs/skills pack, not python/node app) · No application runtime; kit flags omit `--web` / `--deploy` · Alternatives: pretend Node/Python just for CI — rejected as misleading.
2026-11-24 · Coding orchestration stays in this repo; non-coding jobs stay in heman-agent-skills · Keep packs separable · Alternatives: one mega-skills repo — rejected per README split.
2026-11-24 · New feature lane defers `feat/<slug>` until `specs approved` · Slug locked; branch cut from fresh main · Alternatives: Promote to feat at lane start — superseded by PR #5.
2026-11-24 · Each coding chat gets a linked worktree and a 6-digit random `wip/` id; `feat/<slug>` is still created only on `specs approved`, inside that worktree. Disjoint build tasks fan out to at most 4 subagents; gates stay single-threaded. · Alternatives: unique branch in the shared checkout (still one working tree); fan-out during spec/ship (races the wait-words).
2026-11-25 · `humanizer` is a separate human scale, invoked only by `/humanizer`. It is not a heman-dev extra. It rewrites a dev-scale file only when the user names the target. · Alternatives: fold it into heman-dev extras — rejected; put it only in heman-agent-skills — rejected because this pack should hold the slash skill beside the dev scale, still unwired.
