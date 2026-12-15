# WhisperPace repository checks

The owner authorized a companion change on main for the same GitHub repository, ID 1491977027. Use the manual publication route with independent review and owner merge. Leave permissions and GitHub rules unchanged.

1. Update native merge fixtures and owner approval tests first. Verify the renamed target still rejects queued merges and mismatched repository IDs.
2. Replace the repository slug in the native guard, owner checks, macOS prompt source, patch and smoke fixture. Update the patch version and test pins. Run the full suite and static scans.
3. Coordinate release with the repository rename. Pause deliveries during the switch. Verify the active skill, repository ID and existing protected checks before resuming. If verification fails, hold delivery and restore the previous name and matching release together.
