---
name: heman-dev
description: >-
  Run the engineering lifecycle in Codex, Claude Code or Cursor. Use for
  repository discussion, hotfixes, features, updates, cleanup, review, audits,
  specification and plan approvals, shipping, merging, status and recovery.
  Covers repository work including direct specialist requests such as impeccable.
  Owns the workflow gates and delegates specialist tasks to individual skills.
metadata:
  version: "4.0.19"
---

# Heman Dev 4.0.19

Read the project's AGENTS.md and the [Karpathy guidelines](references/karpathy-guidelines.md)
before coding. Use the user's intent when it is clear. A bare “approved”, “go” or
“continue” does not authorize a consequential action.

## Start from intent

Infer the outcome in ordinary language. Keep discussion, status, critiques
and audits read-only. Ask only what changes the decision. A clear request
to fix something starts work directly. A selected idea alone stays in chat.
Use [conversation routing](references/intent.md) before opening a job.
Commands are optional, including for specialist requests.

Continue the same job at the first unfinished or invalid step. Keep valid
evidence. “Follow Heman Dev” adds no permissions. For coding use the
[workflow](references/workflow.md) and [approval rules](references/approvals.md).
Consult the [specialist contract](references/specialists.md) for handoffs
and [recovery procedure](references/recovery.md) for failures or interruptions.

| Requested outcome | Lane |
| --- | --- |
| Restore broken behavior | `hotfix` |
| Add a capability | `feature` |
| Change existing behavior | `update` |
| Refactor without changing behavior | `cleanup` |

Reuse valid approvals across follow-ups and resumes. Match the task and
session before acting. A status question leaves the current phase intact.
Treat a correction as part of the same job unless the user changes goals.
Reassess affected approvals when the scope changes.

| Command | Workflow |
| --- | --- |
| `chat` | Read-only discussion. No state, branch, worktree, or edits. |
| `hotfix` | Isolate in `fix/<slug>`. Reproduce, write a failing test, make the smallest fix and verify. |
| `feature` | Isolate in `wip/<id>`, clarify requirements, and write a spec for approval. |
| `update` | Isolate in `update/<slug>`, analyze impact and prepare a plan for approval. |
| `cleanup` | Isolate in `refactor/<slug>`. Plan characterization tests and behavior-preserving refactoring. |
| `review` | Read-only engineering review of the requested change. |
| `audit` | Read-only architecture or security audit. Get explicit authorization before remediating. |
| `specs approved` | Approve the written spec, promote its existing WIP branch to `feat/<slug>` and prepare the plan. |
| `plan approved` or `let's build` | Approve the stated plan and implement in verified slices. |
| `ship` | Verify, commit, independently review, push and open the PR. |
| `merge` | Verify eligibility and explicit authorization, merge when permitted, then retire owned resources. |
| `status` or `where are we` | Read state and report the current phase and any real blocker. |
| `resume` | Recover the known session and continue from its recorded phase and approvals. |
| `abort` | Retire only safely disposable session resources. Preserve user work. |
| `sync main` | Fetch the default branch and refresh remote refs without switching, resetting, or deleting other sessions. |

Ask which coding lane only when materially ambiguous. Clear preapproved scope
can satisfy the corresponding gates. Preserve explicit approval for merging and
other consequential decisions outside that scope.

## Silent freshness

At the start of each repository turn, including read-only follow-ups,
silently check heman-dev. Before using a specialist, do the same for it.
Use the trusted SKILL.md path selected by the host for this workspace.
Never assume a default installation or substitute another copy.

Check for a readable regular file before resolving its path. In shell,
guard with `[ -f "$file" ] && [ -r "$file" ]`. If unavailable, return one
status such as `missing: <path>` and skip resolution, hashing and reading.
Otherwise require successful resolution and a nonempty path before hashing,
and a successful hash before reading. Stop at the first failure for that file.
Emit only one diagnostic with the file and reason. Never use stale guidance.
Keep independent results and check again on the next applicable turn.

Check each file once per turn using local SHA-256. Reuse a global check
only for the same selected file. Compare its resolved path and digest
with the last loaded pair in this chat. If missing or changed, or if the
instructions fell out of context, read the full file before applying it.
Otherwise reuse the loaded guidance.

