# <picture><source media="(prefers-color-scheme: dark)" srcset="docs/images/wordmark-dark.svg"><img src="docs/images/wordmark-light.svg" width="100%" alt="Heman Skills"></picture>

<p align="center"><strong>Take a feature from a chat message to a reviewed pull request.</strong><br>
You approve the spec and plan. Heman Dev keeps the work in its own Git worktree.<br>
Codex, Claude Code and Cursor</p>

<p align="center"><a href="#install">Install</a> &nbsp; / &nbsp; <a href="#catalog">Skills</a> &nbsp; / &nbsp; <a href="#engineering-workflow">Workflow</a> &nbsp; / &nbsp; <a href="#review-and-merge">Review</a></p>

After [installation](#install), try this in a notes app repository.

```text
Heman Dev, add offline search.
```

<picture>
  <source media="(max-width: 640px)" srcset="docs/images/offline-search-mobile.svg">
  <img width="100%" src="docs/images/offline-search.svg" alt="Example feature. Add offline search, approve the spec and plan, build with tests, then request independent review and a pull request.">
</picture>

<details>
<summary><strong>Walk through the example</strong> — what to say and when the agent pauses</summary>

In this example, [Heman Dev](skills/heman-dev/README.md) helps you add search for saved notes.

1. **Decide what counts as offline.** Should search include unsynced notes? Answer the open questions and read the proposed spec before saying `specs approved`.
2. **Check the plan.** Look for a test that finds a saved note with the network disabled. Say `plan approved` when the scope is right.
3. **Follow the build.** The agent starts with a failing test. Ask “Where are we?” at any point to see progress without changing files.
4. **Request a pull request.** Say `ship` to start verification and independent review. If a check fails, fix it before publishing. Merging requires separate authorization.

</details>

## Catalog

### Mine

Try one of these prompts after installation.

| Skill | Example request |
|---|---|
| [heman-dev](skills/heman-dev/README.md) | “Feature: add offline search for saved notes.” |
| [heman-design](skills/extras/heman-design/README.md) | “Heman Design, review the search results on mobile.” |
| [heman-readme](skills/extras/heman-readme/README.md) | “Heman README, show how to search offline.” |

<details>
<summary><strong>Extras</strong> — Engineering tools for design, debugging, testing and performance</summary>

**Extra skills** deepen a phase of the engineering workflow.

| Skill | What it does |
|---|---|
| [idea-refine](skills/extras/idea-refine/README.md) | Turn a rough idea into a clear brief |
| [context-engineering](skills/extras/context-engineering/README.md) | Give a new session the project context it needs |
| [doubt-driven-development](skills/extras/doubt-driven-development/README.md) | Challenge a claim and check the evidence |
| [incremental-implementation](skills/extras/incremental-implementation/README.md) | Break a change into small steps you can verify |
| [test-driven-development](skills/extras/test-driven-development/README.md) | Write a failing test before each behavior change |
| [debugging-and-error-recovery](skills/extras/debugging-and-error-recovery/README.md) | Reproduce a failure and trace its cause |
| [code-simplification](skills/extras/code-simplification/README.md) | Simplify working code without changing its behavior |
| [api-and-interface-design](skills/extras/api-and-interface-design/README.md) | Design stable APIs that hide implementation details |
| [domain-modeling](skills/extras/domain-modeling/README.md) | Agree on names for domain concepts |
| [security-and-hardening](skills/extras/security-and-hardening/README.md) | Find and fix common security weaknesses |
| [frontend-ui-engineering](skills/extras/frontend-ui-engineering/README.md) | Build and refine production interfaces, including React components |
| [browser-testing-with-devtools](skills/extras/browser-testing-with-devtools/README.md) | Verify a user journey in a live browser |
| [accessibility-engineering](skills/extras/accessibility-engineering/README.md) | Check WCAG 2.2 AA accessibility and fix barriers |
| [performance-optimization](skills/extras/performance-optimization/README.md) | Find slow pages and expensive queries |
| [readme-engineering](skills/extras/readme-engineering/README.md) | Build and validate a README from repository evidence |
| [project-showcase](skills/extras/project-showcase/README.md) | Create a local project site with verified examples |

</details>

<details>
<summary><strong>Situational</strong> — Reviews, incident reports, interviews and team communication</summary>

Choose a standalone task when you need a review, a decision or a document.

| Skill | What it does |
|---|---|
| [architecture-review](skills/situational/architecture-review/README.md) | Assess an architecture and score its tradeoffs |
| [code-review](skills/situational/code-review/README.md) | Review a pull request and rank findings by severity |
| [exec-summary](skills/situational/exec-summary/README.md) | Summarize a decision for leadership in one page |
| [handoff](skills/situational/handoff/README.md) | Prepare a brief so another agent can resume the work |
| [incident-rca](skills/situational/incident-rca/README.md) | Trace an incident and document what to change |
| [linkedin-profile-writer](skills/situational/linkedin-profile-writer/README.md) | Write a LinkedIn profile readers can scan quickly |
| [meeting-followup](skills/situational/meeting-followup/README.md) | Draft a meeting recap with decisions, owners and next steps |
| [migration-runbook](skills/situational/migration-runbook/README.md) | Plan a phased migration with checkpoints and rollback steps |
| [prototype](skills/situational/prototype/README.md) | Test a design question with a disposable prototype |
| [star-story-bank](skills/situational/star-story-bank/README.md) | Prepare interview stories using the STAR format |
| [tech-doc](skills/situational/tech-doc/README.md) | Write technical documentation with optional PDF export |

</details>

<details>
<summary><strong>Human</strong> — Writing in your voice and mapping architecture</summary>

**Human scale** skills run on request, outside the coding workflow.

| Skill | What it does |
|---|---|
| [humanizer](skills/human/humanizer/README.md) | Edit prose to preserve the writer’s voice (`/humanizer` only) |
| [Archify](skills/human/archify/README.md) | Explore one runtime flow with `/archify slice <flow>` or map the whole repository with `/archify project` |

</details>

This unified pack includes the former `heman-agent-skills` collection.
Browse the [engineering](skills/extras/README.md), [situational](skills/situational/README.md)
or [human](skills/human/README.md) index to search a whole section.

## Engineering workflow

[Heman Dev](skills/heman-dev/README.md) keeps one session for the change.
For offline search, [test-driven development](skills/extras/test-driven-development/README.md)
can help define the disconnected test. [Accessibility engineering](skills/extras/accessibility-engineering/README.md)
can check whether a keyboard user can reach the results. Both work within the same approved plan.

[![A developer asks Heman Dev for a feature. The session helper creates or uses an isolated Git worktree. Specialists help as needed and an independent reviewer checks the change before shipping.](docs/images/architecture.svg)](docs/workflow.zip)

**[Download the interactive diagram (ZIP)](docs/workflow.zip)** — extract the archive and open `workflow.html` in your browser. Select a component to inspect its sources or choose Live to follow the connections.

<details>
<summary><strong>Choose a workflow</strong> — examples for changes, fixes and read-only questions</summary>

Describe the outcome in plain language. Heman Dev infers the lane and carries existing approvals forward. The staged examples below show optional checkpoints. Discussion, reviews, and status checks stay read-only. Coding lanes reuse an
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

</details>

After a GitHub merge, the next coding start checks recorded PRs and retires safe session branches. See [cleanup and retries](skills/heman-dev/references/workspace.md#github-merge-reconciliation).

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

<details>
<summary>Show the optional instruction for ongoing conversations</summary>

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

</details>

## Maintainer guides

[CI runs](https://github.com/hadhwaryu/heman-skills/actions/workflows/ci.yml) · [Shared Craft checklists](references/)

Keep `archive/plan-and-loop/` out of the installation. Never run it alongside `heman-dev` on onboarded repositories.


[Architecture](docs/architecture.md) · [Security](docs/security.md) · [Operations](docs/operations.md) · [Backlog](docs/backlog.md)
