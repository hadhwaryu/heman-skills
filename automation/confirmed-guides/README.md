# Staged Mac approval pilot

This PR needs personal review and manual merge. It does not enroll any session.
The patch targets the separate trusted installation. Verify SHA-256 before
applying to offline copies and stop on drift.

- selected_policy.py `6e6a00625080814260964f267566f6435eac860341988069a53be9597e092999`
- selected_operator.py `d4ec139caa5598dd81b29588e0ccae37206dbb9a316e5a12c56f6bef9c16a4ba`

After human adoption, review and install the patched pair and the reviewed
automation/confirmed_skill.py side by side with existing ownership and
permissions. Reinstall the watcher from verified main with
`python3 -IBS automation/install_watcher.py`. Never execute PR code with
operator credentials. Keep previous copies for rollback.

Only then may the owner add the following exception to trusted selected
delivery instructions. Remove it before rollback and reconcile any jobs
before restoring the old tools.

> For future eligible heman-skills guide hotfixes only, authorize the confirmed
> guide procedure in the reviewed ship guide with selected-confirmed-v1,
> mode confirmed, independent review, full GitHub CI and all security checks.
> Allow the 4.0.19 focused local guide profile only as specified in the
> delivery performance rules. Otherwise require full local tests. Only the owner can
> confirm the reviewed revision on the Mac. The trusted operator alone may
> then squash once and the lead verifies and cleans up. All other manual
> routes and exclusions remain unchanged.
