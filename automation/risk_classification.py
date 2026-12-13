"""Conservative advisory classifier. Not a trusted merge authorization."""
import json
import sys
from pathlib import PurePosixPath

def classify(files):
    if not isinstance(files, list) or not files:
        return "high"
    for item in files:
        if not isinstance(item, dict) or item.get("status") != "modified":
            return "high"
        name = item.get("filename")
        if not isinstance(name, str) or not name or "\\" in name:
            return "high"
        path = PurePosixPath(name)
        if path.is_absolute() or ".." in path.parts:
            return "high"
        # Only explicitly named documentation files are low risk.
        if name not in {"README.md", "CHANGELOG.md", "CONTRIBUTING.md"}:
            return "high"
    return "low"

def main():
    try:
        files = json.loads(sys.stdin.read(1000001))
        print(classify(files))
    except (ValueError, TypeError):
        print("high")

if __name__ == "__main__":
    main()
