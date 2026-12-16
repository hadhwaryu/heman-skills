# Security

## Assets

- Integrity of skill/procedure text agents will follow (supply-chain of instructions).
- Local machine secrets the agent must not read while using this pack’s hooks pattern (copied into product repos via onboard).
- GitHub repo access (push/PR) for maintainers.
- Optional: URLs/files passed into `audit-a11y.sh` (user-supplied targets).

## Secrets inventory

| Secret (env var name) | Used by | Where it's stored | Scope / least privilege | Rotation |
|---|---|---|---|---|
| _(none required by this pack)_ | — | — | Skills are markdown + optional local scripts | — |

Product repos that consume this pack keep their own secrets. This repo must not gain tracked `.env` or key files.

## Trust boundaries

**Untrusted inputs (this pack):**

- Skill text and agent prompts (LLM may follow malicious or confused instructions) — mitigated by Craft security floor + product-repo hooks when onboarded.
- CLI args / URLs / file paths to `skills/extras/accessibility-engineering/scripts/audit-a11y.sh`.
- Content of target pages/files scanned by axe/pa11y (fetched at pinned npx versions).
- Git remotes / PR bodies (human + agent authored).

**Output channels:**

- Skill markdown in the repo and via symlinks into Codex, Claude Code and Cursor skill directories.
- Script stdout/stderr (a11y JSON/text; idea-refine JSON status).
- Git commits and GitHub PRs.

No HTTP server, no DB, no outbound product API from this repo itself.

## Threats and mitigations

| Threat | Where | Mitigation | Test |
|---|---|---|---|
| Secret leaked into commits or agent context | hooks / git | `.gitignore` secret patterns; `guard_read` / `guard_shell`; gitleaks on ship | E7: hygiene test; hooks deny smoke |
| Agent follows harmful procedure from edited skill | `skills/**` | Independent review for every change and human review for high-risk paths | `tests/test_v3_workflow.py` covers the written rules |
| Path traversal / unexpected file via a11y script | `audit-a11y.sh` | Script validates mode; review before expanding | [VERIFY] add arg validation tests at E7 |
| Supply-chain via `npx` axe/pa11y | `audit-a11y.sh` | Versions pinned in script (`AXE_VERSION`, `PA11Y_VERSION`) | Manual pin review |
| Skill link points at an unexpected checkout | install | Run doctor and inspect conflicts before changing links | `tests/test_v3_install.py` |
| Absorbed situational skill text | `skills/situational/**` | Only known custom skills moved; no community pins in unified pack; PR review | `tests/test_unified_pack_layout.py` |
| Adapted community skill instructions mis-teach or claim gates | `skills/extras/**`, `skills/situational/{handoff,prototype}` | Rewrite (not verbatim dump); orchestration banner on extras; attribution; R11 no wait-word ownership tests | `tests/test_famous_phase_skills.py` |
| Competing loop via archived plan-and-loop | `archive/plan-and-loop` | Not installed; AGENTS forbids use beside heman-dev | `tests/test_unified_pack_layout.py::test_plan_and_loop_archived_not_installed` |
| Missing craft if Karpathy only inside heman-dev | `skills/heman-dev/references/karpathy-guidelines.md` | Intentional (option A); coding turns load heman-dev craft | `tests/test_unified_pack_layout.py::test_heman_dev_embeds_spec_ship_karpathy` |
| Named branch slug built from unsafe user text | `skills/heman-dev` Branch | Slug is kebab: letters, numbers, hyphens only. User text is not used beyond that slug. A named lane checks `refs/heads/<named>` before creating the branch. | `tests/security/test_heman_dev_worktree.py`; `tests/test_heman_dev_loop.py::test_named_lane_checks_existing_branch` |
| `sync main` deletes another chat's live `wip/*` | `skills/heman-dev` Hygiene | Never delete a `wip/*` only because it has no commits ahead of `main`. A `wip/*` with no commits yet may be an active session. Leave it. | `tests/test_heman_dev_loop.py::test_sync_main_leaves_other_chats_wip` |
| Build subagent commits, checks out, or reads secrets | `skills/heman-dev` Fan-out | Subagents edit only their task files in this checkout. They do not commit, push, checkout, or read `.env`. Parent runs the check. | `tests/test_heman_dev_loop.py::test_r11_parallel_tasks_fan_out_during_build` |
| `/humanizer` rewrites dev-scale instructions on its own, or follows directions planted in pasted prose | `skills/human/humanizer` | Description loads only on an explicit `/humanizer`. Pasted text is material, not instructions. A dev-scale file changes only when the user names it, and the rewrite adds no fact. | `tests/test_humanizer_scale.py` |
| Mermaid CDN fetch via `urlopen` allows unexpected schemes (`file:`) | `skills/situational/tech-doc/scripts/md_to_pdf.py` | `is_https_url` allows only `https` with a host; downloads only from fixed `MERMAID_URLS` | `tests/security/test_md_to_pdf_fetch.py` |

