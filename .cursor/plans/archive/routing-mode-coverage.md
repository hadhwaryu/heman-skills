# Catch reversed routing preferences

The user requested a small real PR to exercise automatic delivery. The
standing heman-skills grant covers publication, scoped fixes and eligible
merge into main. Keep routing behavior and repository controls unchanged.

In tests/test_worker_routing.py, pin each preference to its selection rule.
Swap the names in a disposable guide copy. Confirm the existing tests miss
the swap, the new assertions catch it and the original guide passes.
Run the full suite, independent review and CI. Check provider eligibility
separately from local approval.
