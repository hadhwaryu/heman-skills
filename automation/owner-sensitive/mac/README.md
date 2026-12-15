# Approving one task on a Mac

[Repository automation](../../README.md) · [Rollout conditions](../README.md)

This optional owner tool signs the existing proposal bytes. It neither
publishes files to the operator nor changes the GitHub review procedure.
Keep the [production rollout conditions](../README.md) and all exclusions.
The person reviewing the task must control the Mac login and every enrolled
biometric. macOS user presence cannot distinguish people sharing that login.

## Installation boundary

Use a dedicated owner login or device inaccessible to the coding agent,
candidate programs and operator. Never grant them remote control, access
to the signing session or permission to run the signer as the owner.
A signed program on a shared, agent-controlled desktop is insufficient.
The owner must be able to trust the dialog, executable and proposal transfer.
Keep the authenticated operator and receipt directory separate as well.

Build only from a human-reviewed release on a trusted Mac. Compile both
Swift files together with a macOS 13 or later deployment target. For example,
on Apple silicon a compile check is

    swiftc -target arm64-apple-macosx13.0 Approval.swift main.swift -o heman-owner

This produces a development executable. Before enrollment an administrator
must sign and provision the release with a stable, dedicated application
identifier and data protection keychain access restricted to that identity.
Use hardened runtime, no debugging entitlement, and a protected installation
path. Verify the code signature, entitlements and release digest out of band.
Do not run an unsigned build, switch to software keys or share a keychain
group to fix a missing entitlement. Test enrollment and access from a
subsequent launch before deploying. The Swift compiler alone cannot
demonstrate this access.

## One-time setup by the owner

Launch the verified executable from a trusted terminal in the owner session.
Use `heman-owner enroll` once. It creates a permanent Secure Enclave P-256
key with user presence required for signing. It prints only the public
allowed-signers entry. Use `heman-owner public` to retrieve it again.
A second enrollment must fail. An administrator independently verifies the
public entry and provisions the operator's protected owners file only for
qualified profiles. Never send private keys, passwords or biometrics to
the agent. Loss or replacement of the Mac requires manual revocation,
a new enrollment and fresh qualification.

## Each task

Obtain the exact JSON produced by the trusted proposal helper. Use an
owner-only working directory and a fresh output filename. The owner runs

    umask 077
    set -C
    heman-owner sign < proposal.json > proposal.json.sig

Read the entire scrollable proposal. Check the repository, session, main
base, operations, expiry, scope and paths against your intent. Cancel any
unexpected request. Click **Authenticate to sign** only when satisfied.
Check the short proposal ID against the system prompt and use the native
authentication method macOS offers. Never type a password into the tool.
Approval covers publication, in-scope corrections and protected merge.

The tool signs the immutable bytes displayed. It expects the proposal
helper's sorted JSON and printable ASCII task text. A failure can leave an
empty redirected file. Never deliver it or repeat a declined prompt.
On success transfer the unchanged pair to the trusted administrator for
the [existing deposit and withdrawal procedure](../README.md#owner-trust-and-withdrawal).
The signer checks the envelope. The operator enforces application surfaces,
session authority, review receipts and GitHub controls. No new service
receives or deploys signatures in this change.

## Verification and rollback

Run `python3 -m pytest tests/test_mac_owner.py` on a Mac. The offline
fixture signs with an ephemeral in-memory key and verifies through the
unchanged operator. It cannot establish hardware or prompt behavior.
In a separate isolated qualification run, verify both successful device
authentication and cancellation, no unprompted second signature, unavailable
hardware, denied key access from another app, and rejection of a changed
proposal. Test withdrawal before the next write and full pilot cleanup.
Do not use production to qualify a new release. To disable, hold affected
sessions, withdraw signed files, reconcile dispatched writes and remove the
trust entry through the administrator. Preserve receipts.

Implementation references include Apple's
[Secure Enclave key protection](https://developer.apple.com/documentation/security/protecting-keys-with-the-secure-enclave)
and [user presence](https://developer.apple.com/documentation/security/secaccesscontrolcreateflags/userpresence),
and the [OpenSSH signature protocol](https://github.com/openssh/openssh-portable/blob/master/PROTOCOL.sshsig).
