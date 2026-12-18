#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
export PATH="/opt/homebrew/bin:/usr/local/bin:$PWD/.state/tools/bin:$PATH"
mkdir -p .state
case "${1:-male}" in
  male|female) voice="${1:-male}1" ;;
  apple) rm -f .state/neural-selected; echo 'Restored macOS voices'; exit 0 ;;
  *) echo 'Usage: bash voice.command male|female|apple'; exit 1 ;;
esac
command -v uv >/dev/null || { echo "Install uv first with brew install uv"; exit 1; }
data="$PWD/.state/blue-v2"
mkdir -p "$data/voices"
while read -r digest path; do
  target="$data/$path"
  if [[ -f "$target" && "$(shasum -a 256 "$target" | cut -d' ' -f1)" == "$digest" ]]; then continue; fi
  if [[ "$path" == model.onnx ]]; then
    source=https://huggingface.co/renikud/renikud/resolve/a59c632c8cbac0f8c63f298cad77ef3a3a2547c9
  else
    source=https://huggingface.co/notmax123/blue-onnx-v2/resolve/95ac0bb671a2d99e5c0a787cf88b6753f016ad96
  fi
  echo "Downloading $path"
  curl --proto '=https' --proto-redir '=https' -fSL --retry 3 "$source/$path" -o "$target.tmp" ||
    curl -fSL --proto '=https' --proto-redir '=https' "${source%/*}/main/$path" -o "$target.tmp"
  [[ "$(shasum -a 256 "$target.tmp" | cut -d' ' -f1)" == "$digest" ]] || { echo "Hash mismatch $path"; exit 1; }
  mv "$target.tmp" "$target"
done < hebrew/blue.sha256
uv venv --allow-existing --python 3.12 .state/blue-env
uv pip install --python .state/blue-env/bin/python --only-binary :all: -r hebrew/neural.txt
echo 'היי, בדקתי את ה־API ואת תוצאות הבדיקות ב־GitHub Actions. הכול עובד כמו שצריך, ואפשר להמשיך.' |
  .state/blue-env/bin/python -I hebrew/neural.py "$voice"
printf '%s\n' "$voice" > .state/neural-selected.tmp
mv .state/neural-selected.tmp .state/neural-selected
echo "Active voice: Blue v2 $voice"
