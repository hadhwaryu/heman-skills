"""Switch an existing stable three-host installation to an exact reviewed main tree."""
import argparse
import hashlib
import os
from pathlib import Path
import re
import subprocess
import tempfile
from uuid import uuid4


def git(*args):
    return subprocess.run(["git", "--no-replace-objects", *args], check=True,
                          capture_output=True, timeout=30).stdout


def confirm(commit, tree):
    for ref, expected in (("refs/remotes/origin/main", commit), (commit + "^{tree}", tree)):
        if git("rev-parse", "--verify", ref).decode().strip() != expected:
            raise ValueError("main or reviewed tree changed")


def manifest(commit):
    files = {}
    for item in git("ls-tree", "-rz", commit).split(b"\0")[:-1]:
        info, name = item.decode().split("\t", 1)
        mode, kind, oid = info.split()
        path = Path(name)
        if (mode not in {"100644", "100755"} or kind != "blob" or path.is_absolute()
                or ".." in path.parts or ".git" in path.parts):
            raise ValueError("expected ordinary tracked files")
        files[path] = (oid, int(mode[-3:], 8))
    return files


def verify(snapshot, files, *, expected_version, allow_rebuild=False):
    rebuild = False
    if snapshot.is_symlink() or not snapshot.is_dir():
        raise ValueError("invalid release directory")
    for path in snapshot.rglob("*"):
        if path.is_symlink():
            raise ValueError("unexpected symlink in release")
        relative = path.relative_to(snapshot)
        if path.is_dir() or relative in files:
            continue
        # Cache bytes are never read, copied or approved. Recognize only the
        # shape of an import of a tracked module and rebuild from reviewed Git.
        module = re.fullmatch(r"([\w-]+)\.cpython-[0-9]+t?(?:\.opt-[12])?\.pyc", path.name)
        if (not allow_rebuild or not module or not path.is_file()
                or relative.parent.name != "__pycache__"
                or relative.parent.parent / (module[1] + ".py") not in files):
            raise ValueError("unexpected entry in release")
        rebuild = True
    for relative, (oid, mode) in files.items():
        path = snapshot / relative
        if not path.is_file() or path.stat().st_mode & 0o777 != mode:
            raise ValueError("release mode mismatch")
        data = path.read_bytes()
        # Git SHA-1 object identity, not a signature. The tree pin comes from review.
        if hashlib.sha1(f"blob {len(data)}\0".encode() + data, usedforsecurity=False).hexdigest() != oid:
            raise ValueError("release content mismatch")
    skill = (snapshot / "skills/heman-dev/SKILL.md").read_text()
    header = skill.split("\n---\n", 1)
    if (len(header) != 2 or not skill.startswith("---\nname: heman-dev\n")
            or not re.fullmatch(r"[0-9]+\.[0-9]+\.[0-9]+", expected_version)
            or re.findall(r"^  version: (.*)$", header[0], re.M) != [f'"{expected_version}"']):
        raise ValueError("unexpected release version")
    return rebuild


def check_links(home, active, paths):
    catalog = [p.parent for p in paths if p.name == "SKILL.md" and p.parts[0] == "skills"
               and (len(p.parts) == 3 or (len(p.parts) == 4 and p.parts[1] in {"extras", "human", "situational"}))]
    for adapter in (".agents", ".claude", ".cursor"):
        for link in (home / adapter / "skills").iterdir():
            if link.is_symlink() and link.readlink().is_relative_to(active):
                if link.readlink().relative_to(active) not in catalog:
                    raise ValueError(f"removed managed skill: {link}")
        for path in catalog:
            link = home / adapter / "skills" / path.name
            if not link.is_symlink() or link.readlink() != active / path:
                raise ValueError(f"unmanaged skill link: {link}")
    return len(catalog) * 3


def activate(home, previous, commit, tree, *, expected_version="4.0.3", last_check=None):
    if not all(re.fullmatch("[0-9a-f]{40}", oid) for oid in (commit, tree)):
        raise ValueError("expected full commit and reviewed tree IDs")
    confirm(commit, tree)
    files = manifest(commit)
    root = home / ".agents/skill-sources"
    active = root / "heman-skills-active"
    target = root / ("heman-skills-" + commit)
    if not root.resolve().is_relative_to(home) or not active.is_symlink():
        raise ValueError("expected managed installation")
    lock = root / ".activation-lock"
    lock.mkdir()
    try:
        original = active.readlink()
        # A prior cache rebuild may already be active for this exact commit.
        if original.parent == root and re.fullmatch(target.name + r"-[0-9a-f]{32}", original.name):
            target = original
        if original not in {previous, target} or not original.is_dir():
            raise ValueError("unexpected active snapshot")
        count = check_links(home, active, files)
        with tempfile.TemporaryDirectory(dir=root) as directory:
            stage = Path(directory) / "snapshot"
            if target.exists() or target.is_symlink():
                if verify(target, files, expected_version=expected_version, allow_rebuild=True):
                    target = root / f"heman-skills-{commit}-{uuid4().hex}"
            if not target.exists() and not target.is_symlink():
                for relative, (oid, mode) in files.items():
                    path = stage / relative
                    path.parent.mkdir(parents=True, exist_ok=True)
                    with path.open("xb") as stream:
                        stream.write(git("cat-file", "blob", oid))
                    path.chmod(mode)
                verify(stage, files, expected_version=expected_version)
                stage.rename(target)
            confirm(commit, tree)
            if last_check is not None:
                last_check()
            # A remote check can take seconds. Trust only the bytes still here.
            verify(target, files, expected_version=expected_version)
            check_links(home, active, files)
            if active.readlink() != original:
                raise ValueError("active snapshot changed")
            switch = Path(directory) / "switch"
            switch.symlink_to(target)
            os.replace(switch, active)
            try:
                check_links(home, active, files)
                if active.resolve() != target.resolve():
                    raise ValueError("switch verification failed")
            except (OSError, ValueError):
                if active.readlink() == target:
                    switch.symlink_to(original)
                    os.replace(switch, active)
                raise
            print(f"Activated {commit} across {count} skill links")
    finally:
        lock.rmdir()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("commit")
    parser.add_argument("tree")
    parser.add_argument("--expected-version", default="4.0.3")
    parser.add_argument("--previous", type=Path, required=True)
    parser.add_argument("--home", type=Path, default=Path.home())
    args = parser.parse_args()
    try:
        activate(args.home.resolve(), args.previous, args.commit, args.tree, expected_version=args.expected_version)
    except (OSError, ValueError, IndexError, subprocess.SubprocessError) as exc:
        parser.exit(1, f"Activation halted: {exc}\n")
