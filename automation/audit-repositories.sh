#!/usr/bin/env bash
# Read-only inventory. Requires authenticated gh and jq.
set -euo pipefail
owner="${1:-$(gh api user --jq .login)}"
[[ "$owner" =~ ^[a-zA-Z0-9-]+$ ]] || { echo "Invalid owner" >&2; exit 2; }
gh repo list "$owner" --limit 1000 --json nameWithOwner,isArchived,visibility,defaultBranchRef |
jq -r '.[] | select(.isArchived | not) | .nameWithOwner' |
while IFS= read -r repo; do
  gh api "repos/$repo" --jq '{repository:.full_name,visibility,default_branch,allow_auto_merge,allow_squash_merge,delete_branch_on_merge,admin:.permissions.admin}' ||
    jq -n --arg repo "$repo" '{repository:$repo,error:"metadata unavailable"}'
done
