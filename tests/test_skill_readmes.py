"""Human-facing skill README cards, section indexes, and root catalog."""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SKILLS = ROOT / "skills"
README = ROOT / "README.md"

DEV_GUIDE = SKILLS / "heman-dev" / "README.md"
CARD_MARKERS = ("**Use when**", "**Not for**", "**Invoke**")

SECTION_INDEXES = (
    SKILLS / "extras" / "README.md",
    SKILLS / "situational" / "README.md",
    SKILLS / "human" / "README.md",
)


def _product_skill_dirs() -> list[Path]:
    dirs: list[Path] = []
    heman = SKILLS / "heman-dev"
    if (heman / "SKILL.md").is_file():
        dirs.append(heman)
    for section in ("extras", "situational", "human"):
        base = SKILLS / section
        if not base.is_dir():
            continue
        for child in sorted(base.iterdir()):
            if child.is_dir() and (child / "SKILL.md").is_file():
                dirs.append(child)
    return dirs


def _skill_names() -> list[str]:
    return [d.name for d in _product_skill_dirs()]


def test_every_product_skill_has_readme_card():
    missing = []
    weak = []
    for skill_dir in _product_skill_dirs():
        card = skill_dir / "README.md"
        if not card.is_file():
            missing.append(skill_dir.relative_to(ROOT).as_posix())
            continue
        text = card.read_text(encoding="utf-8")
        if not text.lstrip().startswith("# "):
            weak.append(f"{card.relative_to(ROOT)}: missing H1")
        for marker in CARD_MARKERS:
            if marker not in text:
                weak.append(f"{card.relative_to(ROOT)}: missing {marker}")
    assert not missing, "skills missing README.md:\n" + "\n".join(missing)
    assert not weak, "README cards missing required shape:\n" + "\n".join(weak)


def test_section_indexes_list_their_skills():
    missing_files = [p.relative_to(ROOT).as_posix() for p in SECTION_INDEXES if not p.is_file()]
    assert not missing_files, "missing section indexes:\n" + "\n".join(missing_files)

    for section in ("extras", "situational", "human"):
        index = SKILLS / section / "README.md"
        text = index.read_text(encoding="utf-8")
        names = [
            d.name
            for d in sorted((SKILLS / section).iterdir())
            if d.is_dir() and (d / "SKILL.md").is_file()
        ]
        absent = [n for n in names if n not in text]
        assert not absent, f"{index.relative_to(ROOT)} missing skills: {absent}"


def test_root_readme_catalog_lists_every_skill():
    text = README.read_text(encoding="utf-8")
    assert "## Catalog" in text, "root README needs a ## Catalog section first for cold open"
    assert text.index("## Try a skill") < text.index("## Install") < text.index("## Catalog")
    assert text.index("## Catalog") < text.index("## Permissions and recovery")
    absent = [n for n in _skill_names() if n not in text]
    assert not absent, "root README catalog missing skills:\n" + "\n".join(absent)


def test_each_card_links_to_its_own_skill_instructions():
    missing = [
        path.name for path in _product_skill_dirs()
        if "](SKILL.md)" not in (path / "README.md").read_text(encoding="utf-8")
    ]
    assert not missing, f"cards missing a direct link to SKILL.md: {missing}"


def test_catalog_links_point_to_skill_cards():
    root_text = README.read_text(encoding="utf-8")
    for skill in _product_skill_dirs():
        assert f"]({skill.relative_to(ROOT).as_posix()}/README.md)" in root_text
        if skill.parent != SKILLS:
            section_text = (skill.parent / "README.md").read_text(encoding="utf-8")
            assert f"]({skill.name}/README.md)" in section_text


def test_heman_progress_examples_match_the_skill():
    core = SKILLS / "heman-dev"
    examples = {
        "_**Heman Dev · v4.0.19 · Build** — Implementing the changes. Elapsed 0m 02s._",
        "_**Heman Dev · v4.0.19 · Verify** — Build took 2m 34s. Running the tests. Elapsed 2m 34s._",
    }
    assert examples.isdisjoint(README.read_text().splitlines())
    for path in (core / "SKILL.md", DEV_GUIDE):
        assert examples.issubset(path.read_text(encoding="utf-8").splitlines()), path


def test_humanizer_examples_cover_pasted_and_named_text():
    card = (SKILLS / "human/humanizer/README.md").read_text(encoding="utf-8")
    assert "/humanizer\nI just wanted" in card
    assert "> I'll send the draft on Friday." in card
    assert "/humanizer draft.md" in card
    assert "in place" in card


def test_cards_and_indexes_lead_back_to_catalog():
    catalog_link = "](../../README.md#catalog)"
    for index in SECTION_INDEXES:
        assert catalog_link in index.read_text(encoding="utf-8"), index
    for skill in _product_skill_dirs():
        target = catalog_link if skill.parent == SKILLS else "](../README.md)"
        assert target in (skill / "README.md").read_text(encoding="utf-8"), skill


