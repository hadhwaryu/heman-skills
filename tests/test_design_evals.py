"""Check the evaluation kit, leaving design judgments to a blind reviewer."""
import json
import re
from pathlib import Path

EVALS = Path(__file__).resolve().parents[1] / "skills/extras/heman-design/evals"


def test_prompts_have_independent_scoring_keys():
    prompts = (EVALS / "prompts.md").read_text().splitlines()
    assert len(prompts) == len(set(prompts)) == 20
    for number, prompt in enumerate(prompts, 1):
        assert prompt.startswith(f"{number}. Heman Design ")
    keys = json.loads((EVALS / "criteria.json").read_text())
    assert [case["id"] for case in keys] == list(range(1, 21))
    assert all(type(case["critical"]) is bool and case["expect"].strip() for case in keys)
    assert {case["id"] for case in keys if case["critical"]} >= {2, 3, 6, 7, 8, 10}


def test_fixture_pairs_are_offline_and_use_same_content():
    for example in ("inventory", "focus"):
        contents = []
        for variant in ("before", "after"):
            html = (EVALS / f"{example}-{variant}.html").read_text()
            assert 'name="viewport"' in html
            assert not re.search(r"<(?:script|iframe|form|object)|\bon\w+=|https?://|@import|url\(", html, re.I)
            contents.append(html.split("<body>")[1].strip())
        assert contents[0] == contents[1]
        assert (EVALS / f"{example}-before.html").read_bytes() != (
            EVALS / f"{example}-after.html"
        ).read_bytes()
