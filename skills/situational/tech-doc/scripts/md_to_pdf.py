#!/usr/bin/env python3
"""Convert a Markdown file to a styled PDF.

Markdown -> HTML (python-markdown) -> PDF via headless Chrome/Chromium.
Mermaid code blocks are rendered as diagrams (needs internet for the Mermaid CDN).
Falls back to weasyprint if Chrome is not available (no Mermaid support).

Usage:
    python3 md_to_pdf.py input.md output.pdf [--title "Title"] [--no-mermaid]
"""
from __future__ import annotations

import argparse
import html
import os
import re
import shutil
import subprocess
import sys
import tempfile
import urllib.parse
import urllib.request
from pathlib import Path

CSS = """
@page { size: Letter; margin: 0.8in 0.75in; }
body { font-family: -apple-system, "Segoe UI", Helvetica, Arial, sans-serif;
       font-size: 11pt; line-height: 1.5; color: #1f2328; }
h1 { font-size: 22pt; border-bottom: 2px solid #d0d7de; padding-bottom: 6px; margin-top: 0; }
h2 { font-size: 15pt; border-bottom: 1px solid #d0d7de; padding-bottom: 4px; margin-top: 28px; }
h3 { font-size: 12.5pt; margin-top: 20px; }
h1, h2, h3 { page-break-after: avoid; }
p, li { orphans: 3; widows: 3; }
table { border-collapse: collapse; width: 100%; margin: 12px 0; font-size: 10pt;
        page-break-inside: avoid; }
th, td { border: 1px solid #d0d7de; padding: 6px 8px; text-align: left; vertical-align: top; }
th { background: #f6f8fa; }
code { font-family: "SF Mono", Menlo, Consolas, monospace; font-size: 9.5pt;
       background: #f6f8fa; padding: 1px 4px; border-radius: 4px; }
pre { background: #f6f8fa; padding: 10px 12px; border-radius: 6px; overflow-x: auto;
      page-break-inside: avoid; }
pre code { background: none; padding: 0; }
blockquote { border-left: 4px solid #d0d7de; margin: 0; padding: 0 12px; color: #57606a; }
.mermaid { text-align: center; margin: 16px 0; page-break-inside: avoid; }
"""

MERMAID_RUN = """
<script>
  mermaid.initialize({ startOnLoad: false, theme: 'neutral' });
  mermaid.run({ querySelector: '.mermaid' });
</script>
"""

MERMAID_URLS = [
    "https://cdn.jsdelivr.net/npm/mermaid@11/dist/mermaid.min.js",
    "https://unpkg.com/mermaid@11/dist/mermaid.min.js",
]
MERMAID_CACHE = Path.home() / ".cache" / "md_to_pdf" / "mermaid.min.js"


def is_https_url(url: str) -> bool:
    """True only for https URLs with a host (blocks file:/ and other schemes)."""
    parsed = urllib.parse.urlparse(url)
    return parsed.scheme == "https" and bool(parsed.netloc)


def load_mermaid_js() -> str | None:
    """Return Mermaid's JS source: $MERMAID_JS file, local cache, or a one-time download."""
    env = os.environ.get("MERMAID_JS")
    if env and Path(env).is_file():
        return Path(env).read_text(encoding="utf-8")
    if MERMAID_CACHE.is_file() and MERMAID_CACHE.stat().st_size > 0:
        return MERMAID_CACHE.read_text(encoding="utf-8")
    for url in MERMAID_URLS:
        if not is_https_url(url):
            continue
        try:
            # Scheme checked above; fixed allowlist in MERMAID_URLS only.
            with urllib.request.urlopen(url, timeout=30) as resp:  # nosec B310
                src = resp.read().decode("utf-8")
            MERMAID_CACHE.parent.mkdir(parents=True, exist_ok=True)
            MERMAID_CACHE.write_text(src, encoding="utf-8")
            return src
        except Exception:
            continue
    return None

MERMAID_BLOCK = re.compile(r"^```mermaid\s*\n(.*?)^```\s*$", re.S | re.M)

CHROME_CANDIDATES = [
    "google-chrome", "google-chrome-stable", "chromium", "chromium-browser", "chrome",
    "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
    "/Applications/Chromium.app/Contents/MacOS/Chromium",
    "/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge",
]


def find_chrome() -> str | None:
    env = os.environ.get("CHROME_PATH")
    if env and Path(env).exists():
        return env
    for c in CHROME_CANDIDATES:
        path = shutil.which(c) or (c if Path(c).exists() else None)
        if path:
            return path
    return None


