#!/bin/bash
set -euo pipefail
export PATH="/opt/homebrew/bin:/usr/local/bin:$PATH"
cd "$(dirname "$0")"
export GH_HOST=github.com
if ! command -v gh >/dev/null; then
  command -v brew >/dev/null || { echo 'Install GitHub CLI from https://cli.github.com and run again.'; exit 1; }
  brew install gh
fi
gh auth status --hostname github.com >/dev/null 2>&1 || gh auth login --hostname github.com --web
owner=$(gh api user --jq .login)
[[ -z "${EXPECTED_OWNER:-}" || "$owner" == "$EXPECTED_OWNER" ]] || { echo "Switch gh to $EXPECTED_OWNER first."; exit 1; }
repo="$owner/skydive-jarvis-voice"
upstream=plazatm/skydive-jarvis-voice
if ! gh repo view "$repo" >/dev/null 2>&1; then
  gh repo fork "$upstream" --clone=false --remote=false
fi
for i in {1..12}; do
  parent=$(gh api "repos/$repo" --jq '.parent.full_name' 2>/dev/null || true)
  [[ "$parent" == "$upstream" ]] && break
  sleep 2
done
[[ "$parent" == "$upstream" ]] || { echo 'Fork parent check failed'; exit 1; }
git -c credential.helper= -c 'credential.helper=!gh auth git-credential' push "https://github.com/$repo.git" refs/heads/hebrew-local:refs/heads/hebrew-local
[[ $(gh api "repos/$repo/commits/hebrew-local" --jq .sha) == $(git rev-parse hebrew-local) ]]
echo "https://github.com/$repo/tree/hebrew-local"