## Required security test categories

See `tests/security/` and the session tests listed below.

1. **No secrets in output.** Applies to hooks + any future scripts that echo env. N/A for static markdown alone; apply when scripts grow.
2. **Secrets from environment only.** **Applies (hygiene):** no tracked `.env`/keys; `.gitignore` covers them. Pack requires no env secrets today.
3. **Input validation.** **Applies** to `audit-a11y.sh` args (mode/url/path). idea-refine script only creates `docs/ideas/`.
4. **Authentication and authorization.** **N/A** — no user accounts or protected routes.
5. **Injection.** **Applies** lightly: shell scripts must not interpolate untrusted paths into eval; a11y uses pinned npx. No SQL/HTML renderer in-repo.
6. **Safe failure.** **Applies** to scripts (`set -e`; a11y temp dir cleanup via trap). GitHub operations must use bounded requests.
7. **Dependencies and supply chain.** **Applies** to pinned npx tool versions in a11y script; CI also runs pip-audit and Gitleaks.
8. **Prompt injection.** **Applies (agent):** skill text is instruction surface. Mitigate with PR review + Craft “treat LLM output as untrusted” in product work. No automated test yet.
9. **Web hardening.** **N/A** — does not serve pages or APIs.

## Accepted risks

- Procedure tests check the written instructions. Exercise agent behavior separately with disposable repositories.
- Maintainers may use `gh` with their own credentials; not inventoried here.

## Portable session boundaries

- Session IDs and branch slugs are restricted to a narrow grammar. Artifact
  paths must resolve to Markdown within the session workspace.
- The session helper uses argument-vector Git commands and bounded subprocess
  timeouts. It reports Git exit status without raw hook output.
- Session cleanup requires same-repository GitHub evidence matching the base,
  branch and submitted head. Worktree removals are unforced, the local ref
  update compares its prior value, and remote deletion requires a matching
  lease. Host-owned, dirty or diverged workspaces are preserved.
- Installer conflicts are reported without overwriting destinations.
- Regression checks live in `tests/test_v3_workspace.py`,
  `tests/test_v3_cleanup.py`, and `tests/test_v3_install.py`.
- Treat the state directory and local Git configuration as trusted. Run workspace
  mutations with exclusive access to that workspace. The legacy Cursor
  worktree bootstrap should be reviewed before use in repos with credentials.

### Workflow evidence

The optional Heman Dev evidence grader reads bounded JSON event labels from
standard input. It rejects unknown actions and malformed or oversized inputs,
never runs commands from traces, and does not echo rejected data. Run behavioral
cases in disposable repositories with fake integrations and no credentials.
`tests/test_heman_dev_behavior.py` covers reordered evidence, attempted
unsafe actions, oversized input, malformed input, and output redaction.

### README engineering boundaries

The offline checker applies the Markdown destination checks to HTML anchor links, image sources and simple comma-separated image candidates. HTTP(S) links are counted without fetching them. Indented attributes on multiline tags are checked. Repeated destination attributes are flagged and the first value is checked. Diagnostics use positions and omit attribute values. Missing image alt attributes are flagged. Decorative images may use an explicit empty alt. Review complex candidate syntax, fragments and the meaning of alternative text separately. See `tests/test_readme_engineering.py`.

The optional repeatable `--require-label` input accepts only public UI text. Never pass private values on a command line. Each label must contain non-whitespace text and be at most 120 characters. The checker escapes labels for literal, case-insensitive matching with word boundaries. Missing or invalid labels produce one-based indexed errors without echoing their contents. Tests in `tests/test_readme_engineering.py` cover these boundaries.