def test_readme_walkthrough_and_navigation():
    import xml.etree.ElementTree as ET

    text = README.read_text()
    intro, catalog = text.split("## Catalog", 1)
    for name in ("wordmark-light", "wordmark-dark", "collection", "collection-mobile",
                 "offline-search", "offline-search-mobile"):
        asset = f"docs/images/{name}.svg"
        if name.startswith("offline-search"):
            assert f"../../{asset}" in DEV_GUIDE.read_text()
        else:
            assert asset in intro
        svg = ET.parse(ROOT / asset).getroot()
        assert svg.find("{http://www.w3.org/2000/svg}title").text
        assert not svg.findall(".//{http://www.w3.org/2000/svg}script")
        if name.startswith("offline-search"):
            assert "prefers-reduced-motion" in (ROOT / asset).read_text()
    assert catalog.count("<details>") >= 3
    assert catalog.count("</details>") == catalog.count("<details>")
    for skill in _product_skill_dirs():
        card = skill / "README.md"
        relative = "../../" if skill.parent == SKILLS else "../../../"
        assert f"]({relative}README.md#catalog)" in card.read_text(), card


def test_downloadable_workflow_is_a_standalone_page():
    from zipfile import ZipFile

    assert "](../../docs/workflow.zip)" in DEV_GUIDE.read_text()
    with ZipFile(ROOT / "docs/workflow.zip") as bundle:
        assert bundle.namelist() == ["workflow.html"]
        page = bundle.read("workflow.html")
        assert b"archify-software-notices" in page
        assert b"Heman Skills" in page


def test_overview_shows_one_request_and_delivery_limits():
    root = README.read_text()
    intro = root.split("## Catalog", 1)[0]
    assert f"{len(_product_skill_dirs())} skills" in intro
    text = DEV_GUIDE.read_text()
    assert "open a pull request" in text
    assert "Interactive delivery is the default" not in root
    assert "Interactive delivery is the default" not in text
    assert "Publication and merge each require explicit authorization" in text
    for token in ("Feature:", "Hotfix:", "`specs approved`", "`plan approved`"):
        assert token not in text and token not in root
    for variant in ("offline-search", "offline-search-mobile"):
        svg = (ROOT / f"docs/images/{variant}.svg").read_text()
        assert "Add offline search and open a PR" in svg
        assert "You approve" not in svg and "Open on ship" not in svg
        assert "Independent" in svg and "Pull request" in svg


def test_collection_and_individual_examples():
    root = README.read_text()
    assert root.count('src="docs/images/offline-search.svg"') == 1
    assert root.count('srcset="docs/images/offline-search-mobile.svg"') == 1
    assert root.index("Illustration") < root.index("offline-search.svg")
    assert root.index("## How it works") < root.index("lifecycle.svg") < root.index("## Install")
    assert "## Engineering workflow" not in root
    assert "## Review and merge" not in root
    for directory in _product_skill_dirs():
        page = (directory / "README.md").read_text()
        assert "## " in page and "> " in page, directory


def test_guide_links_stay_in_the_pack_and_resolve():
    import re

    guides = [README, *SECTION_INDEXES, *(d / "README.md" for d in _product_skill_dirs())]
    for guide in guides:
        for link in re.findall(r'(?:\]\(|(?:href|src|srcset)=")([^)"\s]+)', guide.read_text()):
            if link.startswith(("https://", "http://")):
                continue
            path, _, anchor = link.partition("#")
            target = (guide.parent / path).resolve() if path else guide
            assert target.is_relative_to(ROOT) and target.exists(), (guide, link)
            if anchor:
                headings = re.findall(r"^#+ (.+)$", target.read_text(), re.MULTILINE)
                anchors = {re.sub(r"[^\w -]", "", h.lower()).replace(" ", "-") for h in headings}
                assert anchor in anchors, (guide, link)


def test_task_table_and_delivery_boundaries():
    rows = README.read_text().split("### Find a skill by task", 1)[1].split("<details>", 1)[0]
    assert all(row.count("|") == 4 for row in rows.splitlines() if row.startswith("|"))
    assert "standing instruction" in DEV_GUIDE.read_text()
    assert "CI" in DEV_GUIDE.read_text()


def test_first_request_is_visible_and_copyable_before_the_workflow():
    text = README.read_text(encoding="utf-8")
    opening, _ = text.split("docs/images/collection-mobile.svg", 1)
    workflow, _ = DEV_GUIDE.read_text().split("docs/images/offline-search-mobile.svg", 1)
    assert "Add offline search for saved notes and open a pull request" in workflow
    assert "<details>" not in workflow
    assert "```text\nHeman Dev, add offline search.\nUse only notes on this device.\nBuild and verify locally.\nLeave the change unpublished.\n```" in opening
    assert max(map(len, opening.split("```text\n", 1)[1].split("```", 1)[0].splitlines())) <= 30
    assert "<details>" not in opening.split("## Install", 1)[0]
    assert "Heman Design, review" in text
    assert "He-Man Design" not in text


