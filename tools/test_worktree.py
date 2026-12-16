"""Run this checkout's pytest suite without leaving generated files in it."""
import os
import subprocess
import sys
from tempfile import TemporaryDirectory


def main():
    with TemporaryDirectory(prefix="heman-tests-") as output:
        env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1",
                   COVERAGE_FILE=os.path.join(output, ".coverage"))
        return subprocess.run(
            [sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider",
             "--cov-fail-under=79"], env=env, check=False,
        ).returncode


if __name__ == "__main__":
    sys.exit(main())