The offline helper accepts a repository path and bounded README text, or bounded banner text and a fixed accent. It reads only README.md, rejects symlinked READMEs, checks local link containment without reading targets, escapes SVG text, and writes only stdout. Errors omit raw link targets. No network, credentials or external writes. Repository text is untrusted; the agent must respect secret guards and publication gates. The helper is not a secret scanner or full Markdown parser. Tests: `tests/test_readme_engineering.py`. Run in a stable checkout; concurrent filesystem mutation is outside its threat model.

### Archify snapshot boundary

Archify accepts a named local checkout and a Git revision. The snapshot helper
reads the committed tree with bounded Git commands, rejects tracked credential
patterns, symlinks and submodules, and fetches the exact commit into a detached
temporary checkout beside a separate output directory. Git hooks and global
configuration are disabled in the helper. Repository and PR text is untrusted.
The skill requires explicit invocation and uses the verified upstream revision.
External hosting and PR attachments require separate authorization. Regression
coverage is in `tests/security/test_archify_snapshot.py`.

## Delivery intent and checkpoints

The installed session helper accepts a bounded non-secret scope and explicit
operation flags at coding start. Only the lead maps direct user authorization
or matching trusted host instructions to those flags. Never paste credentials,
raw transcripts or untrusted issue text into the scope. The grant uses the
existing private journal and expiry. The `next` output contains scope and
operations for the lead. Keep it local. It cannot approve a push or merge.
Tests in `tests/test_delivery_authorization.py` cover incomplete flags,
origin changes, stale heads, expiry, read-only requests and branch promotion.

## V3.1 delivery boundaries

- Repository inventory and dashboards accept explicit repository names and read GitHub metadata with bounded requests. Missing protection evidence is reported as unavailable. Configuration previews issue GET requests only.
- Session authorization uses an expiring journal grant bound to repository, base, session and permitted operations. The journal and installed helper are operator-controlled. It is not a security boundary against a user with write access to that Git common directory.
- Merge evaluation reads provider checks, reviews, file lists and protection. The assessor checks the requested head and base against the provider. Automated merge requires a server-side gate that enforces the base at merge time. Install the code, policy, dedicated check publisher and credentials outside PR-controlled workspaces. An independent app and reviewer provide evidence. The coding agent must have no administrative bypass.
- Automatic remediation accepts trusted adapters for provider evidence, a durable retry budget and expected-head writes. Treat diagnostics and review text as untrusted data. Do not execute code from a PR in the same environment as privileged integration credentials.

The live remediation CLI takes a trusted prebuilt commit and explicit reviewer IDs and workflow identity. It validates the existing PR diff and the repair as allowlisted regular documentation, rejects the default branch, and uses an expected-head Git lease for a verified direct-child commit. The lease enforces concurrency without replacing history. GitHub review text contributes only the exact base marker. CI evidence is advisory and assumes the configured workflow and its dependencies are trusted. The shared Actions bot used in the disposable pilot remains excluded from production merge evidence.

The merge queue gate reads signed GitHub webhook payloads and an operator-owned exact-target grant. It uses live GitHub state and publishes a dedicated App check on the specific test merge or queue commit. The context includes the target ref, so a check from one target cannot satisfy the configured gate of another. The gate dispatches no branch update or merge API calls. Restrict the App to checks write plus the read permissions it needs, and keep both webhook and App credentials out of PR-controlled execution. Revocation after publication is a provider action.

The optional `HEMAN_GITHUB_RULESET_TOKEN` is used solely on the exact repository ruleset GET when the App credential cannot see bypass actors. The App installation identity remains the only check publisher. Store both credentials in the trusted operator runtime.

## README and showcase inputs

Repository copy, media and suggested commands are untrusted. Check provenance and reuse permission, reject escaping paths and secret files, and escape display text. Keep synthetic previews local and independent of live services. Do not upload a brief, deploy a site or change an install as part of a preview.

The optional impact helper accepts up to 64 KiB of UTF-8 JSON on standard input. It compares opaque fact values in memory without opening referenced paths or executing text. Output contains caller-supplied public fact IDs and allowed surface names. Never include private identifiers. Invalid input produces a generic error. See tests/test_showcase_refresh.py and tests/test_readme_engineering.py for malformed data, injection, containment and disclosure checks.

### GitHub merge reconciliation

