"""Scheme checks for Mermaid CDN fetch in tech-doc md_to_pdf."""
import importlib.util
from pathlib import Path

SCRIPT = (
    Path(__file__).resolve().parents[2]
    / "skills"
    / "situational"
    / "tech-doc"
    / "scripts"
    / "md_to_pdf.py"
)


def _load():
    spec = importlib.util.spec_from_file_location("md_to_pdf", SCRIPT)
    assert spec and spec.loader
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def test_https_url_allowed():
    mod = _load()
    assert mod.is_https_url(
        "https://cdn.jsdelivr.net/npm/mermaid@11/dist/mermaid.min.js"
    )


def test_file_and_http_urls_rejected():
    mod = _load()
    assert not mod.is_https_url("file:///etc/passwd")
    assert not mod.is_https_url("http://example.com/mermaid.min.js")
    assert not mod.is_https_url("ftp://example.com/x.js")
    assert not mod.is_https_url("")
