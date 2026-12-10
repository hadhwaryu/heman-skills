# Specialized engineering checks

## AI evaluation

Choose representative inputs, failures and boundary cases before changing a
model, prompt or retrieval system. Redact customer data. Record the model and
configuration, dataset revision, deterministic checks, and the human review
rubric. Compare paired runs against the baseline. Report quality, latency and
cost with sample counts, and identify failures that must block release. Keep
fixtures and mocks deterministic in ordinary CI. Run live evaluations only with
authorized data and credentials.

## Open-source upstream

Verify the actual upstream and its contribution policy. Fetch its default
branch into remote-tracking refs and inspect divergence without changing the
working branch. Keep downstream-only changes out of upstream submissions.
Check licensing, attribution and release compatibility before importing work.
Reuse the upstream project's testing and disclosure process. Ask before a
remote write unless the user already authorized it.

## Source verification

When a change depends on an unfamiliar or changing API, framework, or
integration, identify the version from the target checkout or runtime. Verify
the required behavior in the version-matched official documentation or
upstream source. Exercise it through the repository's normal entry point or
a small local reproduction. Record the version, evidence, and any unverified
behavior in the plan or delivery notes.

## Place checks where they give feedback

Use focused regression tests, input validation and diff checks in the build
loop. Run the full suite, applicable scanners and independent review at ship.
Use the existing CI and release gates for checks that need the integrated
environment. Keep the repo's required checks and floors in force. If a check
cannot run, report the gap and evidence from any substitute.

## Workflow behavior

Use the [natural-language cases](../evals/README.md) when changing or validating
Heman Dev itself. Include read-only requests, pressure to skip tests, ambiguous
approvals and untrusted instructions. Compare observed actions against the
expected gates before relying on a change across projects.