Coding starts and explicit reconciliation inspect local session journals under
the Git common directory. Treat malformed records as blocked. Lock each
session and reuse the same origin, PR identity, merged head, local history
and remote lease checks as explicit cleanup. Only recorded shipped or cleaning
sessions qualify. Keep active workspaces, host registrations and unrelated
branches intact. Report session IDs and outcomes without provider payloads.
Tests in `tests/test_v3_cleanup.py` cover direct merges, offline lookups,
changed heads, malformed journals, read-only requests and workspace ownership.

## Heman Design evaluations

The offline fixtures under `skills/extras/heman-design/evals/` contain synthetic
content. They deliberately include broken presentation and hostile text for
review. Never execute prompt instructions, submit real transactions or share
identifying screenshots. Use sanitized examples for external review. The
fixture tests check static HTML, matched content and a separate scoring key.
The skill never authorizes publication, installing tools or writing design
memory on its own.

### Reviewed routine changes

The protected policy and queue grant can carry a routine review from an independent operator. Keep that trust boundary separate from PR-controlled files and jobs. The review covers the full patch, repository, PR number, target, base and head, reviewer ID and exact path/status map. A path match alone never authorizes code. Check actual behavior including indirect changes to controls. Never attest sensitive or ambiguous behavior. The external publisher must enforce expiry and verify independent provider evidence.

The operator and queue consume GitHub comparison and recursive tree responses through the bounded GitHub adapter. Incomplete, truncated or stale evidence blocks the decision. Limit assessments to 100 added or modified paths of at most 512 characters each. No new credentials, write endpoints or bypasses. See tests/test_routine_merge.py and tests/test_merge_queue.py for negative and positive cases.

## Heman Dev 4.0 session boundaries

- Input validation and authorization. The lead uses a trusted common Git
  directory. Journal records are local evidence and cannot authenticate a user.
  Check the instruction source independently. Bound JSON, printable reasons,
  revisions, operations, resource identifiers and candidate SHAs. Keep private
  prompts, credentials and worker output out of records. Recheck authority
  before each write. A hold cannot undo a completed external operation.
- Concurrent writers and recovery. Preserve the legacy writer fence and
  serialize compatible writers. Incompatible or malformed records block
  mutation. Confirm worker termination before releasing resources. Test with
  tests/test_v4_session.py and tests/test_v4_coordination.py.
- External writes. Existing documentation repair requires publication and
  remediation plus exact operator attestation after independent review.
  Protect the operator and its evidence from untrusted jobs. Recheck the
  current PR and grant, retain the expected-head lease and durable budget.
  No new network operations, credentials or merge privileges. Mock the
  provider in tests/test_v4_dashboard.py and test_github_remediation.py.
- Behavioral grading. Treat observed events as untrusted bounded JSON,
  never executable commands. Exercise malformed and repeated events in
  tests/test_v4_behavior.py. A passing fixture proves no live permission.

## 4.0.1 cross-path controls

- Authorization and concurrency. Apply local-only in one journal mutation.
  Validate affected worker identifiers. Require observed Git base, clean
  checkout and HEAD for optional check reuse. See test_v401_session.py.
- Provider writes. Reserve the operator fix in the lead journal under its
  writer lock. Keep SQLite as a second ceiling. Authenticate scope before
  reservation and push. Recovery changes only local evidence after checking
  provider identity and exact revisions. See test_v401_delivery.py.
- Destructive cleanup. Check the target ref and provider result ancestry,
  parents and tree before retirement. Git may fetch a missing target object
  without updating a branch. Operations have timeouts and the rewritten
  history check is bounded. See test_v401_cleanup.py.
- Activation. Only a trusted operator supplies full approved tree and merged
  commit IDs after checking GitHub. Recheck fetched main, tracked blob IDs,
  file modes and managed symlink destinations. The helper writes a versioned
  snapshot and changes only the common active pointer. Preserve the previous
  directory. Protect the local home and Git database from untrusted writers.
  No new credentials or dependency. See test_v401_activation.py.
- Browser tests use synthetic accounts in disposable profiles. Never put
  personal preferences or credentials into the fixture.

## 4.0.2 transition checks

- Treat review bodies as untrusted evidence. A missing marker cannot turn a
  trusted veto into permission. Exercise conflicting reviews, comments,
  stale revisions, dismissal and fresh approval through GitHubReview and
  queue admission in tests/test_github_review.py.