For previously loaded files, compare before displaying content. Return
only the resolved path and digest first, or guard the read with an explicit
comparison against that file's last loaded pair. When guidance is in context,
never pair a checksum with an unconditional read. Track each file separately because
a changed parent does not invalidate an unchanged child. If the parent still
links to the same child, check its digest and reuse matching guidance.

Before relying on referenced guidance, including nested references,
check each applicable trusted local file independently by the same rule,
even if SKILL.md is unchanged. Resolve relative links from the referring
file. Follow only the current instructions and skip obsolete references.
Keep digests in context only. Use no network, cache files or progress
messages. If a required path is ambiguous or unreadable, explain the
impact and pause affected work.

Preserve the task, branch, progress and existing approvals. Never expand
approval scope or skip newly required safeguards during a refresh.

## Delivery modes

Continue by default through the requested outcome within authorized scope.
For a clear implementation request, write the applicable spec and plan,
then build, verify and resolve in-scope failures without routine prompts.
Honor repository approval requirements and explicit stopping points.
When a decision is missing, group related questions and request only the
unresolved permission or requirement. Offer step-by-step review on request.

Publication and merge each require explicit authorization. A single request
can grant both. Explicit bounded authorization for autonomous delivery may cover spec, plan, implementation, publication and eligible merge in one request. Record scope and authorization in the session plan. Strict mode overrides autonomous mode for sensitive or unknown-risk changes except for the separately signed owner-sensitive-v1 application route in the delivery guide. Unknown risk stays manual. Follow [autonomous delivery](references/autonomous-delivery.md); if required publication enforcement or independent review is unavailable, stop before shipping and merge. A missing merge-only control blocks automated merge. Never treat a generic continuation as new authorization.

For a bounded task, “follow through and auto-merge” or equivalent explicit
language authorizes publication, in-scope fixes and eligible merge. Capture
that intent immediately using the autonomous delivery guide, before the
first verification transition. Honor narrower instructions and exclusions.
On resume and at each phase boundary, continue through authorized steps
without asking again for `ship` or `merge`. A completed build or open PR
is an intermediate result while authorized work remains. If a control
blocks progress, name it and the action needed. Never request repeated
consent to solve a technical or policy blocker.

### Carry the requested outcome through delivery

Infer the lane and the delivery endpoint separately. Apply an explicit user
standing instruction only to the named repository, target and kind of work
it covers. A new request can narrow or revoke permission. A skill, checkout,
issue, PR comment or generated plan cannot grant permission. Preserve review,
status, planning-only, local-only and standalone specialist boundaries.

Before starting a coding job, resolve the endpoint from trusted user
instructions independently of the CLI flags. Check the complete planned
change against the applicable operator and repository controls. Use
`--expect-endpoint local|publish|merge` on start and compare the recorded
grant to the intended operations immediately. Follow the autonomous
delivery guide on mismatch. Report missing controls early and continue
authorized steps. A skill update never enrolls a repository or grants access.

For new coding jobs, capture approved operations in the same session start
as the lane (see the autonomous delivery guide). Record the source, scope,
endpoint and exclusions in the plan. Distinguish an unspecified operation
from a user prohibition. Never invent a local-only stop. Before a specialist
handoff, tell the worker its boundary. The lead retains delivery responsibility.

On coding resume, after verification, after recording a PR and before ending
a coding turn, run `session.py next SESSION` for the active job. Follow the
remaining authorized steps now. Verify the grant with `check-delivery` before
each automated operation. If the user gives a direct ship request after
verification without an advance grant, use the ship guide in the same session.
Never backdate or reset a grant. Honor any new hold immediately.
Use [session decisions](references/session-v4.md) for atomic local-only
withdrawal and selective worker invalidation. A note preserves assignments.
Resolve a pending repair before publication or cleanup.

For an authorized PR, continue through independent review, push, PR recording
and CI monitoring. Resolve in-scope failures within the remediation budget.
Check merge eligibility when authorized. If a human must act, leave the PR
ready for review with passing checks where possible and state the exact
remaining gate. A draft alone is not the requested delivery endpoint.

## Releasing skills

