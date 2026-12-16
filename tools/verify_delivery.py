"""Local delivery checks. No network writes or delivery authority."""
import argparse
from concurrent.futures import ThreadPoolExecutor
from contextlib import contextmanager
import os
from pathlib import Path
import re
import signal
import subprocess
from threading import Event
import sys
import tempfile
import time

ORIGIN = "https://github.com/hadhwaryu/heman-skills.git"


def git(*args):
    return subprocess.check_output(["git", *args], timeout=30, text=True).rstrip("\n")


def clean_base(base):
    if not base or not re.fullmatch("[a-f0-9]{40}", base):
        return False
    return (git("remote", "get-url", "origin") == ORIGIN
            and git("remote", "get-url", "--push", "origin") == ORIGIN
            and git("rev-parse", "refs/remotes/origin/main") == base
            and git("rev-list", "-1", "--format=%P", "--no-commit-header", "HEAD") == base
            and not git("status", "--porcelain", "--untracked-files=all"))


def eligible(base):
    return (clean_base(base)
            and bool(re.fullmatch(r":100644 100644 [0-9a-f]{40} [0-9a-f]{40} M\tREADME.md",
                                  git("diff-tree", "--raw", "--no-abbrev", "--no-renames",
                                      "--no-commit-id", "-r", base, "HEAD"))))


def guide_eligible(base, head, tree):
    """Check scope only. The caller must supply independently reviewed revisions."""
    if not all(re.fullmatch("[0-9a-f]{40}", oid) for oid in (base, head, tree)):
        return False
    try:
        if not (clean_base(base) and git("rev-parse", "HEAD") == head
                and git("rev-parse", "HEAD^{tree}") == tree):
            return False
        rows = git("diff-tree", "--raw", "--no-abbrev", "--no-renames",
                   "--no-commit-id", "-r", base, head).split("\n")
        if len(rows) != 2:
            return False
        blobs = {}
        for row in rows:
            match = re.fullmatch(
                r":100644 100644 ([0-9a-f]{40}) ([0-9a-f]{40}) M\t"
                r"(skills/situational/[a-z-]+/(?:README|SKILL)\.md)", row)
            if not match:
                return False
            pair = []
            for oid in match.group(1, 2):
                if int(git("cat-file", "-s", oid)) > 65536:
                    return False
                pair.append(subprocess.check_output(
                    ["git", "cat-file", "blob", oid], timeout=30).decode("utf-8"))
            blobs[match[3]] = pair
        # Direct script execution puts tools/, not the repository, on sys.path.
        sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
        try:
            from automation.confirmed_skill import validate
        finally:
            sys.path.pop(0)
        validate(blobs)
        return True
    except (ValueError, OSError, ImportError, subprocess.SubprocessError):
        return False


@contextmanager
def awake():
    guard = None
    if sys.platform == "darwin":
        try:
            guard = subprocess.Popen(["/usr/bin/caffeinate", "-i", "-t", "1200"])
        except OSError:
            print("Idle sleep prevention unavailable", file=sys.stderr)
    try:
        yield
    finally:
        if guard:
            guard.terminate()
            guard.wait(timeout=5)


def snapshot():
    return time.time(), time.monotonic()


def elapsed(start, end):
    wall, active = (b - a for a, b in zip(start, end))
    if wall < 0:
        return None, active, None
    return wall, active, max(0, wall - active)


def report(name, start):
    wall, active, gap = elapsed(start, snapshot())
    print(f"{name} seconds: wall={wall} monotonic={active:.2f} unexplained={gap}", flush=True)


