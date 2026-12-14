# Architecture

Heman Skills is a local skills pack for Codex, Claude Code and Cursor.
The [catalog](../README.md#catalog) lists the skills. Each host discovers
them by flat directory name through links to a stable checkout.

## How it works

```mermaid
flowchart TD
  Host[Codex, Claude Code or Cursor] --> Core[heman-dev]
  Core --> Read[Discussion or read-only review]
  Core --> Session[Isolated coding session]
  Session --> Work[Build and verify]
  Work --> Review[Independent review]
  Review -->|Changes requested| Work
  Review -->|Approved| PR[Open pull request]
  PR --> Checks[Check CI, approvals and authorization]
  Checks -->|Eligible| Merge[Confirm merge on GitHub]
  Merge --> Cleanup[Retire eligible session resources]
```

## Heman Dev 4.0 runtime

The [lead workflow](../skills/heman-dev/references/workflow.md) separates
conversation, operation authority and provider eligibility. The host performs
delegation. The lead records assignments, retries and verification in the
versioned journal through coordination.py. Restrictions are replayed against
the original grant. Worker evidence cannot authorize operations or replace
independent review. A checkpoint is advisory. No daemon runs between sessions.

The agent interprets the request and checks approvals.
`session.py` owns Git workspace setup, the session journal and state
transitions. `cleanup.py` retrieves GitHub evidence and checks branch identity
before retiring local and remote resources. `install.py` validates and links the
same skill catalog to the three host paths.

The common Git directory is the repository-local state root and remains
available across linked worktrees. Each session owns one journal and workspace.
The cleanup helper checks the submitted head on GitHub for squash and rebase merges,
where a simple ancestry check cannot prove that the PR landed. Keep merge
eligibility and human review in the host workflow.

The [installer](../skills/heman-dev/scripts/install.py) targets
`~/.agents/skills`, `~/.claude/skills` and `~/.cursor/skills`. If a name already
points elsewhere, the installer reports a conflict and preserves the path.
See [operations](operations.md) for verification and recovery.

## Modules

| Path | Responsibility |
|---|---|
| `skills/heman-dev/` | Selects the workflow, manages sessions and enforces review and delivery gates |
| `skills/extras/*` | Phase-specific skills (idea-refine, context, doubt, incremental, TDD, debugging, simplify, API/domain, security, UI/browser, a11y, perf, heman-design) |
| `skills/situational/*` | Non-coding jobs (review, RCA, career, meeting, tech-doc, handoff, prototype, …) |
| `skills/human/humanizer/` | Edit prose with `/humanizer` |
| `skills/human/archify/` | Map architecture with `/archify` |
| `skills/**/README.md` | Human-facing cards (use when / not for / invoke); section indexes under `extras/`, `situational/`, `human/`; agents still follow `SKILL.md` |
| `archive/plan-and-loop/` | Archived; not installed; forbidden beside heman-dev on onboarded repos |
| `references/` | Shared Craft checklists (DoD, testing, security, perf, a11y) |
| `docs/` | Kit docs for this repo |
| `.cursor/` | Hooks, plan format, workflow rules, Bugbot config |

## Responsibility boundaries

The core owns session state, approvals and delivery. Extras help during
one phase. Situational skills can review work independently. Human scale
skills run on explicit request. The Karpathy guidelines live inside the core
skill. They do not require a separate Cursor rule.

## Decisions

The dated entries below describe earlier releases. Follow the [workspace
guide](../skills/heman-dev/references/workspace.md) for current behavior.

<!-- Append-only, newest last. -->
2026-11-24 · Stack treated as `other` (docs/skills pack, not python/node app) · No application runtime; kit flags omit `--web` / `--deploy` · Alternatives: pretend Node/Python just for CI — rejected as misleading.
2026-11-24 · Coding orchestration stays in this repo; non-coding jobs stay in heman-agent-skills · Keep packs separable · Alternatives: one mega-skills repo — rejected per README split.
2026-11-24 · New feature lane defers `feat/<slug>` until `specs approved` · Slug locked; branch cut from fresh main · Alternatives: Promote to feat at lane start — superseded by PR #5.
2026-11-24 · Each coding chat gets a linked worktree and a 6-digit random `wip/` id; `feat/<slug>` is still created only on `specs approved`, inside that worktree. Disjoint build tasks fan out to at most 4 subagents; gates stay single-threaded. · Alternatives: unique branch in the shared checkout (still one working tree); fan-out during spec/ship (races the wait-words).
2026-11-27 · Drop linked worktrees from `heman-dev`. Coding stays in the current checkout on a normal branch; Park asks which lane; the green **Next** status block is the user-facing step. · Alternatives: keep Isolate for multi-chat safety — rejected as too confusing for the operator.
2026-11-25 · `humanizer` is a separate human scale, invoked only by `/humanizer`. It is not a heman-dev extra. It rewrites a dev-scale file only when the user names the target. · Alternatives: fold it into heman-dev extras — rejected; put it only in heman-agent-skills — rejected because this pack should hold the slash skill beside the dev scale, still unwired.
2026-11-28 · One private unified pack in heman-skills; section dirs; heman-dev embeds spec, ship, and Karpathy (no Cursor rules install); situational absorbed; plan-and-loop archived; heman-agent-skills stubbed · Alternatives: keep two repos; keep always-on Karpathy rule — rejected per unified-skills-pack spec (option A).
2026-11-29 · Famous phase skills adapted in-pack (extras + handoff/prototype); heman-dev Extra skills table wired; no second orchestrator · Alternatives: `npx skills add` upstream only — rejected so the pack stays one voice with banners/tests.
