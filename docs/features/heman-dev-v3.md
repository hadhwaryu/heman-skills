# Heman Dev v3 upgrade

Status: implemented on the upgrade branch, pending release review and host validation.

## Findings

- The core skill and its regression suite explicitly require the current checkout, Cursor session notes and HTML status. The spec, ship guide, README and Cursor workflow rule repeat these instructions. Migrate them together when activating v3.
- The Cursor worktree adapter copies a local environment file into new worktrees. Review that migration separately from the portable runtime. The runtime does not copy it.
- The core defines shipping and review around Bugbot. A provider-independent review is needed before the portable workflow replaces that guidance.
- Archived plans capture earlier worktree policy decisions. Preserve those as history.

## Foundation

Each session gets a UUID and a private directory below the common Git directory. A journal records workspace ownership and transitions. The original checkout remains the entry point for listing and recovering sessions. Use an explicit local base when a repository lacks a configured remote default or has more than one plausible local base. A detached host-managed linked worktree can be registered when clean and at the selected base.

Abort refuses host workspaces, changes, ignored files, and commits beyond the original base. Operations assume a trusted local repository and exclusive use of a session's workspace while mutating it. A process killed while holding a lock may need operator inspection before the lock is cleared.

The installer links the existing skill directories from a stable checkout. Doctor checks metadata and filesystem layout. Live discovery still needs testing on each client.

- [Codex installation paths](https://developers.openai.com/api/reference/cli)
- [Claude Code skill discovery](https://code.claude.com/docs/en/skills)
- [Cursor skill discovery](https://cursor.com/docs/skills)

## Remaining release work

Same-repository GitHub attestation, local cleanup and lease-protected remote retirement are implemented. Live discovery on all three clients, a live merged-PR cleanup smoke test and Heman Whisper validation remain pending.
