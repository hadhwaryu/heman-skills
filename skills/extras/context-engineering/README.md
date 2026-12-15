# Context Engineering

[![Engineering](../../../docs/images/nav/extras.svg)](../README.md) · [All skills](../../../README.md#catalog) · [Install](../../../README.md#install)

When an agent repeats a mistake, trace it to missing or outdated context. Build a short note a fresh session can use.

## Why does the agent keep choosing the old API?

> A fresh session keeps calling the retired upload method. Identify the minimum context it needs to use the new client. Leave files alone.

Supply the mistaken call, the current task and a known working example. The skill compares standing rules, current source, relevant decisions and recent failures.

**Example context note**

| Keep in view | Why |
|---|---|
| Current upload interface | Establishes the accepted argument shape |
| One working caller | Shows how the project handles retries |
| Failing test and exact error | Defines the next observable result |

Summarize the migration decision in one sentence. Drop stale logs and superseded drafts. If the current interface conflicts with the written rules, identify the conflict before proposing an edit.

[Prepare a handoff for another session](../../situational/handoff/README.md)

## When to use this skill

**Use when**<br>
An agent invents APIs, misses conventions or repeatedly revisits settled decisions.

**Not for**<br>
Authorizing new work or changing project rules without permission.

**Invoke**<br>
Ask for a context review and point to one recent mistake.

[Skill instructions](SKILL.md)
