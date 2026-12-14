# Handoff

[All skills](../../../README.md#catalog) / [Situational](../README.md)

Give the next person or agent one place to find the goal, the last reliable result and the first thing to do next.

**Use when**<br>
You are switching chats, pausing work or bringing in a fresh reviewer.

**Not for**<br>
Granting new permissions or sharing private credentials. A handoff preserves existing limits.

**Invoke**<br>
Ask for a handoff in the current conversation. Identify any decisions that must stay fixed. You get Markdown to paste elsewhere. Request a saved file explicitly if you need one.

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

[Skill instructions](SKILL.md)