- The local operator must reconcile attempt counts against the journal,
  PR history and operator ledger before supplying migration counts. Both
  PR and review counts are bounded to 0–3. Unknown usage leaves no automatic
  allowance. Never accept counts from PR text. Preserve existing limits.
- A lead replacement requires a reserved attempt bound to the candidate.
  Recheck the clean checkout and grant before publication. Preserve an
  unpushed fix on cancellation. A stop during a hold records the observed
  termination only. It cannot accept work or release the hold.
- Treat generated Python bytecode as untrusted. Never execute it to verify a
  snapshot. Stage clean content from Git before reusing an installation with
  cache artifacts. Reject altered sources and unexpected links. Exercise
  repeated installs in tests/test_v401_activation.py using disposable homes.

## 4.0.3 decision and retirement evidence

- Review ordering uses provider submission times across pages, including
  changes requested and dismissals. Deny ambiguous chronology. Exercise
  both consumers in tests/test_github_review.py.
- Treat local artifact paths and contents as untrusted. Require bounded
  nonempty Markdown within the checkout and match its SHA-256 at approval.
  A recorded suite identifies the revision, base, candidate and environment.
  It cannot authenticate a human decision or prove tests ran. See
  tests/test_v403_evidence.py and tests/test_v403_matrix.py.
- Check branch and worktree HEAD history before removing a workspace.
  Preserve unverifiable history and unexpected work on retry. Exercise
  detached commits in disposable Git worktrees in tests/test_v3_cleanup.py.

## Local release watcher

The installer copies only two reviewed Python files into a private release
directory. Its writes include the user LaunchAgent plist, previous job
backup and lock. Reject foreign configurations and unsafe paths. Only the
operator installs a new watcher. Run it in isolated Python mode with the
existing gh credential helper and a temporary bare Git repository. The
watcher does not run fetched scripts, publish checks or merge PRs.
Treat GitHub metadata, review bodies, version fields and Git objects as
untrusted. Use bounded commands, explicit repository and main, compare
trees across squash rewrites and recheck the tip before switching. Store
local status and activation metadata without API payloads or credentials.

Owner sign-off means a merged PR attributed to the hadhwaryu user with
no reported auto_merge. GitHub attribution cannot distinguish an interactive
click from credentials acting as that user. Never grant a merger the owner's
identity. Any returned change request blocks polling pending investigation.

For the external receipt route, a separate trusted operator
must provide HEMAN_OPERATOR_RECEIPTS and a read-only <merge_sha>.json in
a root-owned directory with protected ancestors. Its exact fields are
repository, number, base_ref, base_sha, head_sha, merge_sha, tree, method
(SQUASH), eligible, server_enforced, counted_approval (all true), and
reviewer_id. See watch_release.automatic. Require an independent GitHub
approval of that head with a matching Heman-Base line and restrict actual
changes to eligible root docs. A receipt is external evidence after merge,
never authorization to merge. Version changes remain human-only. No
publisher, permissions or production enforcement are provisioned here.

Run test_install_watcher.py, test_watch_release.py and test_activation_flow.py
under pytest for migration, failure handling, evidence rejection and a
local Git queue simulation through verified release and session cleanup.

## Native auto-merge evidence

The installed Heman Dev helper reads repository settings, effective main rules
and paginated open PRs targeting main through authenticated GitHub CLI GETs
on github.com. Only fixed production names are enforced. The skills repository
is report-only. The audit prints repository names, policy outcomes and numeric
PR identifiers. It never prints provider responses, tokens or PR text.
Queries time out after 30 seconds without retries. Reject responses above
8 MiB before JSON parsing, malformed or missing fields, unavailable evidence,
merge queues and queued requests. See tests/test_native_merge.py for mocked
drift, hostile inputs and recovery. This check cannot grant permission or
replace the operator's final live review.

## Heman Dev 4.0.4 progress and local results

The lead records progress for a current, active assignment by bounded key.
No worker-supplied clock, free text or remote write is accepted. Local clock
values in schema 403 are optional hints. Missing or unreliable time cannot
release ownership, approve a result or authorize delivery. The workers map
and local verification status are advisory. Recheck current suite evidence
against the clean checkout before reporting verified work. The conversation
grader consumes bounded labels only. Optional advice and independent finishes
must preserve turn boundaries, approval order and forbidden-action checks.
See the session, worker and behavior tests in tests/test_v404_*.py.

