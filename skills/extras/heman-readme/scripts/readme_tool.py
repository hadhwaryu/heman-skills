"""Offline README checks and original SVG banner rendering."""
import argparse
import html
from html.parser import HTMLParser
import json
import re
from pathlib import Path
from urllib.parse import unquote, urlsplit

COLORS = {"teal": "#5eead4", "blue": "#93c5fd", "amber": "#fcd34d", "slate": "#cbd5e1"}
LIMIT = 256_000


def banner(title, subtitle, accent="teal"):
    if not 1 <= len(title) <= 45 or not 1 <= len(subtitle) <= 95:
        raise ValueError("title or subtitle length outside banner limits")
    if any(ord(c) < 32 for c in title + subtitle):
        raise ValueError("control characters are not allowed")
    t, s = html.escape(title), html.escape(subtitle)
    color = COLORS[accent]
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 960 240" role="img" aria-labelledby="title desc">
<title id="title">{t}</title><desc id="desc">{s}</desc>
<rect width="960" height="240" rx="12" fill="#101827"/>
<path d="M40 42V198" stroke="{color}" stroke-width="5"/>
<path d="M790 36L920 120L790 204L660 120Z M790 36V204 M660 120H920" fill="none" stroke="{color}" opacity=".16"/>
<text x="68" y="74" font-family="sans-serif" font-size="16" letter-spacing="3" fill="{color}">ENGINEERING / PROJECT</text>
<text x="68" y="133" font-family="sans-serif" font-size="38" font-weight="bold" fill="#f8fafc">{t}</text>
<text x="68" y="174" font-family="sans-serif" font-size="17" fill="#cbd5e1">{s}</text>
</svg>'''


def prose_lines(text, code_token="code"):
    """Keep line numbers and content markers while hiding Markdown examples."""
    fence = None
    list_indent = 0
    for line in text.splitlines():
        if fence:
            if fence.fullmatch(line):
                fence = None
            yield ""
            continue
        opener = re.match(r"^ {0,3}(\x60{3,}|~{3,})", line)
        # Backtick fences cannot have backticks in their info string.
        if opener and (opener[1][0] == "~" or "\x60" not in line[opener.end():]):
            run = opener[1]
            fence = re.compile(r" {0,3}" + run[0] + "{" + str(len(run)) + r",}[ \t]*")
            yield code_token
            continue
        # List content can start in column five. Preserve its links, even
        # across blank lines, until unindented prose ends the list.
        expanded = line.expandtabs(4)
        marker = re.match(r"^ {0,3}(?:[-+*]|\d{1,9}[.)]) +", expanded)
        if marker:
            list_indent = marker.end()
        elif expanded.strip() and not expanded.startswith(" " * list_indent):
            list_indent = 0
        if not list_indent and expanded.startswith("    ") and expanded.strip():
            yield code_token
        else:
            # Pair equal-length runs. An unmatched backtick is literal text.
            runs = list(re.finditer(r"\x60+", line))
            closing = {}
            pairs = {}
            for idx in reversed(range(len(runs))):
                size = runs[idx].end() - runs[idx].start()
                if size in closing:
                    pairs[idx] = closing[size]
                closing[size] = idx
            parts = []
            start = 0
            for idx, end in reversed(pairs.items()):
                if runs[idx].start() >= start:
                    parts.extend((line[start:runs[idx].start()], code_token))
                    start = runs[end].end()
            yield "".join(parts) + line[start:]


class VisualPanels(HTMLParser):
    """Catch hidden inline visuals, including those inside nested panels."""

    def __init__(self, errors):
        super().__init__()
        self.errors = errors
        self.stack = []
        self.closed = []

    def handle_starttag(self, tag, attrs):
        if tag == "details":
            hidden = "open" not in dict(attrs)
            self.stack.append(hidden)
            if hidden:
                self.closed.append(self.getpos()[0])
        elif tag in {"img", "video", "picture", "svg"}:
            self.visual()

    def handle_endtag(self, tag):
        if tag == "details" and self.stack and self.stack.pop():
            self.closed.pop()

    def handle_data(self, data):
        if "![" in data and "](" in data:
            self.visual()

    def visual(self):
        if self.closed and self.closed[0]:
            self.errors.append(f"Collapsed visual at line {self.closed[0]}. Use <details open>.")
            self.closed[0] = 0


def check(root, required_labels=()):
    root = Path(root).resolve()
    readme = root / "README.md"
    if readme.is_symlink() or not readme.is_file() or readme.stat().st_size > LIMIT:
        return {"errors": ["README missing, symlinked or oversized"], "external_links": 0}
    with readme.open(encoding="utf-8") as stream:
        text = stream.read(LIMIT + 1)
    if len(text) > LIMIT:
        return {"errors": ["README oversized"], "external_links": 0}
    errors = []
    prose = "\n".join(prose_lines(text))
    if not re.search(r"^ {0,3}#[ \t]+\S", prose, re.M):
        errors.append("Missing H1")
    label_text = "\n".join(prose_lines(text, code_token=" ")) if required_labels else ""
    for index, label in enumerate(required_labels, 1):
        if not label.strip() or len(label) > 120:
            errors.append(f"Invalid label {index}")
        elif not re.search(r"(?<!\w)" + re.escape(label) + r"(?!\w)", label_text, re.I):
            errors.append(f"Verified label {index} missing from prose")
    panels = VisualPanels(errors)
    try:
        panels.feed(prose)
        panels.close()
    except (AssertionError, ValueError):
        errors.append("Invalid HTML in README")
    external = 0
    # Retain a content marker for code-only sections, including nested guides.
    pending = None
    for number, line in enumerate(prose.splitlines(), 1):
        if not line.strip():
            continue
        heading = re.match(r"^ {0,3}(#{1,6})[ \t]+\S", line)
        level = len(heading[1]) if heading else 0
        if pending and level and level <= pending[0]:
            errors.append(f"Empty section at line {pending[1]}")
        pending = (level, number) if heading else None
        if line.strip().lower() in {"tbd", "todo", "coming soon", "placeholder"}:
            errors.append(f"Placeholder at line {number}")
        if re.search(r"\]\([ \t]*\)", line):
            errors.append(f"Empty link at line {number}")
    if pending:
        errors.append(f"Empty section at line {pending[1]}")
    for i, target in enumerate(re.findall(r"\]\(([^)\s]+)\)", prose), 1):
        try:
            url = urlsplit(target.strip("<>"))
            if url.scheme in ("https", "http") and url.netloc:
                external += 1
                continue
            if url.scheme or url.netloc or url.path.startswith("/"):
                errors.append(f"Link {i}: unsupported target")
                continue
            if not url.path:
                continue
            dest = (root / unquote(url.path)).resolve()
            if not dest.is_relative_to(root) or not dest.exists():
                errors.append(f"Link {i}: missing or outside repository")
        except (ValueError, OSError, RuntimeError):
            errors.append(f"Link {i}: invalid target")
    return {"errors": errors, "external_links": external,
            "limitations": "Basic Markdown only. Check nested lists, multiline code, anchors, HTML, external URLs, accuracy and credential exposure separately."}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    c = sub.add_parser("check")
    c.add_argument("root", type=Path)
    c.add_argument("--require-label", action="append", default=[], help="Verified public label to look for in prose (repeatable)")
    b = sub.add_parser("banner")
    b.add_argument("title")
    b.add_argument("subtitle")
    b.add_argument("--accent", choices=COLORS, default="teal")
    args = parser.parse_args()
    try:
        if args.command == "banner":
            print(banner(args.title, args.subtitle, args.accent))
            return 0
        result = check(args.root, args.require_label)
        print(json.dumps(result, indent=2))
        return int(bool(result["errors"]))
    except (OSError, ValueError, RuntimeError):
        parser.exit(1, "Invalid input or unreadable file\n")


if __name__ == "__main__":
    raise SystemExit(main())
