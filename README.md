# <picture><source media="(prefers-color-scheme: dark)" srcset="docs/images/wordmark-dark.svg"><img src="docs/images/wordmark-light.svg" width="100%" alt="Heman Skills"></picture>

<p align="center"><strong>31 skills for building software, explaining decisions and writing in your own voice.</strong></p>

<p align="center">
  <a href="#install"><img src="docs/images/nav/clients.svg" alt="Hosts Codex · Claude Code · Cursor"></a>
  <a href="#catalog"><img src="docs/images/nav/skills.svg" alt="Skills 31"></a>
  <a href="pyproject.toml"><img src="docs/images/nav/python.svg" alt="Python 3.10+"></a>
</p>

<p align="center">
  <a href="#install"><img src="docs/images/nav/install.svg" alt="Install"></a>
  <a href="#mine"><img src="docs/images/nav/personal.svg" alt="Personal"></a>
  <a href="skills/extras/README.md"><img src="docs/images/nav/extras.svg" alt="Engineering"></a>
  <a href="skills/situational/README.md"><img src="docs/images/nav/situational.svg" alt="Situational"></a>
  <a href="skills/human/README.md"><img src="docs/images/nav/human.svg" alt="Human"></a>
</p>

## Try a skill

After [installation](#install), open a notes app repository you can edit in Codex, Claude Code or Cursor.

```text
Heman Dev, add offline search.
```

A useful test saves a note, disconnects and finds the note by a phrase in its text. [Walk through the example](skills/heman-dev/README.md) from the first failing test to a pull request.

**Just exploring?** Ask for a plan and say “leave the files alone.”

<details open>
<summary>Explore the four groups of skills</summary>

<picture>
  <source media="(max-width: 640px)" srcset="docs/images/collection-mobile.svg">
  <img width="100%" src="docs/images/collection.svg" alt="The 31 skills by purpose. 3 personal tools, 15 engineering specialists, 11 situational skills and 2 for writing and visualization.">
</picture>

</details>

## Catalog

Open a skill to see what to give it, how to ask and what to expect.
Some skills run only when you name them. Each guide shows how to start.

### Mine

| Skill | Example request |
|---|---|
| [heman-dev](skills/heman-dev/README.md) | “The app crashes when the cache is empty. Fix it and show me the regression test.” |
| [heman-design](skills/extras/heman-design/README.md) | “Heman Design, review the search results on mobile. Leave the code alone.” |
| [heman-readme](skills/extras/heman-readme/README.md) | “Heman README, update the README with the latest changes.” |

### Find a skill by task

| I have… | I want… | Start here |
|---|---|---|
| A meeting transcript | A recap with owners and deadlines | [Meeting follow-up](skills/situational/meeting-followup/README.md) |
| A slow screen | A measurement that explains the delay | [Performance optimization](skills/extras/performance-optimization/README.md) |
| A tangled request path | A diagram of one runtime flow | [Archify](skills/human/archify/README.md) |
| A project I’m proud of | A story for an interview | [STAR story bank](skills/situational/star-story-bank/README.md) |
| A draft that sounds stiff | A rewrite in my voice | [Humanizer](skills/human/humanizer/README.md) |

<details>
<summary><strong>Engineering · 15</strong> — Design, debugging, testing and performance</summary>

**Extra skills** focus on individual engineering tasks. The [Extras index](skills/extras/README.md) also includes Heman Design and Heman README, listed above under Mine.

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

## Install

Use Python 3.10+ and Git. If you have an unfinished v2 job, follow the
[migration guide](docs/migration-v3.md) before switching checkouts.

From the root of a trusted checkout you intend to keep, choose your clients **before installing**. These commands link the skills into all three clients. To limit the change, append `--agent codex`, `--agent claude` or `--agent cursor` to **both** commands. Repeat the flag to select two.

```bash
python3 skills/heman-dev/scripts/install.py install
python3 skills/heman-dev/scripts/install.py doctor
```

The [installer](skills/heman-dev/scripts/install.py) creates links in `~/.agents/skills` (Codex), `~/.claude/skills` (Claude Code) and `~/.cursor/skills` (Cursor). Keep the checkout in place. Moving it can break the links.

| Doctor output | What to do |
|---|---|
| `codex meeting-followup: ok` | The link points to this checkout. Start a fresh chat to try the skill. |
| `missing` | Run install for the same client, then run doctor again. |
| `conflict` | The installer left an existing path alone. Check where it points before changing anything. If you use a [managed snapshot](docs/operations.md), run doctor from the active installation. |

Doctor checks files and links. If the link is `ok` but the skill is missing, restart the client and name the skill explicitly in a fresh chat.

### Check the result without editing files

> Use meeting-followup on these notes. We chose the blue cover. Jo will send the proof on Friday. Printing costs are still unknown.

Look for the decision, Jo’s task and the unresolved cost in the recap.
For automatic handling of repository tasks, see [Heman Dev setup](skills/heman-dev/README.md#automatic-routing).

<details>
<summary>Maintainer guides and project history</summary>

This unified pack includes the former `heman-agent-skills` collection.

[CI runs](https://github.com/hadhwaryu/heman-skills/actions/workflows/ci.yml) · [Shared Craft checklists](references/)

Keep `archive/plan-and-loop/` out of the installation. Never run it alongside `heman-dev` on onboarded repositories.

[Repository automation](automation/README.md) · [Architecture](docs/architecture.md) · [Security](docs/security.md) · [Operations](docs/operations.md) · [Backlog](docs/backlog.md)

</details>
