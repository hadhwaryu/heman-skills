# Archify

[![Human](../../../docs/images/nav/human.svg)](../README.md) · [All skills](../../../README.md#catalog) · [Install](../../../README.md#install)

Follow a request through committed source code in a local, interactive diagram. This skill uses the original [Archify viewer](https://github.com/tt-a1i/archify).

> /archify slice Follow an upload from file selection through a failed transfer and retry.

## What to look for

In an example uploader, the important question might be whether retrying creates a second file. A useful diagram shows where the successful and failed paths diverge.

<details open>
<summary>Example upload and retry paths</summary>

```mermaid
flowchart TD
    Pick[Choose a file] --> Send[Send upload]
    Send -->|Accepted| Saved[Show saved file]
    Send -->|Timeout| Retry[Offer retry]
    Retry -->|Try again| Send
```

</details>

This sketch illustrates a timeout returning to the same upload step. In the generated viewer, follow the source links at the retry step and the server handler to check how the project handles duplicates. The diagram alone cannot prove that a retry is safe.

## Choose the scope

| Request | What you can explore |
|---|---|
| `/archify slice Kafka lag to recovery` | One path, including failure and recovery. |
| `/archify project` | A map of the current repository. Add a repository name to change the target. |
| `/archify changes <PR URL>` | Paths affected by the diff, with source links pinned to the base and head. A named branch also works. |
| `/archify diagnose` | A local architecture report with findings, scope and coverage limits. |

## Open and share

Open the generated HTML in a browser. The reader needs no Archify installation. Check the revision and validation results, then inspect embedded excerpts before sharing. Publishing or attaching a diagram to a PR requires an explicit request.

**Use when** you want to trace a runtime path, explain a project or inspect a change.

**Not for** editing the target repository or inspecting uncommitted drafts. The [snapshot helper](scripts/snapshot.py) works from a pinned revision outside the checkout.

**Invoke** `/archify` explicitly. With no scope it maps the current project. Diagnosis runs only when you request it.

[Skill instructions](SKILL.md)
