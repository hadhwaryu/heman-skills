"""Install the reviewed watcher modules as an isolated macOS user agent."""
import os
from pathlib import Path
import plistlib
import re
import subprocess
import sys
import tempfile

LABEL = "local.heman.skills-activation"
PYTHON = "/opt/homebrew/bin/python3"


def config(home, watcher):
    return {
        "Label": LABEL,
        "ProgramArguments": [PYTHON, "-IBS", str(watcher)],
        "WorkingDirectory": str(watcher.parent),
        "EnvironmentVariables": {"HOME": str(home), "PATH": "/opt/homebrew/bin:/usr/bin:/bin:/usr/sbin:/sbin"},
        "RunAtLoad": True,
        "StartInterval": 300,
        "ProcessType": "Background",
    }


def launchctl(*args):
    result = subprocess.run(["/bin/launchctl", *args], capture_output=True, text=True, timeout=15)
    if args[0] == "print" and result.returncode == 113:  # Service not found
        return None
    result.check_returncode()
    return result.stdout


def atomic_write(path, data):
    with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as temp:
        temp.write(data)
    os.replace(temp.name, path)


def previous_config(home, root, plist):
    if plist.is_symlink():
        raise ValueError("unexpected LaunchAgent symlink")
    if not plist.exists():
        return None
    if not plist.is_file() or plist.stat().st_size > 65536 or plist.stat().st_uid != os.getuid():
        raise ValueError("unexpected LaunchAgent file")
    data = plist.read_bytes()
    job = plistlib.loads(data)
    args = job.get("ProgramArguments") if isinstance(job, dict) else None
    if not isinstance(args, list) or len(args) != 3 or not isinstance(args[-1], str):
        raise ValueError("unknown LaunchAgent")
    watcher = Path(args[-1])
    if watcher != root / "watch.py" and not (
        watcher.parent.parent == root and re.fullmatch(r"release-[a-z0-9_]+", watcher.parent.name)
        and watcher.name == "watch_release.py"
    ):
        raise ValueError("unknown watcher")
    if job != config(home, watcher) or not watcher.is_file() or watcher.resolve() != watcher:
        raise ValueError("unmanaged LaunchAgent or missing watcher")
    return data


def install(home, source):
    root = home / ".agents/heman-activation"
    agents = home / "Library/LaunchAgents"
    for directory in (root, agents):
        if directory.resolve() != directory:
            raise ValueError("unexpected symlink in installation path")
        directory.mkdir(parents=True, exist_ok=True, mode=0o700)
        info = directory.stat()
        if info.st_uid != os.getuid() or info.st_mode & 0o022:
            raise ValueError("unsafe installation directory")
    lock = root / ".install-lock"
    lock.mkdir(mode=0o700)
    try:
        plist = agents / (LABEL + ".plist")
        old = previous_config(home, root, plist)
        with tempfile.TemporaryDirectory(dir=root) as temp:
            for name in ("watch_release.py", "activate_release.py", "confirmed_skill.py"):
                path = source / name
                if not path.is_file() or path.is_symlink() or path.stat().st_size > 1024 * 1024:
                    raise ValueError("missing or invalid watcher module")
                data = path.read_bytes()
                compile(data, name, "exec")
                (Path(temp) / name).write_bytes(data)
            domain = f"gui/{os.getuid()}"
            service = domain + "/" + LABEL
            status = launchctl("print", service)
            if status is not None:
                lines = [line.strip() for line in status.splitlines()]
                if old is None or f"path = {plist}" not in lines or "state = not running" not in lines:
                    raise ValueError("running or unmanaged watcher, retry when idle")
            release = Path(temp).rename(root / ("release-" + Path(temp).name))
        watcher = release / "watch_release.py"
        if old is not None:
            atomic_write(root / "previous.plist", old)
        try:
            if status is not None:
                launchctl("bootout", service)
            atomic_write(plist, plistlib.dumps(config(home, watcher)))
            launchctl("bootstrap", domain, str(plist))
        except (OSError, subprocess.SubprocessError) as exc:
            # A timeout may occur after launchd committed the requested change.
            # Never rewrite the plist under a job that is still registered.
            if launchctl("print", service) is not None:
                raise RuntimeError("inspect registered watcher before retrying") from exc
            if old is None:
                plist.unlink(missing_ok=True)
            else:
                atomic_write(plist, old)
                if status is not None:
                    launchctl("bootstrap", domain, str(plist))
            raise
        return watcher
    finally:
        lock.rmdir()


if __name__ == "__main__":
    if sys.platform != "darwin" or not all(os.access(p, os.X_OK) for p in (PYTHON, "/opt/homebrew/bin/gh")):
        sys.exit("Requires macOS with Homebrew python3 and gh in /opt/homebrew/bin")
    os.umask(0o077)
    print(install(Path.home().resolve(), Path(__file__).resolve().parent))
