"""Scope and native confirmation shared by separately installed trusted tools."""
import difflib
import re
import subprocess

# Explicit pilot. No core workflow, authorization or executable changes.
GUIDES = {"meeting-followup", "exec-summary", "star-story-bank"}
LABEL = "owner-confirmed skill guide"
DENY = re.compile(r"auth|secur|credential|secret|permission|token|policy|deploy|"
                  r"merge|approval|operator|workflow|\bci\b|payment|privacy|trading|"
                  r"install|release|signing|command|script|https?:|[<>]|\x00", re.I)


def validate(blobs):
    """Require an existing guide and only the exact accompanying version bump."""
    if len(blobs) != 2:
        raise ValueError("expected one skill guide and version")
    for name in GUIDES:
        root = f"skills/situational/{name}/"
        if set(blobs) == {root + "README.md", root + "SKILL.md"}:
            break
    else:
        raise ValueError("outside the confirmed guide pilot")
    before, after = blobs[root + "README.md"]
    old, new = blobs[root + "SKILL.md"]
    if any(len(text.encode()) > 65536 or "\x00" in text for text in (old, new, before, after)):
        raise ValueError("invalid guide size or content")
    changed = list(difflib.unified_diff(before.splitlines(), after.splitlines(), n=0))
    if not changed or len(changed) > 80 or any(DENY.search(line) for line in changed):
        raise ValueError("manual review required")
    header, sep, _ = old.partition("\n---\n")
    if not sep or not header.startswith(f"---\nname: {name}\n"):
        raise ValueError("unexpected skill header")
    match = re.search(r'\nmetadata:\n  version: "([0-9]{1,6}\.[0-9]{1,6}\.)([0-9]{1,6})"\Z', header)
    fields = re.findall(r"""^\s*['"]?(?:metadata|version)['"]?\s*:""", header, re.M)
    if not fields:
        expected = old.replace(sep, '\nmetadata:\n  version: "1.0.0"\n---\n', 1)
    elif match and len(fields) == 2 and int(match[2]) < 999999:
        expected = old[:match.start(2)] + str(int(match[2]) + 1) + old[match.end(2):]
    else:
        raise ValueError("ambiguous version")
    if new != expected:
        raise ValueError("skill instructions changed")


def confirm(number, base, head, tree):
    if type(number) is not int or number < 1 or not all(
            re.fullmatch("[0-9a-f]{40}", oid) for oid in (base, head, tree)):
        raise ValueError("invalid confirmation target")
    prompt = (f"hadhwaryu/heman-skills #{number} → main\nBase {base}\nHead {head}\nTree {tree}\n"
              "Have you reviewed these changes? Approve the protected review, squash "
              "this exact revision and retire its branch and worktree after verification?")
    script = ('on run argv\nset x to display dialog (item 1 of argv) buttons '
              '{"Cancel", "Approve and merge"} default button "Cancel" cancel button "Cancel" '
              'giving up after 90\nreturn button returned of x\nend run')
    result = subprocess.run(["/usr/bin/osascript", "-e", script, prompt],
                            text=True, capture_output=True, timeout=100, check=True)
    if result.stdout.strip() != "Approve and merge":
        raise ValueError("owner confirmation missing")


def require_hotfix(session):
    if session.get("lane") != "hotfix":
        raise ValueError("confirmed guides require a hotfix session")
