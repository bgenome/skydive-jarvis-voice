#!/bin/bash
set -euo pipefail
export PATH="/opt/homebrew/bin:/usr/local/bin:$PATH"
cd "$(dirname "$0")"
[[ $(uname -s) == Darwin && $(uname -m) == arm64 ]] || { echo "Use native Terminal on Apple Silicon."; exit 1; }
if ! xcrun -f swiftc >/dev/null 2>&1; then
  echo 'Install Apple Command Line Tools and run this again.'
  xcode-select --install
  exit 1
fi
if ! command -v uv >/dev/null; then
  if command -v brew >/dev/null; then
    brew install uv
  else
    /usr/bin/python3 -m pip install --target "$PWD/.state/tools" --upgrade --only-binary=:all: 'uv>=0.9,<1'
    export PATH="$PWD/.state/tools/bin:$PATH"
  fi
fi
uv venv --allow-existing --python 3.14 .venv-hebrew
uv pip install --python .venv-hebrew/bin/python --only-binary :all: --require-hashes -r hebrew/requirements.txt
.venv-hebrew/bin/python -m unittest discover -s hebrew
bin/jarvis-hebrew --check
jarvis/build.sh --install
app="$HOME/Applications/Jarvis Hebrew.app"
codesign --verify --strict "$app"
open "$app"
echo 'Paste the text from TextEdit into ChatGPT > Settings > Integrations > Skydive > Custom instructions.'
open -a TextEdit "$PWD/hebrew/skydive.txt"
printf '%s\n' 'שלום, בדקתי את ה־API עם GitHub Actions והכול עובד.' | bin/jarvis-hebrew
echo 'Try Control-Option-J and Return. Control-Option-Period stops speech.'
