---
name: tech-doc
description: Write technical documents such as design docs, runbooks, architecture reviews, RCAs, and customer reports as structured Markdown, then export them to a clean, styled PDF with rendered Mermaid diagrams. Use when the user asks to create a technical document, report, or PDF, or to convert a Markdown file to PDF.
---

# Tech Doc → PDF

## 1. Pick a structure
- **Design doc** → `templates/design-doc.md`
- **Runbook** → `templates/runbook.md`
- **RCA** → use the `incident-rca` skill's template
- **Architecture review** → use the `architecture-review` skill's report structure
- Anything else: title, summary up front, then sections the reader needs.

## 2. Write the Markdown
- Lead with a summary: the decision, the result, or the ask, in 2–4 sentences.
- Numbers over adjectives ("p99 120 ms", not "fast").
- Tables for comparisons and options; Mermaid (` ```mermaid `) for architecture and flows.
- Short paragraphs, define acronyms once, no filler.
- If the `humanizer` skill is installed, apply it to the prose before exporting.
- Save as `<slug>.md` next to where the user is working (or `docs/` if the repo has one).

## 3. Export to PDF

```bash
python3 <this-skill-dir>/scripts/md_to_pdf.py input.md output.pdf
```

Options: `--title "Custom title"` (defaults to the first `#` heading), `--no-mermaid` (skip diagram rendering when offline).

How it works: Markdown → styled HTML → headless Chrome/Chromium prints the PDF. Mermaid is downloaded once and cached in `~/.cache/md_to_pdf/`, so diagrams render offline after the first run. If it can't be loaded, the script prints a warning and diagrams appear as code blocks; set `MERMAID_JS=/path/to/mermaid.min.js` to use a local copy.

Requirements: Python 3, `pip install markdown`, and Google Chrome or Chromium. On macOS the script finds Chrome in `/Applications` automatically. If Chrome is missing, the script tries `weasyprint` (no Mermaid support) and tells the user what to install.

## 4. Verify
- Confirm the PDF exists and is non-empty; report the page count the script prints.
- If the document has diagrams and the script printed the Mermaid warning, tell the user the diagrams show as code.
- Give the user the file path. Don't paste the whole document back into chat.

## Related skills
- Heavy PDF operations (merge, split, fill forms, extract tables, OCR): use the `pdf` skill.
- Word output (.docx), tracked changes: use the `docx` skill.
