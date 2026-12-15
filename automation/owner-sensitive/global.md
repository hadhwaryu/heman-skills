## Heman Dev signed sensitive application delivery

This exception to my routine application exclusions applies only after
separate human adoption and pilot qualification for the specific repository.
Only a new, explicitly requested sensitive application task on main in one
of the existing five application profiles qualifies. Preserve narrower
instructions, repository human gates and host controls. Never use this for
heman-skills, other profiles, existing PRs, automation, policy, approval
logic, infrastructure, migrations, signing, secrets, CI, configuration,
dependencies, deployment or unclear risk. Those require human review and merge.
Do not split work, weaken tests, change protections or enable native auto-merge.

Start a new session with --scope "owner-sensitive-v1 EXACT_TASK" --operation
publish --operation remediate --eligible-merge --expect-endpoint merge.
Inspect next and the grant immediately. Use the following commands from the
verified session workspace with actual trusted values. OP is the protected
installation at $HOME/.local/share/heman-production. Use /opt/homebrew/bin/python3
with -IBS for each operator script.

1. Run owner_sensitive.py propose SESSION PATH... for the complete planned file
   set. The owner reviews and signs the proposal once outside the agent.
   Never obtain signing credentials or approve a prompt. Require a successful
   owner_sensitive.py check SESSION before build, on resume and before each
   operation. Require session.py check-delivery for the applicable operation
   before each write. A signature alone cannot release a hold or expand scope.
2. Verify the complete suite and commit. Require fresh independent approval
   and specialist findings for the exact main base, head and tree. Compare
   behavior to the signed purpose. Keep evidence outside the commit. Only
   the trusted lead may attest an actual approval. For each new head run
   deliver.py attest-sensitive REPO SESSION 0 BASE HEAD TREE REVIEWER once.
   Use the bare repository name and actual reviewer identifier. Repeat with
   verify-sensitive before push and PR creation. Follow normal recording,
   ready, monitoring and bounded remediation procedures. Each replacement
   needs new verification, review and attestation.
3. At monitor-and-check-merge with required CI passing, exclusive main and
   only operator review and gate remaining, use check-sensitive then
   deliver-sensitive with the actual PR number replacing 0. Run delivery once.
   The operator requires counted approval and protected squash. Reconcile
   interrupted jobs before any action. Never retry a started write automatically.
4. Verify the receipt, provider result, submitted head, parent, tree and
   remote deletion before session cleanup and safe fast-forward. Stop on
   drift, withdrawal, missing evidence or expiry. Never substitute a routine
   grant or bypass a human gate.

For new signed Whisper native hotkey work use the scope prefix
`owner-sensitive-v1 native-hotkeys ` followed by the exact purpose.
Sign only the required paths. The allowed native handlers are
`src-tauri/src/shortcut/native_keys.rs` and
`src-tauri/src/shortcut/native_keys/finish.rs`. Permit
`src-tauri/src/transcription_coordinator.rs` only with a changed handler
for that purpose. Require independent specialist review of active recording
boundaries, event consumption, modifiers, secure input, repeats, cancellation
and unintended paste or submission. Unrelated behavior, broader capture,
unknown risk or any out-of-scope file requires the manual route.
