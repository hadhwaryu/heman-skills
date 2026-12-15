# Accessibility Engineering

[![Engineering](../../../docs/images/nav/extras.svg)](../README.md) · [All skills](../../../README.md#catalog) · [Install](../../../README.md#install)

Trace a task with a keyboard or screen reader. The audit shows which step fails, what to fix and which WCAG 2.2 AA checks still need verification.

## Can someone leave this dialog?

> Audit the address dialog with a keyboard. When I close it, I should be back on Edit address. Report findings only.

Start with a local route, a test profile and the control that opens the dialog. Include any existing axe or pa11y results.

**Example audit excerpt**

| Check | Observation | Result |
|---|---|---|
| Open with Enter | Focus moves to the address field | Pass |
| Close with Escape | Focus falls back to the document body | Fail |
| Listen to the dialog title | No screen reader was available | Untested |

The first repair to verify is focus restoration. Close the dialog and press Tab. The next focusable element should follow the original trigger. Record the browser and assistive technology used for any screen reader claims.

[Check the full browser journey](../browser-testing-with-devtools/README.md)

## When to use this skill

**Use when**<br>
An existing page needs a keyboard, contrast or screen reader audit.

**Not for**<br>
Building a new interface from scratch.

**Invoke**<br>
Ask for an accessibility audit and name the page and interaction.

[Skill instructions](SKILL.md)
