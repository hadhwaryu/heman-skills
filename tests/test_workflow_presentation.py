"""The illustrative search result and publication boundary survive every layout."""
from pathlib import Path
from xml.etree import ElementTree

ROOT = Path(__file__).resolve().parents[1]


def test_example_is_readable_without_images():
    guide = (ROOT / "skills/heman-dev/README.md").read_text()
    intro = guide.split("## Choose how far", 1)[0]
    caption = intro.split("</picture>", 1)[1]
    for phrase in ("Cedar trail", "cedar", "offline", "independent review", "local"):
        assert phrase in caption
    for asset in ("offline-search-mobile.svg", "roles.svg"):
        before, after = guide.split(asset, 1)
        assert before.rfind("<details open>") > before.rfind("</details>")
        assert "</details>" in after


def test_offline_search_sequence_and_outcomes():
    for suffix in ("", "-mobile"):
        svg = ElementTree.parse(ROOT / f"docs/images/offline-search{suffix}.svg").getroot()
        labels = " ".join("".join(node.itertext()) for node in svg.findall("{*}desc"))
        assert "cedar" in labels and "Cedar trail" in labels
        visible = " ".join("".join(node.itertext()) for node in svg.findall(".//{*}text"))
        assert visible.index("Failing test") < visible.index("Local fix") < visible.index("Independent review")
        for phrase in ("Only if authorized", "0 matches", "1 match", "cedar", "Cedar trail"):
            assert phrase in visible
        assert "prefers-reduced-motion" in svg.find("{*}style").text


def test_small_screen_architecture_keeps_review_separate():
    guide = (ROOT / "skills/heman-dev/README.md").read_text()
    assert 'srcset="../../docs/images/roles-mobile.svg"' in guide
    assert "](../../docs/images/architecture-mobile.svg)" in guide
    assert "](../../docs/images/architecture.svg)" in guide
    small = ElementTree.parse(ROOT / "docs/images/architecture-mobile.svg").getroot()
    labels = [node.text for node in small.findall(".//{*}text")]
    assert "Independent reviewer" in labels
    assert "Isolated worktree" in labels
    assert "architecture.svg" in guide and "workflow.zip" in guide
    assert guide.index("Original Archify") < guide.index("architecture.svg") < guide.index("workflow.zip")


def test_local_and_published_examples_share_scope_and_a_clear_stop():
    guide = (ROOT / "skills/heman-dev/README.md").read_text()
    intro = guide.split("<picture>", 1)[0]
    assert intro.count("Include only notes already on this device.") == 2
    assert "leave it open" in intro.lower()


def test_lifecycle_and_roles_have_equivalent_paths_at_both_sizes():
    for family, actions in (
        ("lifecycle", ("Read-only", "Failing test", "Repair", "Stop locally",
                       "Independent review", "Open PR", "monitor CI", "Merge", "Cleanup")),
        ("roles", ("Developer", "Heman Dev", "Isolated worktree", "Specialist",
                   "Independent reviewer")),
    ):
        for variant in ("", "-mobile"):
            svg = ElementTree.parse(ROOT / f"docs/images/{family}{variant}.svg").getroot()
            assert svg.find("{*}title").text and svg.find("{*}desc").text
            labels = " ".join(node.text for node in svg.findall(".//{*}text"))
            positions = [labels.index(step) for step in actions]
            assert positions == sorted(positions)
            assert "optional" in labels.lower()
            assert not svg.findall(".//{*}script")
    guide = (ROOT / "skills/heman-dev/README.md").read_text()
    for asset in ("roles.svg", "roles-mobile.svg", "architecture.svg", "workflow.zip"):
        assert asset in guide
    assert "Archify" in guide