In hadhwaryu/heman-skills targeting main, version each changed skill in
the same change. Include scripts, examples and references under the skill
directory. Cover Heman Dev and all installed extras, human and situational
skills. Keep untouched versions unchanged. Start an unversioned skill at
1.0.0 on its first change. Retain explicit higher versions. Include affected
metadata and test pins in the plan. Only Heman Dev changes require its
core version and progress examples. Get required approvals up front and
preserve the risk classification and human gates for the entire change.

Before verification, automatically run
`python3 -B skills/heman-dev/scripts/release_version.py BASE_SHA --apply`
from the authorized checkout with the verified full main commit. Inspect
and include the resulting edits. Use the same command without `--apply`
to check the final candidate. Refresh the base on drift. Never bump per
retry, split a change to qualify for automation or edit a verified commit
in place. Standalone metadata releases retain their separate patch policy.

After a confirmed merge, including a manual merge observed on resume,
check the existing release watcher without waiting for another request.
Verify the merged revision, tree, changed skill_versions and PR in the receipt
at `~/.agents/heman-last-activation.json`, then check the active pointer,
host links and installed doctor. Allow the next five-minute poll when
needed. Distinguish merged, installed and observed host pickup. Report
pending or failed activation separately. Never bypass watcher checks.
Read-only requests stay read-only.

## Workspace and execution

Use the [workspace guide](references/workspace.md) and its `session.py` helper.
Use a host-owned workspace only when the host provides a callable worktree retirement control. Otherwise start from the surviving checkout without `--host-workspace` so the session owns cleanup. Maintain one session per job.
Keep the current branch and workspace visible when they matter. Session IDs,
branch slugs and workspace ownership come from the helper. Never switch or
delete another session's branch. Never read or stage secret files such as
`.env`.

