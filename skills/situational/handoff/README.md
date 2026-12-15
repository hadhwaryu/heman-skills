# Handoff

[![Situational](../../../docs/images/nav/situational.svg)](../README.md) · [All skills](../../../README.md#catalog) · [Install](../../../README.md#install)

Give the next agent a Markdown brief with the last passing check, the unresolved problem and the next action. Ask explicitly to save a file.

## Example at a failing test

> Brief the next agent. We agreed to keep the CSV format. The header test passes, but quoted commas still split a field. Leave the exporter alone.

**Illustrative excerpt**

| State | Evidence |
|---|---|
| Decided | Keep the CSV format and existing exporter. |
| Passing | The importer reads a header row. |
| Failing | The importer splits `"Denver, CO"` into two fields. |
| Unknown | Whether the parser also handles escaped quotes. |

**Next action** · Reproduce the quoted-comma failure in the importer test before changing the parser.

The complete handoff adds relevant paths, unfinished plan items, commands and trimmed failure output when available. Omit secrets and private configuration values.

## When to use this skill

**Use when**<br>
You are switching chats, pausing work or bringing in a fresh reviewer.

**Not for**<br>
Granting new permissions or sharing private credentials. A handoff preserves existing limits.

**Invoke**<br>
Ask for a handoff in the current conversation. Name any decisions that must stay fixed, then paste the brief into the new chat.

[Skill instructions](SKILL.md)
