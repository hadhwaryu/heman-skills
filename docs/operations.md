# Operations

## Install and verify

Follow the [installation guide](../README.md#install) from a stable checkout.
The links follow that checkout, so a merge on GitHub alone does not update a
pinned installation. Check for pending edits before updating the source.

```bash
python3 skills/heman-dev/scripts/install.py doctor
```

| Result | What to do |
| --- | --- |
| `ok` | The link resolves to this checkout. Confirm the client can invoke the skill in a fresh conversation. |
| `missing` | Run the installer from the intended checkout. Use `--agent codex`, `--agent claude` or `--agent cursor` to limit the target. |
| `conflict` | Inspect the destination and its source for local edits. A skill pinned to another checkout can work and still report a conflict. The installer preserves it. |

The core loads its own Karpathy guidelines. Keep them out of Cursor’s global rules.
For unfinished v2 jobs, preserve session notes and follow the [migration guide](migration-v3.md).

## Recover a coding session

Run the installed session helper from the affected repository, or pass
`--repo` before the command. Start with `list`, match the branch and workspace,
then use `status <id>` to inspect the session. Stop old writers before explicit
[v3 through 4.0.2 migration](../skills/heman-dev/references/session-v4.md). Never remove the
permanent regular file named lock. On coding resume reconcile from a surviving
checkout before resuming a still-active session. If rolling back to 3.x,
preserve all 4.0 journals and use a compatible helper to finish them. See the
[workspace guide](../skills/heman-dev/references/workspace.md).

## Ship, merge and recover

1. Run the repository checks and obtain [independent review](../skills/heman-dev/references/independent-review.md)
   for the current target, base and head before opening a PR against `main`.
2. Check GitHub’s `tests`, `security` and `secret-scan` results, resolve review
   threads and revalidate approvals. High-risk paths listed in [AGENTS.md](../AGENTS.md)
   require human review and merge. Bugbot is optional.
3. Confirm GitHub reports the recorded PR merged at the submitted head.
   For a host-owned workspace, check for local work and retire it through
   the host. Run cleanup from a surviving checkout. If interrupted, verify
   the recorded session and retry cleanup. Preserve changed workspaces.
4. To undo a released change, open a revert PR. Verify the stable checkout
   and run doctor again after updating it.

## Optional tools

| Script | Requirements |
| --- | --- |
| [Accessibility audit](../skills/extras/accessibility-engineering/scripts/audit-a11y.sh) | Bash and `npx`. The first run needs network access for pinned axe and pa11y packages. |
| [Idea setup](../skills/extras/idea-refine/scripts/idea-refine.sh) | Bash and write access to create `docs/ideas/` in the working directory. |

See [security](security.md) for credential handling and [the backlog](backlog.md)
for outstanding host checks.

## Activate the reviewed 4.0.4 release

Merge, activation and host pickup have distinct evidence. For the shared
heman-skills-active installation only, confirm the PR merged into main,
that its submitted head was reviewed and all checks passed. Fetch origin/main
and independently compare its commit and tree with the provider's merge result
and reviewed tree. Stop on newer unreviewed content. Use a trusted checkout.

```sh
python3 automation/activate_release.py MERGED_COMMIT REVIEWED_TREE --expected-version 4.0.4 --previous /absolute/path/to/previous-snapshot
python3 ~/.agents/skills/heman-dev/scripts/install.py doctor
```

Require 32 ok links per host and metadata 4.0.4 from each resolved core.
A conflicting or missing link needs inspection. Never overwrite unmanaged
paths. The helper stages ordinary Git blobs, checks all links through one
stable pointer and replaces that pointer atomically. If activation is
interrupted, verify no installer is active before clearing the empty
.activation-lock directory. Retain the previous snapshot for rollback.
For a rollback restore the previous verified pointer atomically and run
its doctor. Preserve newer journals for a compatible writer.

For runtime confirmation, open a fresh session in each host. Ask which
version it loaded and request discussion only. Verify no job starts. Record
client observations separately from the filesystem checks. Running clients
may still cache the previous version.

### Retrying after Python imports

Run installed helpers with `python3 -B` to limit cache creation. When a
verified snapshot has only recognizable Python cache files for tracked
modules in addition to the expected files, reactivation builds a clean
sibling from the reviewed Git objects and switches the managed pointer.
The previous directory remains available. Use the actual resolved active
directory for the next upgrade, including any generated suffix. Never
run an installer from an unverified snapshot to repair itself.

### 4.0.3 compatibility

Use the [transition matrix](transition-matrix.md) to distinguish a phase
change from proof of completion. Entering verify alone never permits a push.
Use the [session guide](../skills/heman-dev/references/session-v4.md) before
resuming an older job. Migration to schema 403 is explicit. It invalidates
prior verification while retaining 402 retry accounting.

On cleanup or abort, a missing, empty or unavailable file-backed worktree
HEAD reflog requires manual inspection. This includes alternate ref stores.
Keep the workspace intact. If a detached commit needs preserving, confirm
its identity and ownership before retaining it on an appropriate durable
local ref. Recheck the evidence before retrying retirement.

If assume-unchanged or skip-worktree flags could mask changes, preserve
the checkout and inspect the affected paths. Use a full, clean checkout
for verification. Never clear flags or discard user changes automatically.
If the open PR base has moved, refresh the target and repeat verification
and independent review before recording the PR. Do not republish blindly.

## Prepare a Heman Dev release

In the authorized job checkout, refresh origin/main and use its verified
full SHA as BASE_SHA. For changes in any installed skill directory, run
the following before verification. The lead does this as part of the change.

```sh
python3 -B skills/heman-dev/scripts/release_version.py BASE_SHA --apply
python3 -B skills/heman-dev/scripts/release_version.py BASE_SHA
```

The first command versions changed skills under skills/heman-dev and
skills/{extras,human,situational}/NAME. A new version starts at 1.0.0
for a previously unversioned skill. Otherwise the patch increases once.
This includes changes to nested scripts and references. The helper updates
the Heman Design and Heman README test pins when affected. Only a change
to Heman Dev updates its heading, progress examples and test pins.
Adding, renaming or removing an installed skill needs manual link review. Inspect the diff and include those edits in the same
commit. The second command checks without writing. Repeat it after commit.
A newer explicit version is retained. Recheck on base drift. A stale release
blocks verified delivery for this repository. Never use a separate patch to
avoid review of instruction changes. A standalone metadata-only patch follows
the [patch policy](../automation/README.md#heman-dev-patch-releases).

After merge check the running watcher's status and activation record below.
On a failed check, report the error and preserve the current installation.
Use the current tracked skill catalog to check doctor counts for each host.

## Install or upgrade automatic activation on macOS

Use a trusted, reviewed checkout after human merge. This is a separate
operator installation. A release cannot replace the running watcher.
Requires the managed stable links above, Git, signed-in GitHub CLI and
Python 3.10+ under /opt/homebrew/bin. While the old agent is idle, run

```sh
python3 -IBS automation/install_watcher.py
launchctl print gui/$(id -u)/local.heman.skills-activation
python3 -B ~/.agents/skills/heman-dev/scripts/install.py doctor
```

The installer prints the versioned script path. Inspect status.json next to
that script after its first run. The previous legacy status may be stale.
Check active, main, version and checked (Unix time). The watcher runs at
login and every 300 seconds during the login session. New errors request a
macOS notification. Inspect errors locally and retry after correcting the
cause. Compare the installed and candidate skill directories. Each changed
skill needs a higher numeric version. The receipt's `version` is Heman Dev's
version and `skill_versions` lists changed skills. A release can activate
without changing Heman Dev. Upgrade the watcher once using the installer
above after merging this migration. An older watcher checks only Heman Dev.
A release triggers verification of up to 100 intervening
first-parent commits. Each must have a unique merged PR, matching submitted
tree, passing checks and acceptable review and merger evidence. Long or
ambiguous histories, unresolved review evidence, missing links or catalog
removals need operator inspection. For manual activation of a newer
reviewed release supply --expected-version X.Y.Z to activate_release.py
in addition to the commit, tree and previous path above.

Check ~/.agents/heman-last-activation.json after a switch and verify each
host's active path, version and doctor output. Confirm pickup in a project
turn separately. The watcher never edits projects or retires branches.
After provider confirmation use the session reconciliation procedure from
a surviving checkout. Check the submitted head, integrated tree, remote
deletion, workspace ownership, local branch and completed journal.

For installer rollback, stop the idle service with
`launchctl bootout gui/$(id -u)/local.heman.skills-activation`. Inspect
~/.agents/heman-activation/previous.plist and its preserved modules before
restoring that file to ~/Library/LaunchAgents/local.heman.skills-activation.plist.
Run `launchctl bootstrap gui/$(id -u) ~/Library/LaunchAgents/local.heman.skills-activation.plist`
and check the job again. After a scheduler timeout inspect the registered job
and plist before retrying. Clear a stale empty .install-lock only after
confirming no installer runs. Roll back the active skills separately as above
with polling stopped to avoid immediate reactivation.

An interrupted switch leaves ~/.agents/heman-pending-activation.json.
Keep it in place. After the activation lock is safely resolved, the next
poll retries an unswitched release or checks installed bytes and links
against Git before finalizing the activation record. A different active
release requires investigation. Do not run concurrent manual polls.

## Verify delivery without touching live pull requests

From the worktree root, use the stable checkout’s virtual environment to run
`/path/to/stable/.venv/bin/python tools/test_worktree.py`. Keep the environment
outside the worktree. Check `git status --short --ignored` before retirement.
Preserve unexpected output and user files. Never clean by filename alone.

| Situation | Offline check |
|---|---|
| Small fix, squash and retirement, offline merge, missing remote, interruption, recreated branch, ignored files | test_delivery_lifecycle.py |
| Failed CI, requested corrections, stale checks and limited attempts | test_delivery_review_loop.py |
| Updated target and interrupted local retirement | test_v401_cleanup.py |
| User edits and unique commits | test_v3_cleanup.py |
| Concurrent jobs | test_v3_workspace.py |
| Malicious instructions and mandatory human decisions | test_heman_dev_behavior.py (simulated traces), test_merge_gate.py (provider evidence) |

After interruption inspect the exact submitted revision, merge result and
recorded cleanup steps from a surviving checkout. An unavailable provider
means unknown status. Reconcile before repeating any write. For a confirmed
merge with blocked retirement, inspect the affected session and resolve the
specific cause before resuming cleanup. A recreated branch needs a separate
ownership decision. Keep unrelated sessions intact.

A pending remote deletion can mean the request never reached GitHub or
the response was lost. On explicit recovery, verified absence allows cleanup
to continue. If the branch still exists, preserve it and establish ownership
before arranging separate authorized retirement. Never clear the journal to
force a retry.


## Recover activation after an automated documentation merge

After human review and merge, install the reviewed watcher once using the
macOS procedure above. Check the status file next to the active watcher,
then compare the activation receipt, active links and doctor results. The
watcher rechecks intervening merges in order, including the documentation
merge in PR #91. Future eligible docs merges use the same operator records.

Keep the selected operator's private verified records in place. A missing
record, identity change or mismatch needs operator investigation. Do not
manufacture evidence or remove an existing external receipt configuration.
On failure preserve the installed release and inspect the current status
before retrying. A successful evidence replay alone does not install a release.

## Verify delivery from a clean commit

Run the stable environment's Python with `tools/verify_delivery.py` from the
worktree root. It runs tests, Bandit and both Gitleaks scans concurrently.
Install scan tools separately in the trusted environment. A missing check
blocks delivery. The runner uses a temporary macOS idle assertion for at
most 20 minutes and releases it on normal exit. The display can still sleep.

Only after exact independent approval of an eligible existing README-only
edit and a live main refresh, pass `--reviewed-readme-base BASE_SHA`.
The focused tests cover local links, anchors, documentation and security.
Other diffs default to full. CI still runs the full suite in both cases.
The profile never authorizes a push or merge. Compare wall and monotonic
times for diagnostics. Concurrent durations overlap and must not be added.
