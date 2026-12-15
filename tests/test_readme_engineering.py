import importlib.util
from pathlib import Path
import xml.etree.ElementTree as ET

import pytest

SCRIPT = Path(__file__).resolve().parents[1] / "skills/extras/heman-readme/scripts/readme_tool.py"
spec = importlib.util.spec_from_file_location("readme_tool", SCRIPT)
tool = importlib.util.module_from_spec(spec)
spec.loader.exec_module(tool)


def test_banner_escapes_markup():
    svg = tool.banner("A < B", "<script>bad</script>")
    root = ET.fromstring(svg)
    assert not any(node.tag.endswith("script") for node in root.iter())
    assert "&lt;script&gt;" in svg


def test_banner_rejects_control_and_long_text():
    for title in ("a\nb", "a" * 46):
        with pytest.raises(ValueError):
            tool.banner(title, "subtitle")


def test_local_links(tmp_path):
    (tmp_path / "docs").mkdir()
    (tmp_path / "README.md").write_text("# Title\n[docs](docs) [web](https://example.org)")
    result = tool.check(tmp_path)
    assert result["errors"] == []
    assert result["external_links"] == 1


def test_unsafe_links_are_redacted(tmp_path):
    (tmp_path / "README.md").write_text("# Title\n[x](../secret) [y](file:///secret) [z](missing)")
    result = tool.check(tmp_path)
    assert len(result["errors"]) == 3
    assert "secret" not in str(result)


def test_symlink_readme_is_rejected(tmp_path):
    (tmp_path / "other").write_text("# Secret")
    (tmp_path / "README.md").symlink_to(tmp_path / "other")
    assert tool.check(tmp_path)["errors"]


@pytest.mark.parametrize("body", ["## Install\n\n## Demo\nWorks", "## Demo\nTBD", "[ ]()", "![preview]()"])
def test_unfinished_content(tmp_path, body):
    (tmp_path / "README.md").write_text("# Project\n" + body)
    assert tool.check(tmp_path)["errors"]


def test_examples_are_not_empty_sections(tmp_path):
    (tmp_path / "README.md").write_text("# Project\n## Guide\n### Try\n```md\n## Empty\nTBD\n```")
    assert not tool.check(tmp_path)["errors"]


@pytest.mark.parametrize("body", [
    "Write `[text]()` for an empty link.",
    "Use ``literal ` and [text](missing)`` here.",
    "```md\nTBD\n````",
    "~~~md\n[example](missing)\n~~~~",
    "```md\nTBD",
    "    TBD",
])
def test_markdown_examples_are_opaque(tmp_path, body):
    (tmp_path / "README.md").write_text("# Example\n\n" + body)
    assert not tool.check(tmp_path)["errors"]


def test_real_errors_after_code_still_count(tmp_path):
    (tmp_path / "README.md").write_text(
        "# Project\n```md\nTBD\n````\n`[ok]()` [bad]()\n## Empty\n"
    )
    assert tool.check(tmp_path)["errors"] == ["Empty link at line 5", "Empty section at line 6"]


@pytest.mark.parametrize("body", [
    "```literal `` example```\n\n[broken](missing-file)",
    "1. Install\n    - [broken](missing-file)",
    "- Setup\n\n    Follow [broken](missing-file)",
])
def test_prose_links_after_spans_and_in_lists(tmp_path, body):
    (tmp_path / "README.md").write_text("# Project\n" + body + "\n## Empty\n")
    errors = tool.check(tmp_path)["errors"]
    assert any("missing or outside" in error for error in errors)
    assert any("Empty section" in error for error in errors)


@pytest.mark.parametrize("attr,expected", [("", True), (" open", False), (' open=""', False)])
def test_visual_disclosure(tmp_path, attr, expected):
    page = tmp_path / "README.md"
    page.write_text(f"# Demo\n<details{attr}><summary>Flow</summary>\n\n<img src='flow.svg' alt='Steps'>\n</details>")
    assert bool(tool.check(tmp_path)["errors"]) == expected


def test_optional_text_and_code_examples(tmp_path):
    page = tmp_path / "README.md"
    page.write_text("# Demo\n<details>Notes</details>\n```html\n<details><img></details>\n```")
    assert not tool.check(tmp_path)["errors"]


def test_verified_action_labels(tmp_path):
    (tmp_path / "README.md").write_text("# Speak\nTap Control to start.\n```\nEscape\n```")
    assert tool.check(tmp_path, ["Control", "Escape"])["errors"] == [
        "Verified label 2 missing from prose"
    ]
    assert tool.check(tmp_path, ["control"])["errors"] == []
    assert tool.check(tmp_path)["errors"] == []


def test_missing_labels_are_literal_and_redacted(tmp_path):
    (tmp_path / "README.md").write_text("# Control panel\nCancel with Escape.")
    errors = tool.check(tmp_path, ["Esc", ".*", "unknown-private-label"])["errors"]
    assert len(errors) == 3
    assert "private" not in str(errors)


@pytest.mark.parametrize("sample", ["`foo`", "    foo", "```\nfoo\n```"])
def test_code_marker_is_not_a_label(tmp_path, sample):
    page = tmp_path / "README.md"
    page.write_text("# Demo\n" + sample)
    assert tool.check(tmp_path, ["Code"])["errors"]
    page.write_text("# Demo\nChoose Code.\n" + sample)
    assert not tool.check(tmp_path, ["Code"])["errors"]


@pytest.mark.parametrize("label", ["", "   ", "a" * 121])
def test_invalid_public_label_is_redacted(tmp_path, label):
    (tmp_path / "README.md").write_text("# Demo\nChoose a command.")
    assert tool.check(tmp_path, ["Demo", label])["errors"] == ["Invalid label 2"]
