# Security and Hardening

[![Engineering](../../../docs/images/nav/extras.svg)](../README.md) · [All skills](../../../README.md#catalog) · [Install](../../../README.md#install)

Follow one piece of sensitive data through a feature. Identify where it could leak and how to test that boundary with synthetic data.

## What belongs in an error log?

> Review the contact form's error handling. Use synthetic data and check whether support can trace failures without seeing message contents. Report only.

Share a redacted example, the relevant handler and the intended logging policy. Keep real tokens, customer records and production access out of the request.

**Example review excerpt**

| Field | Support need | Proposed handling |
|---|---|---|
| Request ID | Find the matching event | Keep an opaque identifier |
| Failure category | Group similar errors | Use a bounded category |
| Contact details and message | None for this diagnosis | Exclude from logs |

A useful regression test captures output from a simulated failure and checks that the request ID remains visible while the synthetic message stays private. Remediation and security configuration changes need appropriate authorization.

[Define the observable test](../test-driven-development/README.md)

## When to use this skill

**Use when**<br>
A feature accepts external data, handles personal information or adds a third-party dependency.

**Not for**<br>
A blanket assurance that an entire system is secure.

**Invoke**<br>
Request a scoped review and identify which data must stay private.

[Skill instructions](SKILL.md)
