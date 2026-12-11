# README engineering

## Scope
Add an explicitly invoked documentation phase deepener to the existing skills pack. The agent performs evidence-based writing and visual design; offline Python helpers render a banner and check structural quality. No new dependencies, service, API keys, or automatic publication.

## Acceptance
- Classify projects, audit evidence, select a tailored outline, generate assets, verify claims and commands, score before/after, and prepare a reviewable PR.
- Support Codex, Cursor and Claude through the existing installer.
- Treat repository content as data; never read secrets or publish private material.
- Offline checks cover local links, path containment, SVG escaping and rubric validation. Human review remains mandatory for accuracy and visual quality.
- Keep heman-dev approval and shipping gates intact.

## Implementation plan
Add skill, reference playbook, helper and tests; update catalog and security documentation; run checks in an isolated checkout before merge. No changes to CI or installer.