def test_mobile_workflow_markers_share_the_static_and_animated_rail():
    import xml.etree.ElementTree as ET

    svg = ET.parse(ROOT / "docs/images/offline-search-mobile.svg")
    markers = svg.findall(".//{*}circle")
    assert len(markers) == 5
    x = markers[0].get("cx")
    assert all(marker.get("cx") == x for marker in markers)
    ys = [int(marker.get("cy")) for marker in markers]
    assert ys == sorted(set(ys))
    rail = f"M{x} {ys[0]}V{ys[-1]}"
    paths = svg.findall(".//{*}path")
    assert {path.get("class") for path in paths} == {None, "trace"}
    assert all(path.get("d") == rail for path in paths)


def test_guide_category_links_and_install_path():
    for directory in _product_skill_dirs():
        page = (directory / "README.md").read_text()
        personal = directory.name in {"heman-dev", "heman-design", "heman-readme"}
        group = "personal" if personal else directory.parent.name
        root = "../../" if directory.parent == SKILLS else "../../../"
        target = root + "README.md#personal" if personal else "../README.md"
        assert f"({root}docs/images/nav/{group}.svg)]({target})" in page, directory
        assert f"]({root}README.md#install)" in page, directory


def test_catalog_badges_are_accessible_and_local():
    import re
    import xml.etree.ElementTree as ET

    intro = README.read_text().split("## Catalog")[0]
    for name in ("skills", "clients", "python", "personal", "extras", "situational", "human", "install",
                 "catalog", "example", "writing"):
        src = f"docs/images/nav/{name}.svg"
        match = re.search(rf'<a href="([^"]+)"><img src="{re.escape(src)}" alt="([^"]+)"></a>', intro)
        assert match and not match[1].startswith("http"), name
        svg = ET.parse(ROOT / src).getroot()
        assert svg.find("{*}title").text == match[2]
        assert int(svg.get("width")) <= 256
        assert not svg.findall(".//{*}script")


def test_catalog_examples_and_picture_fallbacks():
    import xml.etree.ElementTree as ET

    page = README.read_text()
    opening = page.split("## Catalog", 1)[0]
    assert "Cedar trail" in opening and "cedar" in opening
    assert "offline" in opening and "pull request" in opening
    for name in ("collection", "collection-mobile"):
        root = ET.parse(ROOT / f"docs/images/{name}.svg").getroot()
        labels = {node.text for node in root.findall(".//{*}text")}
        for group, total in (("Personal", 3), ("Engineering", 15), ("Situational", 11), ("Human", 2)):
            assert group in labels and str(total) in labels
        assert root.find("{*}desc").text
    for name in ("wordmark-dark", "wordmark-light"):
        root = ET.parse(ROOT / f"docs/images/{name}.svg").getroot()
        assert root.find("{*}title").text == "Heman Skills"
        assert not root.findall(".//{*}image")
    assert page.index("--agent") < page.index("install.py install")
    assert "conflict" in page and "missing" in page


def test_reader_can_follow_each_example_without_opening_the_index():
    page = README.read_text().split("<details>", 1)[0]
    assert page.index("before sending") < page.index("Heman Dev, add offline search.")
    for skill in ("heman-dev", "extras/performance-optimization", "situational/incident-rca", "human/archify"):
        assert f"](skills/{skill}/README.md)" in page
    dev = DEV_GUIDE.read_text()
    opening = dev.split("<picture>", 1)[0]
    assert "$heman-dev" in opening and "locally" in opening
    assert "Heman Dev 4.0.4 requires" not in dev
    assert "automation/README.md#heman-dev-patch-releases" in dev


def test_first_example_and_reproducible_checker_output(tmp_path):
    import json
    import subprocess
    import sys

    page = README.read_text()
    assert '<a name="mine"></a>' in page and "### Personal" in page
    assert page.index("</details>") < page.index('href="#personal"')
    assert 'href="#how-it-works"' in page
    checker = "skills/extras/heman-readme/scripts/readme_tool.py"
    assert f"python3 {checker} check" in page
    (tmp_path / "README.md").write_text("# Notes\n\n[Setup](setup.md)\n")
    for code in (1, 0):
        if not code:
            (tmp_path / "setup.md").write_text("# Setup\n")
        result = subprocess.run([sys.executable, ROOT / checker, "check", tmp_path],
                                capture_output=True, text=True, timeout=10)
        assert result.returncode == code
        errors = json.loads(result.stdout)["errors"]
        assert errors == (["Link 1: missing or outside repository"] if code else [])
        assert json.dumps(errors) in page


def test_visuals_use_safe_local_sources_and_paired_layouts():
    from xml.etree import ElementTree as ET

    page = README.read_text()
    for family in ("lifecycle", "collection", "offline-search"):
        for suffix in ("", "-mobile"):
            path = f"docs/images/{family}{suffix}.svg"
            assert path in page
            svg = ET.parse(ROOT / path).getroot()
            assert svg.find("{*}title").text and svg.find("{*}desc").text
            assert not svg.findall(".//{*}script")
    for theme in ("dark", "light"):
        svg = ET.parse(ROOT / f"docs/images/wordmark-{theme}.svg").getroot()
        assert svg.find(".//*[@id='monogram']") is not None
