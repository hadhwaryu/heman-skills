# Changelog

## Heman Dev 4.0.10 — unreleased

- Follow the WhisperPace repository rename in delivery checks and reject a different GitHub repository ID at the new address.

## Heman Dev 4.0.9 — unreleased

- Show elapsed time or “Elapsed time unavailable” on every reply, including short chats. Include transitions in the turn total and show idle waits separately.

## Heman Dev 4.0.8 — unreleased

- Show the loaded version in every Heman Dev chat and report measured step durations, idle waits and a final timing summary.

## Heman Dev 4.0.7 — unreleased

- Distinguish external waits from user actions, group related requests and verify the result before resuming work.

## Heman Dev 4.0.4 — unreleased

- Reassess parallel work during long phases and flag idle or stale assignments without releasing ownership.
- Show local verification alongside delivery guidance and avoid repeated status work.
- Check conversation efficiency while allowing optional advice and independent completion order.

## 3.2.0 — unreleased

- Italicize the full progress line with a bold phase label. Use the theme color when soft mint is unavailable or hard to read.
- Require independent approval for the current base and head before shipment and merge.
- Keep Bugbot supplementary and record review evidence in the PR template.

## 3.0.0 — unreleased

- Add portable engineering lanes, approval gates and compact status.
- Isolate coding sessions in Git worktrees and persist session state outside the tracked tree.
- Verify same-repository GitHub PR evidence before retiring session-owned resources.
- Add a conflict-safe installer and doctor for Codex, Claude Code and Cursor.
- Replace the v2 current-checkout workflow and Cursor-specific status notes. See the [migration guide](docs/migration-v3.md).
