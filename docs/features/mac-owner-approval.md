# Mac authentication for sensitive task approvals

Proposed for human adoption. The owner chose Mac authentication for the
existing signed application workflow. Keep the protected operator unchanged.

1. Show the exact proposal in a native Mac dialog before requesting a
   signature. Reject ambiguous input, an unexpected profile, expanded
   operations, invalid paths, oversized data or expired authorization.
2. Use a dedicated Secure Enclave P-256 key gated by user presence for each
   signature. Never export private material. Cancellation, key lookup failure,
   missing hardware and expiry during review or signing produce no signature.
3. Return an OpenSSH detached signature in the existing heman-sensitive-v1
   namespace over those exact bytes. Keep operator checks, withdrawal, review,
   manual routes, CI and deployment boundaries intact.

Offline Mac tests use a disposable in-memory key for 1–3, include cancellation,
clock changes, altered bytes and wrong namespace, and compile the release path.
Manual acceptance requires a trusted signed installation isolated from
agents, enrollment, inspection of the displayed scope, cancellation and a
successful fresh authentication on hardware. Verify the result with the
protected operator. No live enrollment, production activation or rule changes.
