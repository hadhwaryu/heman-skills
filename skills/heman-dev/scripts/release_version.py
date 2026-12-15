"""Prepare the Heman Dev release in an authorized heman-skills checkout."""
import argparse
from pathlib import Path
import re
import subprocess

SKILL = "skills/heman-dev"
CORE = SKILL + "/SKILL.md"
PINS = "tests/test_v3_workflow.py"
EXAMPLES = (SKILL + "/README.md", SKILL + "/references/workflow.md",
            SKILL + "/references/agent-orchestration.md", "tests/test_skill_readmes.py")
VERSION = r"(?:0|[1-9][0-9]{0,5})(?:\.(?:0|[1-9][0-9]{0,5})){2}"


def number(version):
    return tuple(map(int, version.split(".")))


def version(text):
    header, end, _ = text.partition("\n---\n")
    matches = re.findall(r'^  version: "([^"]+)"$', header, re.M)
    if (not end or not header.startswith("---\nname: heman-dev\n")
            or len(matches) != 1 or not re.fullmatch(VERSION, matches[0])
            or text.splitlines().count("# Heman Dev " + matches[0]) != 1):
        raise ValueError("invalid Heman Dev version or heading")
    return matches[0]


def pins(value):
    return (f"""    assert '  version: "{value}"' in text.splitlines()""",
            f'    assert "# Heman Dev {value}" in text.splitlines()')


def validate(previous, core, tests):
    current = version(core)
    if number(current) <= number(previous):
        raise ValueError("Heman Dev changed without a newer version; run release_version.py with --apply")
    if any(tests.splitlines().count(line) != 1 for line in pins(current)):
        raise ValueError("Heman Dev version test pins do not match")


def check_commit(git, root, base, head):
    """Use committed objects, never import code from the candidate."""
    if git(root, "diff", "--no-renames", "--name-only", base, head, "--", SKILL):
        previous = version(git(root, "show", f"{base}:{CORE}"))
        validate(previous, git(root, "show", f"{head}:{CORE}"),
                 git(root, "show", f"{head}:{PINS}"))


def prepare(root, base, apply):
    from session import git

    if not re.fullmatch("[0-9a-f]{40}", base) or git(root, "rev-parse", "--show-toplevel") != str(root):
        raise ValueError("expected checkout root and full main commit")
    if git(root, "rev-parse", "--verify", "refs/remotes/origin/main^{commit}") != base:
        raise ValueError("refresh main and recheck the release base")
    if not (git(root, "diff", "--no-renames", "--name-only", base, "--", SKILL)
            or git(root, "ls-files", "--others", "--exclude-standard", "--", SKILL)):
        return "No Heman Dev changes"
    previous = version(git(root, "show", f"{base}:{CORE}"))
    originals = {}
    for name in (CORE, PINS, *EXAMPLES):
        path = root / name
        if name in EXAMPLES and not path.exists() and not path.is_symlink():
            continue
        if (path.resolve() != path or not path.is_file() or path.stat().st_nlink != 1
                or path.stat().st_size > 1024 * 1024):
            raise ValueError("expected ordinary release files")
        originals[name] = path.read_bytes().decode("utf-8")
    current = version(originals[CORE])
    if not apply:
        validate(previous, originals[CORE], originals[PINS])
        return current
    if number(current) < number(previous):
        raise ValueError("version rollback")
    if current == previous:
        major, minor, patch = number(previous)
        current = f"{major}.{minor}.{patch + 1}"
    updated = {}
    for name, text in originals.items():
        if name == CORE:
            text = text.replace(f'  version: "{previous}"\n', f'  version: "{current}"\n', 1)
            text = text.replace(f"# Heman Dev {previous}\n", f"# Heman Dev {current}\n", 1)
        if name == PINS:
            for old, new in zip(pins(previous), pins(current)):
                text = text.replace(old + "\n", new + "\n")
        updated[name] = text.replace(f"Heman Dev · v{previous} ·", f"Heman Dev · v{current} ·")
    validate(previous, updated[CORE], updated[PINS])
    for name, text in updated.items():
        if text != originals[name]:
            (root / name).write_bytes(text.encode("utf-8"))
    return current


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("base", help="full verified main commit SHA")
    parser.add_argument("--apply", action="store_true", help="update the release before testing")
    args = parser.parse_args()
    try:
        print(prepare(Path.cwd(), args.base, args.apply))
    except (OSError, ValueError, subprocess.SubprocessError) as error:
        parser.exit(1, f"Release preparation stopped: {error}\n")
