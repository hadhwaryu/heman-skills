# Doubt-Driven Development

[![Engineering](../../../docs/images/nav/extras.svg)](../README.md) · [All skills](../../../README.md#catalog) · [Install](../../../README.md#install)

Challenge a consequential claim with a reviewer who sees the evidence without the original reasoning.

## What breaks this pagination rule?

> Challenge the claim that sorting by creation time alone gives every record a stable place in the export.

Supply the query, the ordering guarantee and a small dataset. A fresh reviewer gets the contract and relevant artifact without the author's preferred answer.

**A record that goes missing**

Page 1 ends with record 41 at 09:30. Record 42 has the same timestamp. If the next query asks only for earlier timestamps, the second record disappears. A stable secondary key helps only if the cursor and the comparison also include it.

Check the finding against the actual query. If the database guarantees unique timestamps, that changes the verdict. Record unresolved trade-offs after at most three cycles. A separate model review requires permission to share the material.

[Review a complete change](../../situational/code-review/README.md)

## When to use this skill

**Use when**<br>
A decision looks settled but an overlooked counterexample would be expensive.

**Not for**<br>
Routine edits or a substitute for required release review.

**Invoke**<br>
Ask to stress-test one decision and state the guarantee it needs to uphold.

[Skill instructions](SKILL.md)
