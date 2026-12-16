# <picture><source media="(prefers-color-scheme: dark)" srcset="docs/images/wordmark-dark.svg"><img src="docs/images/wordmark-light.svg" width="100%" alt="Heman Skills"></picture>

<p align="center"><strong>Choose where your coding agent stops.</strong><br>
31 skills for Codex, Claude Code and Cursor. Turn the same request into a plan, a tested fix or an open pull request.</p>

<p align="center">
  <a href="#install"><img src="docs/images/nav/clients.svg" alt="Hosts Codex · Claude Code · Cursor"></a>
  <a href="#catalog"><img src="docs/images/nav/skills.svg" alt="Skills 31"></a>
  <a href="pyproject.toml"><img src="docs/images/nav/python.svg" alt="Python 3.10+"></a>
</p>

<p align="center">
  <a href="#install"><img src="docs/images/nav/install.svg" alt="Install"></a>
  <a href="#find-a-skill-by-task"><img src="docs/images/nav/catalog.svg" alt="Find a skill"></a>
  <a href="#how-it-works"><img src="docs/images/nav/example.svg" alt="See workflow"></a>
  <a href="#check-the-result-without-editing-files"><img src="docs/images/nav/writing.svg" alt="Try a recap"></a>
</p>

## Try a skill

After [installation](#install), open a notes app repository you can edit. Check the last line before sending. It keeps the work local. For a first run without a code change, [try a meeting recap](#check-the-result-without-editing-files).

```text
Heman Dev, add offline search.
Use only notes on this device.
Build and verify locally.
Leave the change unpublished.
```

**What should change?** Save *Cedar trail*, disconnect and search for `cedar`. The test should reproduce zero matches, then find *Cedar trail* offline after the fix. Ask to see the failing and passing runs.

<details open>
<summary>Illustration · The same search before and after the fix, with an optional pull request</summary>

<picture>
  <source media="(max-width: 640px)" srcset="docs/images/offline-search-mobile.svg">
  <img width="100%" src="docs/images/offline-search.svg" alt="Searching for cedar offline goes from zero matches to Cedar trail. The illustrated PR variant adds independent review before publication.">
</picture>

</details>

The [illustrated request](skills/heman-dev/README.md) includes publication. To request that outcome, replace the last two lines with “Open a pull request and leave it open.” For a plan without edits, use “Plan only. Leave the files alone.”

## How it works

Heman Dev keeps one workspace for a change. A specialist can help with a test or design without taking over the job. If a check fails, the agent investigates before continuing. An independent reviewer checks the change before publication.

<details open>
<summary>Follow the request from planning to an optional merge</summary>

<picture>
  <source media="(max-width: 640px)" srcset="docs/images/lifecycle-mobile.svg">
  <img width="100%" src="docs/images/lifecycle.svg" alt="Read-only requests end with an answer. Builds can stop at local verification. Publication requires review and permission. Merge requires separate permission and passing checks.">
</picture>

</details>

Publishing and merging each require permission. A standing instruction can supply it. A narrower request still wins, and repository rules may require a human. [See who does what](skills/heman-dev/README.md#engineering-workflow).

## Install

You need Git, Python 3.10+ and a trusted checkout you plan to keep. The installer links local files. It does not install a coding client or sign you in. For unfinished v2 jobs, read the [migration guide](docs/migration-v3.md) first.

**Run both commands from the repository root.** This example installs for Codex only. Substitute `--agent claude` or `--agent cursor` for another client. Repeat the flag for two clients or omit it from both commands for all three.

```bash
python3 skills/heman-dev/scripts/install.py install --agent codex
python3 skills/heman-dev/scripts/install.py doctor --agent codex
```

The [installer](skills/heman-dev/scripts/install.py) creates links under `~/.agents/skills` (Codex), `~/.claude/skills` (Claude Code) or `~/.cursor/skills` (Cursor). Moving the checkout can break those links.

| Doctor reports | What to do |
|---|---|
| `codex meeting-followup: ok` | The link points to this checkout. Try the [meeting recap example](#check-the-result-without-editing-files) in a fresh chat. |
| `missing` | Run install for the same client, then run doctor again. |
| `conflict` | An existing path was left alone. Check where it points before changing it. If you use a [managed snapshot](docs/operations.md), run doctor from that installation. |

Doctor checks local links and metadata. If a skill is missing in chat despite an `ok` result, restart the client and ask for the skill by name. [Automatic routing](skills/heman-dev/README.md#automatic-routing) is optional.

### Check the result without editing files

Paste this into a fresh chat after installation.

```text
Use meeting-followup on these notes. We chose the blue cover. Jo will send the proof on Friday. Printing costs are still unknown. Draft only.
```

**Example result**

- **Decision** · Use the blue cover.
- **Action** · Jo sends the proof Friday.
- **Open question** · What will printing cost?

Check that the recap leaves the price unknown. [Meeting follow-up](skills/situational/meeting-followup/README.md) can also draft an email for your review.

### Run a real README check

From the pack root, try the [Heman README](skills/extras/heman-readme/README.md) checker on a temporary project. This runs offline with Python and leaves your checkout alone.

```sh
demo=$(mktemp -d) || exit 1
printf '# Notes\n\n[Setup]%s\n' '(setup.md)' > "$demo/README.md"
python3 skills/extras/heman-readme/scripts/readme_tool.py check "$demo"
```

The first check intentionally exits with code 1. The recorded `errors` field was `["Link 1: missing or outside repository"]`. In the same shell, add the missing page and rerun it.

```sh
printf '# Setup\n' > "$demo/setup.md"
python3 skills/extras/heman-readme/scripts/readme_tool.py check "$demo"
```

The second run returned `[]` and exit code 0. The two files stay in `$demo` for inspection. The checker found the missing file. A reader still needs to judge whether the setup instructions help.

<details open>
<summary>Browse the 31 skills by group</summary>

<picture>
  <source media="(max-width: 640px)" srcset="docs/images/collection-mobile.svg">
  <img width="100%" src="docs/images/collection.svg" alt="3 Personal, 15 Engineering, 11 Situational and 2 Human skills.">
</picture>

</details>

<p align="center">
  <a href="#personal"><img src="docs/images/nav/personal.svg" alt="Personal"></a>
  <a href="skills/extras/README.md"><img src="docs/images/nav/extras.svg" alt="Engineering"></a>
  <a href="skills/situational/README.md"><img src="docs/images/nav/situational.svg" alt="Situational"></a>
  <a href="skills/human/README.md"><img src="docs/images/nav/human.svg" alt="Human"></a>
</p>

## Catalog

Each skill is a set of instructions your agent loads for a specific task. Open a guide for a sample request, the expected result and the limits.

<a name="mine"></a>

### Personal

These three personal skills cover development, design and documentation.

| Skill | Example request |
|---|---|
| [heman-dev](skills/heman-dev/README.md) | “The app crashes when the cache is empty. Fix it and show me the regression test.” |
| [heman-design](skills/extras/heman-design/README.md) | “Heman Design, review the search results on mobile. Leave the code alone.” |
| [heman-readme](skills/extras/heman-readme/README.md) | “Heman README, update the README with the latest changes.” |

### Find a skill by task

| I have… | I want… | Start here |
|---|---|---|
| Slow search | A measured bottleneck | [Performance optimization](skills/extras/performance-optimization/README.md) |
| A sync outage | A timeline with evidence | [Incident RCA](skills/situational/incident-rca/README.md) |
| A retry that might duplicate data | A diagram linked to code | [Archify](skills/human/archify/README.md) |
| A flaky test | [A reproducible failure](skills/extras/debugging-and-error-recovery/README.md#where-did-the-final-row-go) | [Debugging](skills/extras/debugging-and-error-recovery/README.md) |
| A pull request | Findings ranked by impact | [Code review](skills/situational/code-review/README.md) |
| A meeting transcript | [A recap with owners and deadlines](#check-the-result-without-editing-files) | [Meeting follow-up](skills/situational/meeting-followup/README.md) |
| A long technical proposal | A decision brief | [Executive summary](skills/situational/exec-summary/README.md) |
| A project I’m proud of | A story for an interview | [STAR story bank](skills/situational/star-story-bank/README.md) |
| A draft that sounds stiff | A rewrite in my voice | [Humanizer](skills/human/humanizer/README.md) |

<details>
<summary><strong>Engineering · 15</strong> — Design, debugging, testing and performance</summary>

**Extra skills** focus on individual engineering tasks. The [Extras index](skills/extras/README.md) also includes Heman Design and Heman README, listed above under Personal.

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
| [project-showcase](skills/extras/project-showcase/README.md) | Create a local project site with verified examples |

</details>

<details>
<summary><strong>Situational · 11</strong> — Reviews, incident reports, interviews and team communication</summary>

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
<summary><strong>Human · 2</strong> — Writing in your voice and mapping architecture</summary>

**Human scale** skills run on request, outside the coding workflow.

| Skill | What it does |
|---|---|
| [humanizer](skills/human/humanizer/README.md) | Edit prose to preserve the writer’s voice (invoke `/humanizer` explicitly) |
| [Archify](skills/human/archify/README.md) | Explore one runtime flow with `/archify slice <flow>` or map the whole repository with `/archify project` |

</details>

## Permissions and recovery

A review leaves files alone. For work in progress, say “Pause” to stop the job or “Keep the PR open” to withdraw automatic merge. On resume, ask “Where are we?” to check the current step before changing direction.

[Approval rules](skills/heman-dev/README.md#review-and-merge) · [Workspace recovery](skills/heman-dev/README.md#recovery) · [Architecture](docs/architecture.md) · [Security](docs/security.md)

<details>
<summary>Maintainer guides and project history</summary>

[Heman Dev 4.0](docs/features/heman-dev-v4.md) describes the workflow and its approval rules. This unified pack includes the former `heman-agent-skills` collection.

[CI runs](https://github.com/hadhwaryu/heman-skills/actions/workflows/ci.yml) · [Shared Craft checklists](references/)

Keep `archive/plan-and-loop/` out of the installation. Never run it alongside `heman-dev` on onboarded repositories.

[Repository automation](automation/README.md) · [Operations](docs/operations.md) · [Backlog](docs/backlog.md)

</details>
