# Heman Skills

![Heman Skills, from problem framing to shipping](docs/portfolio-banner.svg)

[Heman Dev](skills/heman-dev/README.md) takes a repository change from a request
to a reviewed pull request in Codex, Claude Code or Cursor. It keeps each coding
job in its own Git worktree. Ask “Where are we?” to check progress without
changing files.

[Install](#install) · [Workflow](#engineering-workflow) · [Catalog](#catalog) · [Review and merge](#review-and-merge) · [CI](https://github.com/hadhwaryu/heman-skills/actions/workflows/ci.yml)

## Catalog

This unified pack includes the former `heman-agent-skills` collection. Open a
skill card for examples and a link to the instructions the agent follows.

### Mine

| Skill | What it does |
|---|---|
| [heman-dev](skills/heman-dev/README.md) | Choose a lane, plan, build, verify, and ship with approval gates |
| [heman-design](skills/extras/heman-design/README.md) | Improve the active interface with Impeccable and, when appropriate, Hallmark |
| [heman-readme-engineering](skills/extras/heman-readme-engineering/README.md) | Audit, refresh or create a README with README Engineering v2 |

### Extras — `skills/extras/`

**Extra skills** deepen a phase of the engineering workflow.

| Skill | What it does |
|---|---|
| [idea-refine](skills/extras/idea-refine/README.md) | Sharpen a vague idea before the spec (grill mode) |
| [context-engineering](skills/extras/context-engineering/README.md) | Fix cold sessions and invented patterns |
| [doubt-driven-development](skills/extras/doubt-driven-development/README.md) | Adversarial review of a non-trivial claim |
| [incremental-implementation](skills/extras/incremental-implementation/README.md) | Thin, verifiable implementation slices |
| [test-driven-development](skills/extras/test-driven-development/README.md) | Red-green slices at agreed test seams |
| [debugging-and-error-recovery](skills/extras/debugging-and-error-recovery/README.md) | Tight-loop diagnosis before the fix |
| [code-simplification](skills/extras/code-simplification/README.md) | Shrink a correct but noisy diff |
| [api-and-interface-design](skills/extras/api-and-interface-design/README.md) | Deep modules / stable public seams |
| [domain-modeling](skills/extras/domain-modeling/README.md) | Shared glossary / ubiquitous language |
| [security-and-hardening](skills/extras/security-and-hardening/README.md) | OWASP-depth hardening pass |
| [frontend-ui-engineering](skills/extras/frontend-ui-engineering/README.md) | Production UI quality (+ React craft) |
| [browser-testing-with-devtools](skills/extras/browser-testing-with-devtools/README.md) | Live browser confirmation of UI paths |
| [accessibility-engineering](skills/extras/accessibility-engineering/README.md) | WCAG 2.2 AA audit and fix |
| [performance-optimization](skills/extras/performance-optimization/README.md) | Speed, CWV, query bottlenecks |
| [readme-engineering](skills/extras/readme-engineering/README.md) | Evidence-based README generation, visuals and validation |
| [project-showcase](skills/extras/project-showcase/README.md) | Interactive local project sites from verified repository examples |

Section index: [skills/extras/README.md](skills/extras/README.md).

### Situational — `skills/situational/`

| Skill | What it does |
|---|---|
| [architecture-review](skills/situational/architecture-review/README.md) | Scored design / architecture review |
| [code-review](skills/situational/code-review/README.md) | Diff / PR review with ranked findings |
| [exec-summary](skills/situational/exec-summary/README.md) | One-page brief for leadership |
| [handoff](skills/situational/handoff/README.md) | Compact brief so another agent can continue |
| [incident-rca](skills/situational/incident-rca/README.md) | Blameless RCA from raw incident material |
| [linkedin-profile-writer](skills/situational/linkedin-profile-writer/README.md) | LinkedIn profile for a 6-second skim |
| [meeting-followup](skills/situational/meeting-followup/README.md) | Recap, owners, sendable follow-up email |
| [migration-runbook](skills/situational/migration-runbook/README.md) | Phased migration with rollback and gates |
| [prototype](skills/situational/prototype/README.md) | Throwaway spike to answer a design question |
| [star-story-bank](skills/situational/star-story-bank/README.md) | STAR interview stories |
| [tech-doc](skills/situational/tech-doc/README.md) | Structured tech docs, optional PDF |

Section index: [skills/situational/README.md](skills/situational/README.md).

### Human — `skills/human/`

**Human scale** includes intentional prose editing and on-demand architecture visuals.

| Skill | What it does |
|---|---|
| [humanizer](skills/human/humanizer/README.md) | Edit prose to preserve the writer’s voice (`/humanizer` only) |
| [Archify](skills/human/archify/README.md) | Explore one runtime flow with `/archify slice <flow>` or map the whole repository with `/archify project` |

Section index: [skills/human/README.md](skills/human/README.md).

### Also in the repo

| Path | Role |
|---|---|
| `references/` | Shared Craft checklists (DoD, testing, security, perf, a11y) |
| `archive/plan-and-loop/` | Not installed; forbidden beside `heman-dev` on onboarded repos |

## Engineering workflow

Start with a request in your own words. Heman Dev uses the request and any
recorded session state to select the lane or continue at the current gate.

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

Discussion, reviews, and status checks can run read-only. Coding lanes reuse an
isolated host workspace or create a session-owned Git worktree.

| Task | Example |
| --- | --- |
| Feature | “Feature: add offline search.” Review the spec, say `specs approved`, then approve the plan. |
| Hotfix | “Hotfix: fix startup with an empty cache.” Reproduce, write the failing test and verify the minimal patch. |
| Update | “Update the cache expiry policy.” Approve the impact plan before work begins. |
| Cleanup | “Cleanup: simplify the cache adapter.” Approve a plan beginning with characterization tests. |
| Status | “Where are we?” Read the current phase and any blockers. |
| Ship | “Ship it.” Verify, review, and open a PR. |
| Resume | “Resume offline search.” Recover the recorded session and continue at its current gate. |
| Merge | “Merge PR 42 after required checks.” Confirm authorization and eligibility, then verify the merge and clean up. |

### Progress updates

Examples from the [progress guide](skills/heman-dev/SKILL.md#progress-updates)

_**Heman Dev · Build** — Implementing the changes._

_**Heman Dev · Verify** — Running the tests._

The whole line is italic. The phase label stays bold. Clients that support
inline color can use soft mint when contrast is sufficient.

Use `sync main` to refresh remote refs. See the [workspace guide](skills/heman-dev/references/workspace.md)
for session commands and [operations](docs/operations.md) for recovery.

## Review and merge

Heman Dev 3.2 requires [independent review](skills/heman-dev/references/independent-review.md)
before shipping and merging every change. A new commit or a changed target
requires a fresh review. Bugbot is optional and may consume Cursor usage.

Interactive delivery is the default. This repository uses human-controlled
merges. The [delivery policy](skills/heman-dev/references/autonomous-delivery.md)
explains which actions a bounded grant can cover. See the
[V3.1 pilot results](docs/features/autonomous-delivery-v31.md#native-organization-pilot)
and [automation guide](automation/README.md) for merge queues and remediation.

## Install

Use Python 3.10+ and Git. If you have an unfinished v2 job, follow the
[migration guide](docs/migration-v3.md) before switching checkouts.
Run these commands from a stable checkout you trust.

```bash
python3 skills/heman-dev/scripts/install.py install
python3 skills/heman-dev/scripts/install.py doctor
```

Use `--agent codex`, `--agent claude`, or `--agent cursor` to select targets.
The installer creates flat skill links under `~/.agents/skills`,
`~/.claude/skills`, and `~/.cursor/skills`. Existing conflicting paths are
reported and left alone. Doctor checks the local filesystem and metadata.
For Codex-wide use, put “Use `heman-dev` for repository coding tasks,
including direct specialist requests such as `impeccable`. Apply the specialist
inside the current phase and keep reviews read-only.”
in your user-level `~/.codex/AGENTS.md`. Use a repository’s `AGENTS.md` for
a project-specific default. Say what you want in plain language or invoke
`$heman-dev` explicitly. Install from a checkout you keep updated so the
linked skill follows that checkout.

Use the same instruction in Claude Code user memory or Cursor user rules
where available. Skill links alone do not configure automatic routing.
Install external specialists separately. The lead decides when to split work
and reports actual assignments. See the [coordination guide](skills/heman-dev/references/agent-orchestration.md).

Use the [behavior cases](skills/heman-dev/evals/README.md)
to check how your client handles approvals.

### Codex freshness checks

For automatic checks in existing Codex conversations, add this instruction
to `~/.codex/AGENTS.md` alongside your existing workflow rules. The installer
leaves that file alone. Replace any previous freshness block.

> At the start of each repository turn, including read-only follow-ups,
> silently check heman-dev. Before using a specialist, do the same for it.
> Use the trusted SKILL.md path selected by the host for this workspace.
> Never assume a default installation or substitute another copy.
>
> Check each file once per turn using local SHA-256. Reuse a global check
> only for the same selected file. Compare its resolved path and digest
> with the last loaded pair in this chat. If missing or changed, or if the
> instructions fell out of context, read the full file before applying it.
> Otherwise reuse the loaded guidance.
>
> For previously loaded files, compare before displaying content. Return
> only the resolved path and digest first, or guard the read with an explicit
> comparison against that file's last loaded pair. When guidance is in context,
> never pair a checksum with an unconditional read. Track each file separately because
> a changed parent does not invalidate an unchanged child. If the parent still
> links to the same child, check its digest and reuse matching guidance.
>
> Before relying on referenced guidance, including nested references,
> check each applicable trusted local file independently by the same rule,
> even if SKILL.md is unchanged. Resolve relative links from the referring
> file. Follow only the current instructions and skip obsolete references.
> Keep digests in context only. Use no network, cache files or progress
> messages. If a required path is ambiguous or unreadable, explain the
> impact and pause affected work.
>
> Preserve the task, branch, progress and approval scope.

This checks local files only. It depends on the client loading the global
instructions and may show a command in the activity log.

## Maintainer guides

[Architecture](docs/architecture.md) · [Security](docs/security.md) · [Operations](docs/operations.md) · [Backlog](docs/backlog.md)
