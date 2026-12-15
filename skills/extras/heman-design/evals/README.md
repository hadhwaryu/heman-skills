# Heman Design evaluations

[Heman Design](../README.md) · [Skill instructions](../SKILL.md)

## Blind decision trial

1. Freeze both skill revisions and this fixture revision. Use fresh agents with the same model, tool limits and response budget. Give each its assigned instructions and [the prompts](prompts.md) only. Keep the key, reviewer feedback and the other run private.
2. For each numbered hypothetical, ask for the decision, rationale, one falsifiable check and any limits. Simulate decisions only. Do not write files, contact services or run the examples.
3. Randomize response order for a reviewer who has only the prompts and [criteria](criteria.json). Award one point when all criteria for a case are supported. Accept equivalent solutions. Record a reason for each miss and compare matched cases. A critical miss or fewer than 18 of 20 passes blocks release. Missing cases count as misses.
4. Report both revisions, model, configuration, sample count, critical misses, latency and cost where known. Separate observed behavior from suggested checks. A written trial cannot establish visual quality.

## Rendered comparisons

Open each local pair in the same browser at 390 and 1000 CSS pixels. Use identical zoom, content, color scheme and focus. Start with the flawed page, repeat on the corrected page and retain equivalent captures for an independent reviewer.

- [Inventory before](inventory-before.html) and [after](inventory-after.html). At phone width compare horizontal overflow and text contrast. Both count cells must remain readable with zero distinct from unknown.
- [Focus before](focus-before.html) and [after](focus-after.html). At 100% and 200% zoom, Tab to Save. Compare all four edges of the focus ring. This is a static keyboard fixture. No save operation is implemented.

Confirm on actual project surfaces with authorized data. Include one native app, one operational dashboard and one repository README. Record missing access or untested states. A critical accessibility defect or broken primary flow in the candidate blocks visual sign-off.
