# Technical Document

[![Situational](../../../docs/images/nav/situational.svg)](../README.md) · [All skills](../../../README.md#catalog) · [Install](../../../README.md#install)

Turn notes into a Markdown guide for a specific reader. You can stop there or export a PDF with diagrams.

## From notes to a runbook

> Write an operator runbook for a stalled import. The dashboard shows pending rows. Operators can pause imports, but only the data team can restart them. Include an escalation path.

**Illustrative excerpt**

| Observation | Operator action |
|---|---|
| Pending rows stop decreasing | Record the batch ID and time of the last successful row. |
| A restart is needed | Escalate to the data team with the batch ID and timestamp. |

## When to use this skill

**Use when**<br>
You need a design document, operational runbook, technical report or printable version of existing Markdown.

**Not for**<br>
A short [executive brief](../exec-summary/README.md) or a repository feature specification.

**Invoke**<br>
Name the document type, readers and decision. Include verified facts and specify whether you need Markdown alone or a PDF as well.

## Optional PDF export

With Python 3, the `markdown` package and Chrome or Chromium installed, run this from the skill directory with a trusted local document.

```bash
python3 scripts/md_to_pdf.py runbook.md runbook.pdf
```

Mermaid rendering can require a download on first use. Set `MERMAID_JS` to a local copy or use `--no-mermaid` to leave diagrams as code. Look for the full path to `runbook.pdf` and the page count. If you see a Mermaid warning, inspect the PDF for code blocks where diagrams should appear.

[Design template](templates/design-doc.md) · [Runbook template](templates/runbook.md) · [Skill instructions](SKILL.md)
