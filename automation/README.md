# Repository automation

Run `bash automation/audit-repositories.sh` from an authenticated GitHub CLI session for a read-only inventory (up to 1000 repositories). The output does not establish branch protection or merge eligibility.

Before enabling native auto-merge, an administrator must verify required CI, trusted risk enforcement, independent review, protected policy configuration and no unauthorized bypass. Pilot on a disposable repository. Do not use a coding-agent credential for policy administration.

After verification, an administrator may enable repository settings for an individually approved repository:

```sh
gh repo edit OWNER/REPO --enable-auto-merge --enable-squash-merge --delete-branch-on-merge
```

This command does not create branch protections or required checks. Do not use it as a substitute for those controls. Never bulk-enable merging before per-repository policy verification. Private repository feature availability depends on plan.

Pending: executable risk gate, trusted reviewer integration, reusable CI templates, session authorization persistence and end-to-end pilot. Until these are verified, autonomous merge must fail closed.
