"""Install or diagnose flat skill links for Codex, Claude Code, and Cursor."""
import argparse
import re
from pathlib import Path

ADAPTERS = {"codex": ".agents", "claude": ".claude", "cursor": ".cursor"}
ROOT = Path(__file__).resolve().parents[2]


def catalog():
    sources = [ROOT / "heman-dev"]
    for section in ("extras", "situational", "human"):
        sources.extend(sorted(path.parent for path in (ROOT / section).glob("*/SKILL.md")))
    names = set()
    for source in sources:
        text = (source / "SKILL.md").read_text(encoding="utf-8")
        frontmatter = text.split("\n---\n", 1)[0]
        name = source.name
        if (
            name in names
            or not text.startswith("---\n")
            or "\n---\n" not in text
            or not re.fullmatch("[a-z0-9]+(?:-[a-z0-9]+)*", name)
            or f"name: {name}" not in frontmatter.splitlines()
            or not re.search(r"^description: +\S", frontmatter, re.MULTILINE)
        ):
            raise ValueError(f"invalid or duplicate skill metadata: {name}")
        names.add(name)
    return sources


def ensure_link(destination, source, install):
    if destination.is_symlink() and destination.resolve() == source.resolve():
        return "ok"
    if destination.exists() or destination.is_symlink():
        return "conflict"
    if not install:
        return "missing"
    try:
        destination.symlink_to(source, target_is_directory=True)
    except FileExistsError:
        return ensure_link(destination, source, False)
    return "ok"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("install", "doctor"))
    parser.add_argument("--home", type=Path, default=Path.home())
    parser.add_argument("--agent", choices=ADAPTERS, action="append")
    args = parser.parse_args()
    try:
        sources = catalog()
        install = args.action == "install"
        clean = True
        for agent in dict.fromkeys(args.agent or ADAPTERS):
            target = args.home / ADAPTERS[agent] / "skills"
            if not target.resolve().is_relative_to(args.home.resolve()):
                print(f"{agent}: skill directory resolves outside the selected home")
                clean = False
                continue
            if install:
                target.mkdir(parents=True, exist_ok=True)
            for source in sources:
                status = ensure_link(target / source.name, source, install)
                clean &= status == "ok"
                print(f"{agent} {source.name}: {status}")
        return 0 if clean else 1
    except (OSError, ValueError, RuntimeError) as error:
        parser.exit(1, f"{error}\n")


if __name__ == "__main__":
    raise SystemExit(main())
