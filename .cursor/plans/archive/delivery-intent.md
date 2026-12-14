# Carry explicit delivery intent across phases

Apply the requested correction to Heman Dev. Preserve interactive defaults and human control over sensitive changes.

1. Exercise the documented helper invocation in tests/test_delivery_authorization.py. Verify a bounded grant survives resume, permits publication in verify and requires a recorded PR for subsequent operations.
2. Document early capture and continuation in the delivery instructions. Distinguish missing permission from missing enforcement. Verify the full pytest suite and scan for secrets.

The existing helper already binds the session, repository, base and expiry. Keep its restrictions. No GitHub settings, CI, installed links or other sessions change here. Human review and merge apply to this policy update.
