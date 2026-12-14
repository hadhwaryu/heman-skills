"""Human scale is slash-only and stays off the dev loop until a file is named.

The skill is markdown. These tests pin the instructions agents must follow.
"""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / "skills" / "human" / "humanizer" / "SKILL.md"
HEMAN_DEV = ROOT / "skills" / "heman-dev" / "SKILL.md"
README = ROOT / "README.md"
ARCHITECTURE = ROOT / "docs" / "architecture.md"
AGENTS = ROOT / "AGENTS.md"


def _frontmatter(text: str) -> str:
    assert text.startswith("---"), "humanizer SKILL.md needs YAML frontmatter"
    end = text.find("\n---", 3)
    assert end > 0, "humanizer frontmatter did not close"
    return text[3:end]


def test_humanizer_exists_as_its_own_skill():
    assert SKILL.is_file(), "skills/human/humanizer/SKILL.md is the human scale"
    text = SKILL.read_text(encoding="utf-8")
    front = " ".join(_frontmatter(text).split())
    assert "name: humanizer" in front
    assert "/humanizer" in front
    assert "ONLY when the user explicitly invokes" in front
    assert "Do NOT auto-load" in front


def test_humanizer_is_not_a_heman_dev_extra():
    text = SKILL.read_text(encoding="utf-8")
    assert "human scale" in text.lower()
    assert "heman-dev" in text
    dev = HEMAN_DEV.read_text(encoding="utf-8")
    assert "humanizer" not in dev
    assert "human scale" not in dev.lower()


def test_dev_scale_changes_only_when_named():
    text = SKILL.read_text(encoding="utf-8")
    assert "update dev of" in text
    assert "skills/heman-dev/" in text
    assert "do not add a fact" in text.lower()
    # The dev loop must not be the thing this skill rewrites by default.
    assert "Leave those files unread" in text or "unless the user names" in text


def test_pack_docs_keep_human_scale_separate():
    readme = README.read_text(encoding="utf-8")
    architecture = ARCHITECTURE.read_text(encoding="utf-8")
    agents = AGENTS.read_text(encoding="utf-8")
    assert "**Human scale**" in readme
    assert "/humanizer" in readme
    extras = readme.split("**Extra skills", 1)[1].split("\n", 1)[0]
    assert "humanizer" not in extras
    assert "Human scale" in architecture
    assert "`skills/human/humanizer/`" in architecture
    assert "humanizer" in agents
    assert "not a heman-dev extra" in agents


def test_pasted_text_defaults_to_final_rewrite_only():
    text = SKILL.read_text(encoding="utf-8")
    pasted = text.split("**Pasted text (default).**", 1)[1].split("\n\n", 1)[0]
    assert "Return only the final rewrite" in pasted
    assert "only if the user asks" in pasted
    assert "Return the first rewrite" not in pasted


def test_specific_details_come_from_supplied_material():
    text = SKILL.read_text(encoding="utf-8")
    assert "use specific details from the material the user supplied" in text
    assert "ask for it or write a simpler sentence" in text
