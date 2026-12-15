# Test-Driven Development

[![Engineering](../../../docs/images/nav/extras.svg)](../README.md) · [All skills](../../../README.md#catalog) · [Install](../../../README.md#install)

Start with a failing test for one visible result. For a reading list, saving the same article twice should leave one entry.

## What should the caller observe?

> Use TDD for a reading list. Saving the same article twice should leave one entry. Test through the public list API.

Confirm the public operations with the plan or the requester. In this example, callers can save an article and list saved IDs.

**Illustrative test sequence**

1. Save article A once. Expect the list to contain A. Run the check and implement only that behavior if it fails.
2. Save A twice. Confirm the failure shows two entries. Make the smallest change that leaves one.
3. Save A and B. Check that both remain, so a rule that simply discards every later save cannot pass.

The tests leave the storage mechanism open. A broken test fixture gives no evidence about duplicate handling, so resolve that failure before changing the implementation.

[Design the public interface](../api-and-interface-design/README.md) · [Reproduce a bug first](../debugging-and-error-recovery/README.md)

## When to use this skill

**Use when**<br>
A caller can distinguish the right result from the wrong one.

**Not for**<br>
An unexplained failure that still needs a reliable reproduction.

**Invoke**<br>
Ask for tests first and identify the public behavior you care about.

[Skill instructions](SKILL.md)