def build_html(md_text: str, title: str, mermaid: bool) -> str:
    try:
        import markdown
    except ImportError:
        sys.exit("Missing dependency: run `pip install markdown`")

    placeholders: dict[str, str] = {}

    def stash(match: re.Match) -> str:
        key = f"MERMAIDBLOCK{len(placeholders)}X"
        placeholders[key] = match.group(1)
        return f"\n\n{key}\n\n"

    if mermaid:
        md_text = MERMAID_BLOCK.sub(stash, md_text)

    body = markdown.markdown(
        md_text, extensions=["tables", "fenced_code", "sane_lists", "toc"]
    )
    for key, src in placeholders.items():
        body = body.replace(f"<p>{key}</p>", f'<pre class="mermaid">{html.escape(src)}</pre>')

    script = ""
    if mermaid and placeholders:
        js = load_mermaid_js()
        if js:
            # inline the library so rendering works offline once cached
            script = "<script>" + js.replace("</script", "<\\/script") + "</script>" + MERMAID_RUN
        else:
            print(
                "Warning: couldn't load Mermaid (offline?). Diagrams will show as code. "
                "Set MERMAID_JS=/path/to/mermaid.min.js to use a local copy.",
                file=sys.stderr,
            )
    return (
        f"<!DOCTYPE html><html><head><meta charset='utf-8'>"
        f"<title>{html.escape(title)}</title><style>{CSS}</style></head>"
        f"<body>{body}{script}</body></html>"
    )


def chrome_pdf(chrome: str, html_path: Path, pdf_path: Path, wait_ms: int) -> None:
    cmd = [
        chrome, "--headless=new", "--disable-gpu", "--no-sandbox",
        "--no-pdf-header-footer", "--hide-scrollbars",
        f"--virtual-time-budget={wait_ms}",
        f"--print-to-pdf={pdf_path}",
        html_path.as_uri(),
    ]
    result = subprocess.run(cmd, capture_output=True, text=True, timeout=120)
    if result.returncode != 0 or not pdf_path.exists():
        sys.exit(f"Chrome failed to create the PDF:\n{result.stderr.strip()}")


def weasy_pdf(html_text: str, pdf_path: Path) -> None:
    try:
        from weasyprint import HTML
    except ImportError:
        sys.exit(
            "No PDF engine found. Install Google Chrome (recommended) "
            "or run `pip install weasyprint`."
        )
    HTML(string=html_text).write_pdf(str(pdf_path))


def page_count(pdf_path: Path) -> str:
    try:
        from pypdf import PdfReader
        return str(len(PdfReader(str(pdf_path)).pages))
    except Exception:
        data = pdf_path.read_bytes()
        return str(len(re.findall(rb"/Type\s*/Page[^s]", data)) or "unknown")


def main() -> None:
    ap = argparse.ArgumentParser(description="Markdown to styled PDF")
    ap.add_argument("input", type=Path)
    ap.add_argument("output", type=Path)
    ap.add_argument("--title", help="Document title (default: first # heading)")
    ap.add_argument("--no-mermaid", action="store_true", help="Don't render Mermaid diagrams")
    ap.add_argument("--wait-ms", type=int, default=8000, help="Render wait for diagrams")
    args = ap.parse_args()

    if not args.input.is_file():
        sys.exit(f"Input not found: {args.input}")
    md_text = args.input.read_text(encoding="utf-8")
    heading = re.search(r"^#\s+(.+)$", md_text, re.M)
    title = args.title or (heading.group(1).strip() if heading else args.input.stem)

    chrome = find_chrome()
    use_mermaid = not args.no_mermaid and chrome is not None
    html_text = build_html(md_text, title, use_mermaid)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    out = args.output.resolve()

    if chrome:
        with tempfile.TemporaryDirectory() as tmp:
            html_path = Path(tmp) / "doc.html"
            html_path.write_text(html_text, encoding="utf-8")
            chrome_pdf(chrome, html_path, out, args.wait_ms if use_mermaid else 1000)
        engine = "chrome"
    else:
        if MERMAID_BLOCK.search(md_text) and not args.no_mermaid:
            print("Warning: Chrome not found; Mermaid diagrams will show as code.", file=sys.stderr)
        weasy_pdf(html_text, out)
        engine = "weasyprint"

    if out.stat().st_size == 0:
        sys.exit("PDF was created but is empty.")
    print(f"Wrote {out} ({page_count(out)} pages, engine: {engine})")


if __name__ == "__main__":
    main()
