"""Every skills/*/SKILL.md must declare YAML frontmatter with name and description.

Empty stub dirs under skills/ without SKILL.md are skipped (not failures).
"""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SKILLS = ROOT / "skills"


def _frontmatter_block(text: str) -> str | None:
    if not text.startswith("---"):
        return None
    end = text.find("\n---", 3)
    if end < 0:
        return None
    return text[3:end]


def _has_key(block: str, key: str) -> bool:
    prefix = f"{key}:"
    for line in block.splitlines():
        if line.strip().startswith(prefix):
            return True
    return False


def test_skill_md_files_have_name_and_description_frontmatter():
    skill_files = sorted(SKILLS.glob("*/SKILL.md"))
    assert skill_files, "expected at least one skills/*/SKILL.md"

    missing = []
    for path in skill_files:
        text = path.read_text(encoding="utf-8")
        block = _frontmatter_block(text)
        if block is None:
            missing.append(f"{path.relative_to(ROOT)}: no YAML frontmatter")
            continue
        if not _has_key(block, "name"):
            missing.append(f"{path.relative_to(ROOT)}: missing name")
        if not _has_key(block, "description"):
            missing.append(f"{path.relative_to(ROOT)}: missing description")

    assert not missing, "SKILL.md frontmatter issues:\n" + "\n".join(missing)
