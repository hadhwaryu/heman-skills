# Archify for HEMAN DEV

[All skills](../../../README.md#catalog) / [Human](../README.md)

Explore a runtime path or code change as a source-linked, interactive diagram. The Human skill uses the original [Archify viewer](https://github.com/tt-a1i/archify).

**Use when**<br>
You want to understand a runtime flow, explain a project, or review architecture findings.

**Not for**<br>
Editing the target repository, starting analysis unasked, or publishing local diagrams as part of a read-only request.

**Invoke**<br>
`/archify slice`, `/archify project`, `/archify changes`, or `/archify diagnose`

| Command | Example result |
|---|---|
| `/archify slice Kafka lag to recovery` | A guided walk through one incident, from offsets to the report. |
| `/archify project` | A source-linked map of the whole repository. |
| `/archify changes <PR URL>` | An interactive walkthrough of the components and paths the PR changes. |
| `/archify diagnose` | A local report with findings linked to source code. |

Open the generated HTML in a browser to explore it, or attach it for others to open locally after reviewing its contents.

[Skill instructions](SKILL.md)