def commands(docs, *, guide=False):
    python = sys.executable
    tests = [python, "tools/test_worktree.py"]
    if docs or guide:
        tests = [python, "-m", "pytest", "-q", "-p", "no:cacheprovider",
                 "--cov-fail-under=79", "tests/security", "tests/test_skill_readmes.py",
                 "tests/test_readme_engineering.py", "tests/test_efficient_delivery.py"]
    if guide:
        tests.extend(f"tests/test_{name}.py" for name in (
            "confirmed_skill", "catalog_versions", "catalog_watcher", "dev_release_flow",
            "watch_release", "install_watcher"))
    scripts = sorted(str(p) for p in Path("skills").rglob("scripts") if p.is_dir())
    return {
        "tests": tests,
        "bandit": [python, "-m", "bandit", "-r", ".cursor/hooks", "tools", "automation", *scripts, "-ll"],
        "history": ["gitleaks", "git", "--redact=100", "--log-opts=--all", "."],
        "files": ["gitleaks", "dir", "--redact=100", "."],
    }


def parallel(checks, run):
    def timed(item):
        name, command = item
        start = snapshot()
        try:
            return run(command)
        finally:
            report(name, start)
    with ThreadPoolExecutor(max_workers=4) as pool:
        results = list(pool.map(timed, checks.items()))
    return all(code == 0 for code in results)


def run_check(command, env, cancelled, timeout=1200):
    # The full test runner starts pytest as a grandchild. Own the entire
    # process group so a failed verification cannot overlap the next run.
    grouped = os.name == "posix"
    process = subprocess.Popen(command, env=env, start_new_session=grouped)
    deadline = time.monotonic() + timeout
    try:
        while not cancelled.is_set():
            remaining = deadline - time.monotonic()
            if remaining <= 0:
                raise subprocess.TimeoutExpired(command, timeout)
            try:
                return process.wait(timeout=min(remaining, 0.25))
            except subprocess.TimeoutExpired:
                continue
        raise InterruptedError("verification cancelled")
    except BaseException:
        cancelled.set()
        if grouped:
            try:
                os.killpg(process.pid, signal.SIGTERM)
                # Keep leader unreaped until escalation to avoid PID reuse.
                time.sleep(0.5)
                os.killpg(process.pid, signal.SIGKILL)
            except PermissionError:
                # Darwin can report EPERM when only zombies remain.
                if process.poll() is None:
                    raise
            except ProcessLookupError:
                pass
        else:
            process.kill()
        process.wait(timeout=5)
        raise


def main():
    parser = argparse.ArgumentParser()
    profiles = parser.add_mutually_exclusive_group()
    profiles.add_argument("--reviewed-readme-base")
    profiles.add_argument("--reviewed-guide", nargs=3, metavar=("BASE", "HEAD", "TREE"))
    args = parser.parse_args()
    start = snapshot()
    if git("status", "--porcelain", "--untracked-files=all"):
        print("Commit or preserve pending edits before verification", file=sys.stderr)
        return 1
    cancelled = Event()
    with awake(), tempfile.TemporaryDirectory(prefix="delivery-") as temp:
        head = git("rev-parse", "HEAD")
        docs = eligible(args.reviewed_readme_base)
        guide = bool(args.reviewed_guide and guide_eligible(*args.reviewed_guide))
        profile = "guide + security" if guide else "README + security" if docs else "full"
        print("Local profile:", profile, flush=True)
        env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1",
                   COVERAGE_FILE=os.path.join(temp, ".coverage"))

        def run(command):
            return run_check(command, env, cancelled)

        signals = (signal.SIGINT, signal.SIGTERM)
        previous = {sig: signal.getsignal(sig) for sig in signals}
        try:
            for sig in signals:
                signal.signal(sig, lambda *_: cancelled.set())
            passed = parallel(commands(docs, guide=guide), run)
        finally:
            for sig, handler in previous.items():
                signal.signal(sig, handler)
        if cancelled.is_set():
            return 1
        if head != git("rev-parse", "HEAD") or git("status", "--porcelain"):
            return 1
        if docs and not eligible(args.reviewed_readme_base):
            return 1
        if guide and not guide_eligible(*args.reviewed_guide):
            return 1
        report("verification", start)
        return int(not passed)


if __name__ == "__main__":
    sys.exit(main())
