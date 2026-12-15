# Signed application operator rollout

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

## Mac owner authentication

A [native Mac signer](mac/README.md) can produce the existing OpenSSH
signature with a device-protected key. It requires an isolated owner
session and separately provisioned release. Keep the same protected
signer list, expiry, withdrawal, review and qualification requirements.
