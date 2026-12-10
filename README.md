# Heman Skills

![Project banner](docs/portfolio-banner.svg)

**A private skills toolkit for agent-assisted engineering. Start with `heman-dev` for the coding workflow, then load specialist skills for the phase or task at hand.**

[Catalog](#catalog) · [Engineering workflow](#engineering-workflow) · [Install](#install) · [CI](https://github.com/hadhwaryu/heman-skills/actions/workflows/ci.yml)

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

## Engineering workflow

```mermaid
flowchart LR
    Request["Choose a lane"] --> Plan["Plan or reproduce"]
    Plan --> Build["Implement and verify"]
    Build --> Ship["Review and ship"]

    classDef input fill:#dbeafe,stroke:#2563eb,color:#172554
    class Request input
    classDef process fill:#ccfbf1,stroke:#0f766e,color:#134e4a
    class Plan,Build process
    classDef result fill:#f3e8ff,stroke:#7e22ce,color:#3b0764
    class Ship result
```

Heman Dev v3 runs in Codex, Claude Code and Cursor. Use ordinary language or
name a lane. Discussion, reviews and audits can run read-only. Coding lanes reuse
an isolated host workspace or create a session-owned Git worktree.

| Task | Example |
| --- | --- |
| Feature | “Feature: add offline search.” Review the spec, say `specs approved`, then approve the plan. |
| Hotfix | “Hotfix: fix startup with an empty cache.” Reproduce, write the failing test and verify the minimal patch. |
| Update | “Update the cache expiry policy.” Approve the impact plan before work begins. |
| Cleanup | “Cleanup: simplify the cache adapter.” Approve a plan beginning with characterization tests. |
| Resume | “Resume offline search.” Recover the recorded session and continue at its current gate. |
| Merge | “Merge PR 42 after required checks.” Confirm authorization and eligibility, then verify the merge and clean up. |

Use `status` for the current phase, `ship` to verify and open a PR, and
`sync main` to refresh remote refs. See the [workspace guide](skills/heman-dev/references/workspace.md)
for session operations and the [migration guide](docs/migration-v3.md) for v2 sessions.

## Install

Run from a stable checkout:

```bash
python3 skills/heman-dev/scripts/install.py install
python3 skills/heman-dev/scripts/install.py doctor
```

Use `--agent codex`, `--agent claude`, or `--agent cursor` to select targets.
The installer creates flat skill links under `~/.agents/skills`,
`~/.claude/skills`, and `~/.cursor/skills`. Existing conflicting paths are
reported and left alone. Doctor checks the local filesystem and metadata.
Keep Karpathy craft scoped to heman-dev.

## Still ahead

Tracked in [docs/backlog.md](docs/backlog.md).
