# Incremental Implementation

[![Engineering](../../../docs/images/nav/extras.svg)](../README.md) · [All skills](../../../README.md#catalog) · [Install](../../../README.md#install)

Deliver one usable part of a feature at a time. For CSV export, start with the rows the reader can already see.

## Make each increment usable

> Add CSV export to the orders list. Start with the current page, then support filtered results. Keep the existing view usable throughout.

Bring the approved behavior, any rollout constraints and the checks the project already runs.

**Example implementation sequence**

| Increment | Working result | Check before continuing |
|---|---|---|
| Current page | Export visible orders with headers | Compare IDs with displayed rows |
| Active filters | Export matching rows across pages | Exclude a known nonmatching order |
| Empty result | Export a file containing headers only | Parse it and confirm zero rows |

Each step exercises a complete path through the application. If a check fails, isolate that increment before adding another. Where a flag is needed, specify its safe default and how to revert the change.

[Choose the next failing test](../test-driven-development/README.md)

## When to use this skill

**Use when**<br>
Several layers need to change together or a release needs a gradual rollout.

**Not for**<br>
Deciding which product problem to solve.

**Invoke**<br>
Ask to break an approved change into independently testable steps.

[Skill instructions](SKILL.md)
