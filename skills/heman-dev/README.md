# Heman Dev

[![Personal](../../docs/images/nav/personal.svg)](../../README.md#personal) · [All skills](../../README.md#catalog) · [Install](../../README.md#install) · [Automatic routing](#automatic-routing) · [Skill instructions](SKILL.md)

**Invoke** · In Codex, start with `$heman-dev`. With [automatic routing](#automatic-routing), describe the task directly. For a local change, try this in a notes app repository you can edit.

> Add offline search for saved notes. Include only notes already on this device. Build and verify locally. Leave the change unpublished.

If you also want a pull request, use this version instead.

> Add offline search for saved notes and open a pull request. Include only notes already on this device. Leave it open.

<details open>
<summary>See the same query fail and pass offline</summary>

<picture>
  <source media="(max-width: 640px)" srcset="../../docs/images/offline-search-mobile.svg">
  <img width="100%" src="../../docs/images/offline-search.svg" alt="Illustration of an offline search. The same saved note goes from missing to found. Independent review precedes the requested pull request.">
</picture>

</details>

**Illustrative test.** Save “Cedar trail” on the device. With the network offline, search for `cedar`. First the test fails with zero matches. After the local fix it returns the saved note. The test should also exclude notes stored only in the cloud.

**Where it stops.** Without permission to publish, the verified change stays local. Here the request explicitly includes a PR. After checks and independent review, the agent opens it, monitors CI and reports the result. “Leave it open” rules out an automatic merge even if a standing instruction would normally allow one.

**When does it pause?** Heman Dev continues within the scope you authorized.
It asks when a decision affects the result or the repository requires an
approval you haven't given. If you want to review the plan first, say so in your request.

## Choose how far to go

**Use when**<br>
You want a code review, a fix, a feature or a change to an existing codebase.

**Not for**<br>
Standalone writing, meeting recaps or interview practice. Browse the
[situational skills](../situational/README.md) for those tasks.

**Continue by default** means the agent reuses valid approvals for the same
scope, including after a resume. A standing instruction can authorize delivery for a specific repository and
target branch. A narrower request always wins. These examples assume no standing instruction.

| Example request | Where the agent stops |
|---|---|
| “Why does saving fail with an empty cache?” | A read-only explanation with evidence. |
| “Fix that failure and show me the regression test.” | A verified local fix. The agent reproduces the failure and writes the failing test first. |
| “Add offline search. Let me review the spec first.” | A specification for your review. |
| “Simplify the cache adapter without changing behavior.” | A refactor checked against characterization tests after plan approval. |
| “Open a PR for the verified fix.” | A pull request once verification and independent review pass. |

## Engineering workflow

Heman Dev keeps one session for the change.
For offline search, [test-driven development](../extras/test-driven-development/README.md)
can help define the disconnected test. [Accessibility engineering](../extras/accessibility-engineering/README.md)
can check whether a keyboard user can reach the results. Both work within the same approved plan.

<details open>
<summary>See who works on the change and who reviews it</summary>

<picture>
  <source media="(max-width: 640px)" srcset="../../docs/images/roles-mobile.svg">
  <img width="100%" src="../../docs/images/roles.svg" alt="You set the scope. Heman Dev coordinates an isolated change and optional specialists. An independent reviewer checks it before publication.">
</picture>

</details>

The session helper creates the isolated workspace. A specialist who helped build the change cannot sign off on it. A separate reviewer checks the exact commit before publication.

<details>
<summary>Original Archify diagram and interactive download</summary>

View the original [Archify export](../../docs/images/architecture.svg) or its [phone layout](../../docs/images/architecture-mobile.svg).

[Download the interactive diagram (ZIP)](../../docs/workflow.zip), extract the archive and open `workflow.html` in your browser. Select a component to inspect its sources or choose **Live** to follow the connections.

</details>

Discussion, reviews and status checks stay read-only. For a change, Heman Dev
uses an isolated Git worktree and carries valid approvals forward if you resume.
See the [optional commands](SKILL.md#start-from-intent) and
[workspace recovery guide](references/workspace.md#github-merge-reconciliation).

## What you’ll see

_**Heman Dev · v4.0.15 · Build** — Implementing the changes. Elapsed 0m 02s._

_**Heman Dev · v4.0.15 · Verify** — Build took 2m 34s. Running the tests. Elapsed 2m 34s._

The version comes from the skill loaded in your chat. Every reply includes
elapsed time for this turn, even a short answer. Before measurements are
available, the label reads “Elapsed time unavailable”. Each completed step
shows its measured duration. The final summary lists the steps, idle waits
and total elapsed time, counting parallel work only once in the total.
Missing clock readings appear as “time unavailable”.

The phase label is bold and the entire line is italic. If the client supports
inline color and the text stays legible, the line can appear in soft mint
(`#A7F3D0`). Otherwise it follows your theme. Longer jobs include milestone
counts only when the total is known.

Ask “Where are we?” for a read-only status update. See the
[progress guide](SKILL.md#progress-updates) for longer jobs.

## Change direction during a job

“Keep the PR open” withdraws automatic merge. “Pause” suspends the job,
including cleanup. The lead stops affected workers and rechecks scope on
resume. See [decisions and migration](references/session-v4.md),
[assignment recovery](references/recovery.md) and the
[dashboard acceptance walkthrough](evals/README.md#heman-dev-40-acceptance).

## Review and merge

Heman Dev requires [independent review](references/independent-review.md)
before shipping and merging every change. A new commit or a changed target
requires a fresh review. Bugbot is optional and may consume Cursor usage.

Publication and merge each require explicit authorization. You can grant
both in one request or through a matching standing instruction. The lead
records the scope and permitted operations at session start, checks the next
step after handoffs and resumes, and follows CI through authorized corrections.
Without that permission, a build request alone ends with local verification.
In Heman Skills, instruction and policy changes require human review and merge.
Only eligible changes such as a [metadata-only patch release](../../automation/README.md#heman-dev-patch-releases)
can use a matching automated route when its controls and authorization are in place.
The [delivery policy](references/autonomous-delivery.md)
explains which actions a bounded grant can cover. See the
[V3.1 pilot results](../../docs/features/autonomous-delivery-v31.md#native-organization-pilot)
and [automation guide](../../automation/README.md) for merge queues and remediation.

## When a skill changes

The lead prepares a patch for each changed skill before testing. Skills
without versions start at 1.0.0 on their first change. Other skills keep
their versions, including Heman Dev when only a specialist changes. An explicit higher version takes precedence. Another
run against the same main revision keeps the chosen version. The session
checks the committed release before publication. After merge the Mac watcher
verifies the release and updates the shared links on its next successful
poll. See [release verification](../../docs/operations.md#prepare-a-heman-dev-release).
Human review and merge still apply to workflow changes.

## Recovery

Resume the same task to pick up recorded progress. If a PR was merged on
GitHub, the next coding start checks the recorded PR and retires eligible
session resources. See [cleanup and retries](references/workspace.md#github-merge-reconciliation)
or the [migration guide](../../docs/migration-v3.md) for unfinished v2 work.

## Automatic routing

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
and reports actual assignments. See the [coordination guide](references/agent-orchestration.md).

Use the [behavior cases](evals/README.md)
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
> Check for a readable regular file before resolving its path. In shell,
> guard with `[ -f "$file" ] && [ -r "$file" ]`. If unavailable, return one
> status such as `missing: <path>` and skip resolution, hashing and reading.
> Otherwise require successful resolution and a nonempty path before hashing,
> and a successful hash before reading. Stop at the first failure for that file.
> Emit only one diagnostic with the file and reason. Never use stale guidance.
> Keep independent results and check again on the next applicable turn.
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
