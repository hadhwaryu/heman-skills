"""Prepare independent skill releases in an authorized heman-skills checkout."""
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


def release_fields(header):
    """Recognize ambiguous keys too, then accept only the canonical pair."""
    return [line for line in header.splitlines()
            if re.match(r"""^\s*['"]?(?:metadata|version)['"]?\s*:""", line)]


def version(text):
    header, end, _ = text.partition("\n---\n")
    matches = re.findall(r'^  version: "([^"]+)"$', header, re.M)
    if (not end or not header.startswith("---\nname: heman-dev\n")
            or len(matches) != 1 or not re.fullmatch(VERSION, matches[0])
            or release_fields(header) != ["metadata:", f'  version: "{matches[0]}"']
            or f'\nmetadata:\n  version: "{matches[0]}"' not in header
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


SPECIAL = re.compile(r"skills/(?:extras|human|situational)/([a-z0-9]+(?:-[a-z0-9]+)*)/SKILL\.md")
TEST_FILES = {"heman-design": "tests/test_heman_design.py",
              "heman-readme": "tests/test_personal_commands.py"}


def changed(git, root, base, head=None):
    """Use NUL separators so renamed, deleted and unusual filenames keep their owner."""
    def entries(rev):
        files = git(root, "ls-tree", "-r", "--name-only", "-z", rev, "--", "skills")
        return {path for path in files.split("\0") if SPECIAL.fullmatch(path)}

    paths = entries(base)
    if head and entries(head) != paths:
        raise ValueError("catalog changes require manual installation")
    revisions = [base, head] if head else [base]
    names = git(root, "diff", "--no-renames", "--name-only", "-z", *revisions, "--", "skills")
    if not head:
        names += git(root, "ls-files", "-z", "--others", "--exclude-standard", "--", "skills")
    touched = set()
    for name in names.split("\0"):
        parts = name.split("/")
        if name.startswith(SKILL + "/"):
            touched.add(CORE)
        elif len(parts) >= 4 and parts[1] in {"extras", "human", "situational"}:
            entry = "/".join(parts[:3]) + "/SKILL.md"
            if entry not in paths:
                raise ValueError("unknown skill directory requires manual installation")
            touched.add(entry)
    return sorted(touched)


def specialist_version(text, name):
    header, end, _ = text.partition("\n---\n")
    if (not end or not header.startswith(f"---\nname: {name}\n")
            or re.findall(r"^name: (.*)$", header, re.M) != [name]):
        raise ValueError("invalid skill identity")
    fields = release_fields(header)
    if not fields:
        return None
    match = re.fullmatch(r'metadata:\n  version: "(' + VERSION + r')"', "\n".join(fields))
    if not match or match[0] not in header:
        raise ValueError("invalid skill version metadata")
    return match[1]


def advance(previous, current, apply):
    if previous is None:
        if current is None and apply:
            return "1.0.0"
        previous = "0.0.0"
    if not current or number(current) < number(previous):
        raise ValueError("missing skill version or rollback")
    if current == previous:
        if not apply:
            raise ValueError("skill changed without a version increase")
        major, minor, patch = number(previous)
        current = f"{major}.{minor}.{patch + 1}"
        if not re.fullmatch(VERSION, current):
            raise ValueError("explicit higher version required")
    return current


def check_commit(git, root, base, head):
    """Use committed objects, never import code from the candidate."""
    for entry in changed(git, root, base, head):
        old = git(root, "show", f"{base}:{entry}")
        new = git(root, "show", f"{head}:{entry}")
        if entry == CORE:
            validate(version(old), new, git(root, "show", f"{head}:{PINS}"))
        else:
            name = SPECIAL.fullmatch(entry)[1]
            advance(specialist_version(old, name), specialist_version(new, name), False)


def read_file(path):
    if (path.resolve() != path or not path.is_file() or path.stat().st_nlink != 1
            or path.stat().st_size > 1024 * 1024):
        raise ValueError("expected ordinary release files")
    return path.read_bytes().decode("utf-8")


def prepare(root, base, apply):
    from session import git

    if not re.fullmatch("[0-9a-f]{40}", base) or git(root, "rev-parse", "--show-toplevel") != str(root):
        raise ValueError("expected checkout root and full main commit")
    if git(root, "rev-parse", "--verify", "refs/remotes/origin/main^{commit}") != base:
        raise ValueError("refresh main and recheck the release base")
    updates = {}
    versions = []
    for entry in changed(git, root, base):
        old = git(root, "show", f"{base}:{entry}")
        if entry == CORE:
            versions.append(prepare_core(root, version(old), apply, updates))
            continue
        name = SPECIAL.fullmatch(entry)[1]
        text = read_file(root / entry)
        previous = specialist_version(old, name)
        current = specialist_version(text, name)
        target = advance(previous, current, apply)
        versions.append(f"{name} {target}")
        if current is None:
            text = text.replace("\n---\n", f'\nmetadata:\n  version: "{target}"\n---\n', 1)
        elif current != target:
            text = text.replace(f'  version: "{current}"', f'  version: "{target}"', 1)
        updates[entry] = text
        if name in TEST_FILES and previous:
            pin = TEST_FILES[name]
            tests = read_file(root / pin)
            for quote in ('"', '\\"'):
                token = "version: " + quote
                tests = tests.replace(token + previous + quote, token + target + quote)
            updates[pin] = tests
    if apply:
        for name, text in updates.items():
            if read_file(root / name) != text:
                (root / name).write_bytes(text.encode("utf-8"))
    return ", ".join(versions) or "No skill changes"


def prepare_core(root, previous, apply, updates):
    originals = {}
    for name in (CORE, PINS, *EXAMPLES):
        path = root / name
        if name in EXAMPLES and not path.exists() and not path.is_symlink():
            continue
        originals[name] = read_file(path)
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
    updates.update(updated)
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
