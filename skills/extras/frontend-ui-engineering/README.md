# Frontend UI Engineering

[![Engineering](../../../docs/images/nav/extras.svg)](../README.md) · [All skills](../../../README.md#catalog) · [Install](../../../README.md#install)

Build the whole interaction, from the first click through a failed attempt and a successful retry.

## Design for the second attempt

> Build a file picker that lets someone retry a failed upload without choosing the file again. Use our existing components.

Include the current component, the upload contract, supported screen widths and any design references.

**Example state table**

| State | What the user sees | Available action |
|---|---|---|
| Ready | Filename and size | Upload or remove |
| Uploading | Progress with a readable label | Wait without submitting twice |
| Failed | Filename and a specific error | Retry or choose another file |
| Complete | Confirmation and file link | Open the file |

Verify with a long filename at a narrow width. On a keyboard, check that Retry is reachable and the result is announced. Record which states were actually exercised.

[Explore visual direction](../heman-design/README.md) · [Verify interactions](../browser-testing-with-devtools/README.md)

## When to use this skill

**Use when**<br>
A page or component needs responsive layout, accessible interaction or clearer state management.

**Not for**<br>
A broad visual direction review before implementation.

**Invoke**<br>
Name this skill and describe the user action the screen must support.

[Skill instructions](SKILL.md)
