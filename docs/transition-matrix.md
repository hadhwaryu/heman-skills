# Heman Dev 4.0.3 transition coverage

Run `python3 -m pytest -q tests/test_v403_matrix.py` with the repository's
development environment active. This exercises the session dispatcher in
disposable repositories. The test declares its own expected edges and checks
the production transition and delivery tables against them.

## Phase and operation rules

Each row lists the only destinations allowed by the generic `transition`
command and the only operations eligible for `check-delivery` with a valid
full grant and current evidence. All other combinations must fail. Dedicated
commands also have ownership, authorization and evidence requirements.

| Journal phase | Direct destination | Eligible operation | Dedicated path |
| --- | --- | --- | --- |
| provisioning | None | None | Resume into the lane's initial phase |
| spec | None | None | Approve a recorded spec and promote into plan |
| plan | build | None | Require an unchanged recorded plan |
| build | verify | None | Enter verification with checks still outstanding |
| verify | build | publish | Verify the candidate and record a matching PR to enter shipped |
| shipped | build | remediate, merge-request | Reserve corrections before editing, or verify the merged result for cleanup |
| cleaning | None | None | Continue verified cleanup to complete |
| complete | None | None | Repeated cleanup returns the same result |
| aborting | None | None | Continue a safe abort to aborted |
| aborted | None | None | Repeated abort returns the same result |

Feature starts in spec, update and cleanup start in plan, and hotfix starts
in build. Chat, review and audit create no journal. Aborting unshipped
work requires safe ownership and preservation checks.

## What the test measures

- All 100 ordered journal phase pairs, including self-transitions. Four direct
  edges are allowed and 96 blocked. Another 20 probes reject read-only and
  unknown destinations. All 30 operation pairs include three eligible pairs.
- Each row also tests a hold against every direct phase, delivery operation,
  abort, cleanup and resume. Blocked commands must preserve the journal.
  The harness restores its disposable checkpoint before testing the next path.
- A feature job recovers from an interrupted branch rename, cycles through
  a review correction and a post-publication correction, then resumes
  interrupted cleanup. A separate hotfix resumes interrupted abort.
  The fixture checks the recorded result, retired resources and counters.

The matrix covers the named command and phase combinations. Other suites
exercise malformed input, migration, restrictions, repair budgets and
detached history. The matrix uses real local Git and scripted provider
responses. It cannot establish live GitHub eligibility, client behavior
or all combinations of concurrent failures.

Test interrupted promotion on both sides of the rename. Only resume may
reconcile it. Before the rename, resume returns to spec. After the rename,
it rechecks the proposal before entering plan. Other regressions exercise
base drift when recording an open PR, ignored files appearing during abort,
and index flags that could conceal tracked changes.
