# README Engineering

[All skills](../../../README.md#catalog) / [Extras](../README.md)

Design a README around a result someone can reproduce. Trace the instructions, screenshots and claims back to the project.

> $readme-engineering Audit the changes since our last release. Which setup steps, screenshots and site claims need attention?

## How a claim gets checked

Imagine a CLI release that replaces a flag. A useful audit follows that change across the reader’s path.

| Evidence in this example | What the audit should say |
|---|---|
| The parser accepts `--format json` and rejects `--json`. | The quick start still uses the old flag. Give the exact replacement. |
| A test confirms the new output shape. | Compare the published sample with the fixture and flag any mismatched fields. |
| The screenshot shows the old command. | Request a new capture or label the old version. Leave any untested platform clearly marked. |

An audit leaves the files alone. For a refresh, specify the audience and scope. The agent preserves notices, checks the commands it can safely run and reports edits, evidence and gaps. For a new project, start with one supported example and its expected result.

## Check this repository offline

From the root of this pack, run the [Python helper](scripts/readme_tool.py).

```bash
python3 skills/extras/readme-engineering/scripts/readme_tool.py check .
```

Look for `"errors": []` in the JSON. The helper checks a top-level heading and basic inline Markdown links. It counts external URLs without fetching them. Check anchors, HTML, screenshots and technical claims separately. Secret scanning is a separate check.

## Review the result

The [design profiles and rubric](references/playbook.md) cover technical accuracy, architecture, presentation, reproducibility, value, privacy, demonstrations and navigation. The target is 90 out of 100. A broken quick start, licensing gap or serious privacy issue still blocks readiness.

For a release, use the [brief and impact guide](references/refresh.md) to compare snapshots or hand verified facts to [Project Showcase](../project-showcase/README.md).

**Use when** creating, auditing or refreshing one README or reviewing a portfolio of projects.

**Not for** fabricating demonstrations, publishing source or changing repository visibility.

**Invoke** `$readme-engineering` in Codex or `/readme-engineering` where supported. [Heman README](../heman-readme/README.md) is the personal shortcut.

[Skill instructions](SKILL.md)