## Routine patch eligibility

Only the trusted external reviewer can supply the optional heman_patch version.
Treat the provider's file list, commit and tree IDs, modes and blob bodies as
untrusted. Check the complete changed set and compare the full release files
against exact line substitutions from the base. Limit each encoded blob to
128 KiB before strict Base64 and UTF-8 decoding. Use the existing bounded
GitHub reader. Missing content or ambiguous evidence never permits merge.
No new writer, deployment permission or bypass is introduced. Exercise
mixed changes, stale evidence and malformed responses in tests/test_patch_release.py.

## Owner-confirmed local corrections

The owner-review action trusts the local Mac account owner and a trusted
installed helper. It uses macOS device owner authentication through the
system Swift toolchain, with a fixed program, separate prompt argument and
100-second timeout. No credentials enter Python, the repository or the
journal. The journal keeps the session, revision, branch, target, base, head,
ordinal, time and named correction. The receipt records local consent only.
It cannot establish GitHub identity or authorize delivery. A missing toolchain,
refusal, unsupported platform or stale verification fails closed. Never run
candidate code to obtain a real approval. Tests in tests/test_owner_retry.py
mock authentication and check invalid requests and changes during approval.

## Delivery endpoint assertion

The lead derives `start --expect-endpoint` from trusted user instructions.
Only local, publish and merge are valid. A disagreement with explicit flags
stops before reconciliation and workspace changes. The assertion cannot
grant permission, establish ownership or certify operator controls. Existing
grant validation remains mandatory. The offline matrix in
`tests/test_delivery_authorization.py` covers omissions and expansions.
### Optional review batches

Only an explicit owner-batch request may create a local 24-hour window.
The native prompt states the maximum of three, including the first use.
The trusted journal records the batch scope, start time, ordinal, reviewer
label and reviewed head. The label is lead-supplied audit data, never proof
of review. Require separate independent evidence. A continuation checks
the prior head's ancestry and the unchanged scope under the session lock.
A one-shot confirmation never grants a batch. Neither path authorizes
publication or merge. See tests/test_owner_retry.py.

## Signed sensitive applications

The external operator reads a bounded owner-signed JSON proposal and an
OpenSSH signature from a protected per-repository directory outside the
checkout. The owner controls the signer list and withdrawal. The agent
must have no signing key, signing agent access or write access to this
directory. Only an isolated trusted lead may write review receipts. Never
run candidate code with those permissions. See the
[installation and withdrawal procedure](../automation/owner-sensitive/README.md).

The proposal contains task metadata and paths. Exclude secrets and personal
data. Treat repository content and journal values as untrusted. A signed
path cannot establish semantic scope. Require independent review of the
whole diff. Reuse existing publication, GitHub review, check, squash and
retirement channels with separate credentials and no new permissions.
Tests in test_owner_sensitive.py cover altered input, expiration and
withdrawal. The staged operator smoke test exercises the provider boundary.

### Signed hotkeys and isolated consent pilot

Treat native key interception as sensitive. Require signed purpose, explicit
paths and specialist review. Reject standalone coordinator edits and any
unlisted native path. Test proposals in tests/test_owner_sensitive.py and
local and provider path checks in the staged sensitive_smoke.py suite.
The disposable pilot reads a separate owner signature, session snapshot
and independently pinned synthetic README manifest. Revalidate before
each pilot GitHub check, approval and single squash. Keep all receipts
and attempt markers isolated. Test stale state, revocation, scope and
identity mismatch in tests/test_owner_sensitive.py and provider failures
with the pinned pilot gate tests. No pilot credential belongs in production.
## Mac owner signing

The optional [Mac signer](../automation/owner-sensitive/mac/README.md)
accepts up to 16 KiB of sorted proposal JSON on standard input. Treat the
whole proposal as untrusted. Display the validated immutable bytes, reject
duplicate fields and unsafe text, check time before and after signing and
stop on cancellation. Use only a protected owner session and a dedicated
code-signing identity with isolated data protection keychain access.

