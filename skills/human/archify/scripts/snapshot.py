"""Prepare an isolated, source-linked snapshot without changing the checked-out repo."""

import argparse
import json
import os
import shutil
import subprocess
import tempfile
from pathlib import Path
from urllib.parse import urlsplit


def git(repo, *args, optional=False):
    env = {key: os.environ[key] for key in ("PATH", "SYSTEMROOT", "WINDIR") if key in os.environ}
    env.update(GIT_CONFIG_NOSYSTEM="1", GIT_CONFIG_GLOBAL=os.devnull, GIT_TERMINAL_PROMPT="0")
    command = ["git", "--no-replace-objects", "-c", f"core.hooksPath={os.devnull}",
               "-C", str(repo), *args]
    result = subprocess.run(command, env=env, capture_output=True, timeout=30)
    if result.returncode:
        if optional and result.returncode == 1:
            return b""
        raise ValueError("Git could not prepare the requested local revision")
    return result.stdout


def blocked_path(path):
    parts = path.lower().split(b"/")
    name = parts[-1]
    return (b".git" in parts or b".streamops" in parts or
            (name.startswith((b".env", b".envrc")) and name != b".env.example") or
            name.endswith((b".pem", b".key", b".sqlite", b".sqlite3", b".db")))


def prepare(repository, ref):
    root = Path(os.fsdecode(git(repository, "rev-parse", "--show-toplevel").rstrip(b"\n"))).resolve()
    revision = git(root, "rev-parse", "--verify", "--end-of-options", f"{ref}^{{commit}}").strip().decode()
    entries = git(root, "ls-tree", "-rz", revision).split(b"\0")
    for entry in filter(None, entries):
        metadata, path = entry.split(b"\t", 1)
        if metadata.split()[0] not in (b"100644", b"100755") or blocked_path(path):
            raise ValueError("Snapshot refused: unsafe tracked entries")
    temp = Path(tempfile.mkdtemp(prefix="heman-archify-")).resolve()
    if temp.is_relative_to(root):
        temp.rmdir()
        raise ValueError("Temporary artifact directory must be outside the target repository")
    try:
        source = temp / "source"
        source.mkdir()
        output = temp / "output"
        output.mkdir()
        git(source, "init", "-q")
        git(source, "-c", "protocol.file.allow=always", "fetch", "-q", "--no-tags", "--depth=1",
            "--", str(root), revision)
        git(source, "checkout", "-q", "--detach", revision)
        origin = os.fsdecode(git(root, "config", "--get", "remote.origin.url", optional=True).strip())
        parsed = urlsplit(origin)
        if (parsed.scheme == "https" and parsed.hostname and parsed.username is None
                and not parsed.query and not parsed.fragment):
            git(source, "remote", "add", "origin", origin)
        return {"source": str(source), "output": str(output), "revision": revision}
    except (ValueError, OSError, subprocess.TimeoutExpired):
        shutil.rmtree(temp)
        raise


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("repository", type=Path)
    parser.add_argument("--ref", default="HEAD")
    args = parser.parse_args()
    try:
        print(json.dumps(prepare(args.repository, args.ref)))
    except (ValueError, OSError, subprocess.TimeoutExpired) as error:
        parser.exit(1, f"{error}\n")


if __name__ == "__main__":
    main()