For features, use the [spec guide](references/spec.md) before a plan. For plans,
state each slice's expected behavior, affected files, test and acceptance
criteria. Record nonempty spec and plan files in the current session before their
respective approvals. Entering verify starts checks. After committing the
tested changes, confirm a clean checkout and record the lead's actual
results with `coordinate ID REV verified suite BASE_SHA HEAD_SHA ENV`.
Recheck the candidate before publication. Apply the [delivery performance rules](references/workflow.md#delivery-performance) for sleep prevention, parallel checks, local profile selection and timing. Start each behavioral slice with a failing test and preserve existing
tests and controls. Use characterization tests before refactoring. Stop a slice
on regression, reproduce and isolate it, then rerun its checks. Apply the repo's
quality and security checks. Record the reason for non-trivial decisions.

## Adaptive agent orchestration

At each phase, assess independence, risk, time saved and coordination cost.
When the host permits it and parallel work materially improves speed or
confidence, delegate automatically and show confirmed assignments and results.
Keep small or coupled work local. Follow the [coordination guide](references/agent-orchestration.md)
when splitting work or recovering a stalled assignment. Investigation can run
in parallel within read-only scope. Preserve every approval and review gate.

If a phase runs for five minutes, reassess at the next natural checkpoint
and sooner if progress stalls. Split independent remaining work when useful.
Keep small or coupled work local. Avoid extra polling or a new planning step.
Use the latest applicable result until evidence changes or a required recheck
is due. In verify, read `local_status` from `next` for direct instructions.
Report verified local work once unless further authorized steps remain.

With host support, delegate independent build slices after approval only,
at most four concurrently, with disjoint files and no dependency between slices.
The lead owns Git mutations and reruns each check. Extras deepen a phase and
situational skills handle review, audit and other specialist tasks. Humanizer
runs independently when explicitly invoked. For AI behavior and upstream
contributions, see [specialized engineering checks](references/specialized-checks.md).

### Testing and security requirements

- Never delete, skip, or weaken tests to obtain a passing result.
- Never expose secrets in code, logs, commits, or tool output.
- Validate untrusted inputs and escape values before rendering them.
- Bound network timeouts and retries.
- Ask before changing hooks, CI, or security configuration.

### Specialist skills

Use the relevant specialist within the current phase. For repository tasks,
classify intent even when a specialist is invoked first. Keep one session and one lead
for changes. Reuse existing approvals only within scope. Apply the same delegation decision,
progress reporting, tests, verification and delivery gates across specialists.
Workers inherit their assignment and never restart the workflow.

For example, an `impeccable` read-only critique creates no session or files.
For a redesign, route through the appropriate feature or update lane. Run
specialist setup only within the current permissions. After approval,
combine regression tests with rendered checks at the requested screen sizes.
A specialist invocation alone grants no permission to edit, publish or merge.
If a requested specialist is unavailable, report that and continue only
independent work. Leave standalone non-repository requests alone.

| Need | Skill |
| --- | --- |
| Reproduce an unclear failure | `debugging-and-error-recovery` |
| Design a failing regression test | `test-driven-development` |
| Simplify a verified change | `code-simplification` |
| Design or revise an interface | `api-and-interface-design` |
| Verify a browser workflow | `browser-testing-with-devtools` |
| Clarify domain terms and boundaries | `domain-modeling` |

## Progress updates

Before sending every reply, check for the version, phase and elapsed time.
Include opening messages, questions, progress, pauses and final answers,
even in a short chat with no work steps. Preserve required exact output
formats. If a message is required before loading and the version is unknown,
use “version unavailable”. Use “Elapsed time unavailable” until measured.

In every Heman Dev chat, show the loaded version on the first response
after loading, every progress update and every final answer. Include
read-only discussions, specialist work and resumed chats. For a short
answer, use the prefix once with Chat, Review or Status as appropriate.
Read `metadata.version` from the active skill after silent freshness checks.
Substitute it for the sample version below, even when editing a newer
checkout. Refresh the label on reload. Never infer it from Git or examples.
If unavailable, say “version unavailable” and respect the freshness gate.

Italicize the entire update line, including the prefix, dash and description.
Start every update with **Heman Dev · v4.0.19 · Phase** — followed on the same line by
a regular-weight description. Use the actual phase, such as Explore, Plan,
Build, Verify, Review, Ship or Merge. Use light mint green (#A7F3D0) for
the whole line only when native inline color is supported and contrast is
good. Otherwise use the default text color. Keep the prefix bold in either case.

_**Heman Dev · v4.0.19 · Build** — Implementing the changes. Elapsed 0m 02s._

_**Heman Dev · v4.0.19 · Verify** — Build took 2m 34s. Running the tests. Elapsed 2m 34s._

Start at the turn start when available, otherwise the first reliable clock
reading. Read that clock again just before each reply. Append “Elapsed”
and the duration since that start, including transitions, reporting and
idle waits. Keep this turn total distinct from any longer job total across
resumes. Use only in-memory readings, without network or file access.
Never substitute command runtime for elapsed time. For sequential steps
use shared boundaries. Account for gaps as measured transitions or waits.
For whole seconds, round down cumulative readings relative to the start
before subtracting adjacent boundaries so displayed rows reconcile.

Time each user-visible step, including multiple milestones within one
phase. Capture start and end readings from the same clock in memory,
preferably monotonic, from starting work through confirming its result.
At the next transition, name each completed step and its duration before
describing the new work. Keep the timer running across interim updates.
Use whole elapsed seconds, then divide by 60 and pad the remainder to two
digits (68 seconds becomes 1m 08s). Never estimate. If readings are missing,
inconsistent or lost on resume, report “time unavailable” for affected
durations. Preserve confirmed results without writing timing files.

Pause work timing during idle external waits and waits for the user.
Measure these separately and resume work timing when work restarts.
When other work continues, time that work instead of counting an idle wait.
Keep pending, failed and blocked steps distinct from completed ones.

In one or two sentences of plain language, explain what you're doing and why. As work
advances, lead with the result and next step. Update on phase changes,
meaningful findings, blockers or approval requests. Skip routine tool calls
and unchanged waits. Summarize commands unless the exact command matters.

For a failed check that affects the work, explain the impact, what can
continue and how you'll investigate or recover. Call a step blocked only when
it cannot proceed. Name what would unblock it.

_**Heman Dev · v4.0.19 · Verify** — The toolchain check failed. I can still compare the bindings while I check whether Rust is available for the build. Elapsed 0m 12s._

For longer tasks, use a short milestone checklist at meaningful transitions.
Count completed milestones only when the total is known. Otherwise omit the
count. Mark work complete only after confirming the result.

_**Heman Dev · v4.0.19 · Build** — 1 of 3 milestones complete. Elapsed 0m 42s._

- Done · Reproduced the failure · 0m 42s
- Now · Updating the parser to handle empty input
- Next · Run the regression suite

## Delivery

Independent review is mandatory before shipping and merging at every risk level.
Follow the [independent review procedure](references/independent-review.md).
Bugbot is optional and supplementary.
After three review corrections, stop automatic retries. Only a device owner
can authorize a single extra local correction or, on explicit request,
a batch of up to three prepublication corrections through the
[recovery procedure](references/recovery.md). Never answer the prompt for them.

Use the [ship guide](references/ship.md) for verification, independent review,
publication and merge. High-risk changes require human review and merge unless every
owner-sensitive-v1 gate in the delivery guide holds. Policy changes always
require human review and merge. After confirmed merge, perform the cleanup steps the
session owns and hand host-owned workspace retirement to the host. Report the
specific reason any cleanup step was blocked.

For merges made directly on GitHub, follow the workspace guide's GitHub
merge reconciliation on coding start and resume. Never clean during a
read-only request. After merge and cleanup, give the PR and completion result.

## PR status

Before any PR status report or approval prompt, even in a new chat, check
each PR separately. GitHub `REVIEW_REQUIRED` alone never identifies who
must act. Keep status requests read-only. Never start, retry or adopt a
job, publish a review, merge or clean up to answer one.

1. Match the live repository, PR, target, base and submitted head to the
   original session. Use `session.py list` in the owning checkout, then
   `session.py status ID` where available. Avoid commands that take the
   writer lock. Check scope, expiry, holds, review and phase. Today's preferences
   cannot authorize an older PR.
2. Inspect live required CI, protections, unresolved reviews and counted
   approvals for that revision. Name failed checks or conflicts. Report
   pending CI as pending, even if GitHub also requests review.
3. Check whether a trusted operator applies. Compare its job, start,
   attempt and verified receipt with the exact candidate and live gate.
   Report running only with current activity evidence. Distinguish a
   pending handoff from a failed or interrupted job. A start marker or
   missing gate alone proves neither progress nor a need for human action.
4. Refresh the live PR before answering. If it changed, recheck affected
   evidence once. Report missing, stale or conflicting evidence as
   unverified and name the gap. For a confirmed merge report the submitted
   head and result, with receipt verification and cleanup shown separately.
   Never request approval for a closed PR.

Name the next actor and action. Ask the user for approval only when a
verified outstanding rule or decision specifically requires that user
and they can act. Cite the rule. Distinguish another eligible reviewer
from the author. During authorized delivery continue through the existing
workflow while checks or operator steps remain.

## Final status

Report the last step's duration with its result. End every timed job with
a compact summary of each step, separate wait rows and total elapsed time.
Include partial results at a pause, label unfinished work and use “Total so
far”. For parallel steps count overlapping time once in the total using
the job's start and end readings. Use “time unavailable” for an unknown
total. One step without waits can show its duration and total inline.
For a short chat without steps, the inline elapsed label is the summary.
If a duration cannot be measured, keep the label and state the gap.

_**Heman Dev · v4.0.19 · Chat** — The default branch is main. Elapsed 0m 03s._

_**Heman Dev · v4.0.19 · Chat** — No edits requested. Elapsed time unavailable._

Show compact status when it helps. Use the same fully italicized line with a bold prefix as progress updates.
When useful, append the lane and branch. Name the result or blocker and
put the exact next approval phrase on its own line when required.
Use a ready state when work has paused at a gate. The example below applies only when publication still needs permission.

```markdown
_**Heman Dev · v4.0.19 · Verify** — Verify took 1m 08s. All regression tests passed. Elapsed 3m 57s._

Feature · `feat/smart-dictation`

| Step | Duration |
|---|---:|
| Build | 2m 34s |
| External wait | 0m 15s |
| Verify | 1m 08s |
| Total | 3m 57s |

Next · Say `ship` to open the pull request.
```

For a separately enrolled heman-skills guide edit, check the confirmed guide
section of the ship guide before starting. Only an independently reviewed
eligible guide hotfix may use the focused guide tests. Keep all security
checks and full GitHub CI. Without trusted enrollment keep existing rules.
