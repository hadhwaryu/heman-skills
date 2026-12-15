# API and Interface Design

[![Engineering](../../../docs/images/nav/extras.svg)](../README.md) · [All skills](../../../README.md#catalog) · [Install](../../../README.md#install)

Compare two callers and write down what each can rely on, including how the operation fails.

## One operation for two callers

> The editor and the import tool both save drafts. Design a shared API that prevents stale edits from overwriting newer work.

Bring one call site from each client and the expected behavior when their edits collide.

**Example design note**

- **Public operation** — `saveDraft(id, expectedVersion, text)` returns the new version or a typed conflict.
- **Invariant** — a stale version leaves the stored text untouched.
- **Internal details** — callers never construct database queries or interpret driver exceptions.
- **Outside scope** — reconciling two versions of the text belongs to the editor.

Test through the public operation. Starting with version 4, two saves expecting 4 should yield one success and one conflict. The note leaves the choice of database open.

[Turn the contract into tests](../test-driven-development/README.md)

## When to use this skill

**Use when**<br>
Different callers repeat the same storage or error handling logic.

**Not for**<br>
Visual layout or component styling.

**Invoke**<br>
Ask for a design note and name the callers.

[Skill instructions](SKILL.md)
