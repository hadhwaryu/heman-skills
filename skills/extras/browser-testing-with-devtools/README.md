# Browser Testing with DevTools

[![Engineering](../../../docs/images/nav/extras.svg)](../README.md) · [All skills](../../../README.md#catalog) · [Install](../../../README.md#install)

Reproduce a UI bug and match what appears on screen to the requests and console messages from the same run.

## Does a filter survive a reload?

> On the local orders page, choose Open, reload, and check that the filter and results still agree.

Supply the route, a test account or fixture, and a way to identify at least one closed order. Use the project's existing browser tools where available.

**Example reproduction**

1. The filter initially shows All. Choose Open and confirm the closed order disappears.
2. Reload. The label still reads Open, but the closed order returns.
3. Inspect the reload request. In this example it omits the status filter, and the console is quiet.

This evidence narrows the failure to state restoration. A regression test should check both the label and the rows. If login or an overlay blocks interaction after four attempts, the report names that blocker.

[Audit keyboard and screen reader behavior](../accessibility-engineering/README.md)

## When to use this skill

**Use when**<br>
A UI bug appears in the browser even though component tests pass.

**Not for**<br>
Load testing or a complete accessibility audit.

**Invoke**<br>
Ask to verify a user journey in the browser.

[Skill instructions](SKILL.md)