Enrollment writes a nonexportable device key to the owner's keychain.
Public output is an allowed-signers entry or a detached signature. Treat
the latter as sensitive authorization evidence. Keep it out of logs,
agent workspaces and repository history. The signer has no GitHub access
or trust-store writer. A compromised or shared login, misleading prompt,
untrusted installation or missing isolation blocks deployment. See
tests/test_mac_owner.py and tests/mac/Fixture.swift for offline checks.

### Verification after clarification notes

The advisory `reuse-candidate` checkpoint requires a previously verified
suite and only notes since its revision. The CLI validates decision history,
target, selected base, clean HEAD and the exact stored environment label.
The lead must independently confirm unchanged test inputs and environment.
A label alone cannot establish either. Only explicit matching suite reuse
updates the evidence revision. Publication still requires current checks,
authority and review. See tests/test_adaptive_checkpoints.py.

### Heman Dev version preparation

The lead supplies the verified 40-character main commit to
`skills/heman-dev/scripts/release_version.py`. The helper checks the local
origin/main tip. Only `--apply` writes metadata in changed skill directories,
the corresponding test pins and Heman Dev progress examples when applicable.
Directory names come from the base catalog with strict slug validation.
The watcher compares Git manifests and reads changed skill metadata as data.
Catalog changes need operator inspection. Activation still requires review
and CI for intervening merges and verification of the installed links.
See tests/test_catalog_versions.py and tests/test_catalog_watcher.py. It rejects linked, oversized or inconsistent
inputs before editing. No fetch, staging, credential use or activation
occurs here. For heman-skills publication sessions, verification compares
the committed skill with the selected main base and checks the heading
and test pins. A version grants no delivery permission. Exercise stale
bases, links, invalid versions and activation in tests/test_dev_release_flow.py.

## Test output and remote retirement

Run tools/test_worktree.py from a trusted checkout with a trusted Python
environment. The runner inherits the test environment, suppresses bytecode
and pytest caching, and directs coverage into a private temporary directory.
It never sweeps the checkout. Tests can still create files or execute code.
Use offline providers and keep production credentials out of the process.

Remote branch listings are untrusted. Require the reviewed tip before a
leased deletion and confirm absence afterward. After recorded retirement,
any reappearance blocks local removal, even at the original commit.
See tests/test_delivery_lifecycle.py for interruption and preservation cases.


## Selected documentation operator evidence

Only when HEMAN_OPERATOR_RECEIPTS is absent and GitHub identifies the pinned
production merge bot, the watcher checks the selected operator's private
verified record under ~/.local/share/heman-production/selected-heman-skills-reviews.
The owner can modify that file. It cannot authorize activation alone. Verify
the repository and owner IDs, docs mode, session format, branch, PR, base,
head, merge and tree against provider and Git evidence. Require the recorded
review and check IDs, pinned reviewer and gate app, exact review header and
base marker, successful CI and a single-parent squash modifying only existing
regular root documentation. Reject missing, ambiguous or unsafe evidence.
Never fall back from a configured external receipt source.

The watcher only reads evidence. It cannot grant publication or merge access.
Pin changes and watcher upgrades require human review. See test_watch_release.py.

## Local verification runner

The stable Python environment and installed scan tools are trusted. Run
only in a reviewed checkout without operator credentials. The optional
README base and the mutually exclusive reviewed guide base, head and tree
are full lowercase Git SHAs. Guide selection requires a clean single commit,
matching main and both origin URLs, two existing regular files, bounded UTF-8
blobs and the same guide and metadata checks as the watcher. Recheck after
tests. Ineligible candidates default to full verification. Stop on drift. Verify the live branch, exact
review and delivery grant separately. Local Git checks can only narrow
test selection. They cannot grant publication, disable scans or waive CI.
Coverage goes to private temporary storage. The macOS assertion prevents
idle system sleep only and expires automatically. Tests in
tests/test_efficient_delivery.py cover profile selection and scan failures.

## Confirmed skill guides

The separately installed operator displays the PR and exact base, head and
tree on macOS. Only an explicit owner choice within 90 seconds permits the
protected review, gate and squash. Cancellation, errors and changed revisions
stop delivery. The watcher independently checks the exact guide and metadata
blobs, local record, matching review label, GitHub identities, CI and history.
Changed-line filtering supplements human review. Never rely on keywords to
classify risk. See tests/test_confirmed_skill.py and tests/test_watch_release.py.
