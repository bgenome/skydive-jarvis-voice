#!/bin/sh
# Builds build/Jarvis.app from Jarvis.swift with the system Swift compiler.
#   jarvis/build.sh            build only
#   jarvis/build.sh --install  build, then copy to ~/Applications/Jarvis.app
#                                (quits a running copy first). The installed copy is the
#                                one to grant Accessibility and to open at login.
# Signed with your Apple Development identity when available (stable across rebuilds).
set -eu
HERE="$(cd "$(dirname "$0")" && pwd)"
VOICE="$(cd "$HERE/.." && pwd)/bin/jarvis-hebrew"
APP="$HERE/build/Jarvis.app"
rm -rf "$APP"
mkdir -p "$APP/Contents/MacOS"
swiftc -O -swift-version 5 -target arm64-apple-macos14.2 \
  "$HERE/Jarvis.swift" -o "$APP/Contents/MacOS/Jarvis"
cat > "$APP/Contents/Info.plist" <<PLIST
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0"><dict>
  <key>CFBundleIdentifier</key><string>local.skydive-jarvis-voice.hebrew</string>
  <key>CFBundleName</key><string>Jarvis</string>
  <key>CFBundleExecutable</key><string>Jarvis</string>
  <key>CFBundlePackageType</key><string>APPL</string>
  <key>CFBundleShortVersionString</key><string>0.2.0</string>
  <key>JarvisVoiceCommand</key><string>$VOICE</string>
  <key>LSMinimumSystemVersion</key><string>14.2</string>
  <key>LSUIElement</key><true/>
</dict></plist>
PLIST
# Sign with a stable identity so macOS keeps the Accessibility grant across rebuilds:
# $JARVIS_SIGN_ID if set, else the first "Apple Development" identity, else ad-hoc.
SIGN_ID="${JARVIS_SIGN_ID:-$(security find-identity -v -p codesigning 2>/dev/null | sed -n 's/.*) \([0-9A-F]\{40\}\) "Apple Development:.*/\1/p' | head -1)}"
if [ -n "$SIGN_ID" ]; then
  codesign --force --sign "$SIGN_ID" "$APP" >/dev/null
  echo "signed with identity $SIGN_ID"
else
  codesign --force --sign - "$APP" >/dev/null
  echo "signed ad-hoc (Accessibility may need re-approval after each rebuild)"
fi
echo "$APP"

if [ "${1:-}" = "--install" ]; then
  DEST="$HOME/Applications/Jarvis Hebrew.app"
  mkdir -p "$HOME/Applications"
  if [ -e "$DEST" ]; then echo "Move the old Jarvis Hebrew.app aside first"; exit 1; fi
  cp -R "$APP" "$DEST"
  echo "installed: $DEST"
fi
