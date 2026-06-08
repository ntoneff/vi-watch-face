#!/usr/bin/env bash
# Build, validate, install into the running emulator, set active, and save a screenshot.
# Start the emulator first with scripts/emulator.sh (in another terminal).
set -euo pipefail
export JAVA_HOME="${JAVA_HOME:-/opt/homebrew/opt/openjdk@17}"
export ANDROID_HOME="${ANDROID_HOME:-$HOME/Library/Android/sdk}"
ADB="$ANDROID_HOME/platform-tools/adb"
PKG="com.avina.watchface"
APK="watchface/build/outputs/apk/debug/watchface-debug.apk"
cd "$(dirname "$0")/.."

scripts/build.sh
scripts/validate.sh "${1:-1}"

echo "== Installing into emulator =="
"$ADB" install -r -g "$APK"
"$ADB" shell am broadcast \
  -a com.google.android.wearable.app.DEBUG_SURFACE \
  --es operation set-watchface --es watchFaceId "$PKG" >/dev/null

sleep 2
OUT="preview.png"
"$ADB" exec-out screencap -p > "$OUT"
echo "== Saved screenshot to $OUT =="
