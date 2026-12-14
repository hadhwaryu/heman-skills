"""Follow active pack guides, including inline-code paths and links with fragments."""
from pathlib import Path
import re


def test_nested_specialist_guides():
    root = Path(__file__).resolve().parents[1]
    pending = list((root / "skills").rglob("SKILL.md"))
    seen = set()
    failures = []
    while pending:
        guide = pending.pop()
        if guide in seen:
            continue
        seen.add(guide)
        for mention in re.findall(
            r"(?:\]\(|`(?=\.\./|references/))([.\w/-]+\.md)(?=[#)`])", guide.read_text()
        ):
            target = (guide.parent / mention).resolve()
            if not target.is_relative_to(root) or not target.is_file():
                failures.append(f"{guide.relative_to(root)} -> {mention}")
            else:
                pending.append(target)
    assert not failures, "\n".join(failures)
