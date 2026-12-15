# Signed application operator rollout

[Repository automation](../README.md) · [Mac approval tool](mac/README.md)

This directory contains a proposed change to the separately managed production
operator. It is inactive in the repository. Human review and merge are
mandatory. No account, permission, key, ruleset or profile is provisioned.

## Stage outside the candidate checkout

After adoption, use the reviewed merge and a disposable copy of the protected
operator source. Verify the existing SHA-256 values before applying the patch.
Stop on drift and review the updated integration.

| File | SHA-256 |
| --- | --- |
| deliver.py | 2993e45899b02faae6d251da3e7093c23854e7d6401c4bc5d1002aab9c836da8 |
| prodgate.py | 1b58794d54728f2d6cc61d2dd6a6871513e8f3a86efd68b980cd48bd8e20ae49 |
| routine.py | e574a8728d76a3efc003395f41b0b99cc402b1f79a3aac64a54eee853a80f554 |

Apply production.patch with git apply --check then git apply from that copy.
Copy ../owner_sensitive.py and sensitive_smoke.py beside the three files
and the existing test_prodgate.py. Run python3 -m unittest sensitive_smoke
test_prodgate in isolation. The smoke test supplies fake GitHub and session
data and replaces signature execution. It is not a live delivery test.

## Owner trust and withdrawal

Use a separate owner-controlled signing environment. Keep the private key and
signing agent inaccessible to agents, candidate jobs and the production
operator. Only a trusted administrator may write /etc/heman-sensitive and
its ancestors, per-repository directories, signer lists and approval files.
Do not use symlinks. Keep the production operator and receipt store isolated
from candidate code. Do not activate if that isolation cannot be enforced.

For each qualified bare repository name, the owners file under
/etc/heman-sensitive/REPO must contain only the owner's pinned OpenSSH public
key for principal hadhwaryu and namespace heman-sensitive-v1. Provision this
list separately after the pilot. The absence of a directory or signer fails
closed. Do not enable any new repository through this procedure.

Review the exact proposal output in a trusted viewer. Check the new session,
main base, repository, explicit task, paths, operations and expiry (at most
24 hours). Decline ambiguous text or an existing PR. The owner signs the
unaltered JSON bytes using OpenSSH detached signing in namespace
heman-sensitive-v1. Deposit SESSION.json.sig and then SESSION.json in that
repository's protected directory. Publish only one immutable pair per session.
Remove SESSION.json to withdraw, hold the session, reconcile any operation
already dispatched and never restore the pair. A withdrawal cannot undo an
accepted GitHub write. A new scope or expired task needs new authorization.

Permitted paths form a ceiling within the existing application surfaces and
root companions. File modes, directory structure, source size, tree equality,
review, CI and server controls remain mandatory. Sensitive terms alone no
longer veto signed application behavior. Trusted reviewers must inspect all
behavior and reject exclusions even in permitted files. The receipt records
the lead's report of their review. It cannot prove reviewer independence.

## Qualification and rollback

Run the separately authorized disposable pilot from the feature specification.
Require target and head enforcement without bypass, stale review rejection,
a counted independent approval, protected squash and verified cleanup.
Verify each intended profile independently. Stop if any other writer can
alter trust files or if a human-only rule applies. After qualification,
an administrator deploys the reviewed files together to the protected
operator, appends global.md to the global Codex instructions and verifies
the installed Heman Dev version. Do not enable native auto-merge.

To disable, hold active sessions, withdraw signed files and reconcile any
started job, provider state and receipts. Remove the global exception and
restore the previous operator as one reviewed unit. Preserve audit evidence.

## Isolated pilot for signed delivery

Only after human adoption, use a fresh, separately authorized update session
in hadhwaryu/heman-personal-merge-pilot (1496609423), targeting main.
This public fixture changes only README.md in one commit. Use synthetic
text with no customer data, source code, credentials or internal identifiers.
Never add the pilot to production profiles. Never reuse the old job or
modify its service. The pilot tests signed authorization and provider
enforcement. It cannot replace production profile checks.

1. An administrator isolates a disposable copy of the pilot from all
   candidate code, production credentials and active launch agents. Verify
   job.py SHA-256 ff2a6b5399cb5b638a09109cf11b30d99a13d43f4477ff1ece6840e23ff5ab3d
   and gate.py SHA-256 2dbea22f549ff9ceb9bc0d596e3a8ab1f5669e06115e477b2781291a967c4d9a.
   Check and apply pilot.patch there. Copy the reviewed owner_sensitive.py
   and sensitive_pilot.py beside them. Use only independently verified
   pilot identities, worker paths and isolated state. Stop on any drift.
   Copy pilot_smoke.py to the disposable pilot and run
   `python3 -EBS -m unittest test_gate pilot_smoke` without credentials.
   It simulates preflight, duplicate start, withdrawal and one squash.
   Run the production smoke tests separately.
2. Verify the exact pilot, exclusive writer, current default branch, rules
   29497601 and 29496954, no queued merge, empty job queue and no open PR.
   Confirm retarget denial and that ordinary branch writes still work.
   Require a fresh grant for publish, remediate and eligible merge with the
   exact sensitive_pilot.SCOPE starting with `owner-sensitive-pilot-v1 `. Use the session helper in the pinned pilot
   checkout. Verify next and the recorded grant. Before build, serialize
   sensitive_pilot.proposal(grant) as sorted UTF-8 JSON and show the exact
   file to the owner. Follow the owner trust controls above using a separate
   /etc/heman-sensitive-pilot directory, owners file and heman-sensitive-pilot-v1
   namespace. The owner signs externally. Recheck sensitive_pilot.authorize
   with fresh grant data before build, on resume and before each operation.
3. Verify the full fixture, obtain independent approval for the exact main
   base, head, tree and README blob, and check delivery before publishing.
   Record the PR. A trusted administrator checks the complete pilot manifest
   against the review, session, expiry, PR, branch and immutable revisions,
   then replaces ADMIN_PIN_AFTER_INDEPENDENT_REVIEW in the disposable
   worker with the SHA-256 of those exact manifest bytes. The unpinned
   template cannot run a delivery. Never derive a pin from queued input.
4. With synthetic evidence first, reject stale review, changed base or
   destination, withdrawn consent, failed checks and uncounted approval.
   Then run read-only preflight and one monitored pilot job. Reconcile
   any start or interruption before further action. Verify the live counted
   review, checks, submitted head, squash parent and tree, remote deletion,
   local retirement and journal completion. Retain the receipt outside
   the checkout. A missing result blocks activation. Never retry a write.
5. Before activation independently validate each intended production
   profile, CI identities and protections. Require the production patch
   tests including native scope, withdrawal and stale evidence. Never
   install pilot.patch or sensitive_pilot.py in production.
## Mac owner authentication

A [native Mac signer](mac/README.md) can produce the existing OpenSSH
signature with a device-protected key. It requires an isolated owner
session and separately provisioned release. Keep the same protected
signer list, expiry, withdrawal, review and qualification requirements.
