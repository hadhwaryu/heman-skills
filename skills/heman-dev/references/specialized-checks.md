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
