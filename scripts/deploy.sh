#!/usr/bin/env bash
# Install the watch face on the Galaxy Watch 8 over Wi-Fi and set it as active.
#
# FIRST TIME ONLY — pair the watch (see README "Deploy to the watch"):
#   adb pair <WATCH_IP>:<PAIR_PORT>     # enter the 6-digit code shown on watch
#
# Then run:  scripts/deploy.sh <WATCH_IP>:<CONNECT_PORT>
set -euo pipefail
export ANDROID_HOME="${ANDROID_HOME:-$HOME/Library/Android/sdk}"
ADB="$ANDROID_HOME/platform-tools/adb"
cd "$(dirname "$0")/.."

TARGET="${1:?Usage: scripts/deploy.sh <WATCH_IP>:<CONNECT_PORT>}"
PKG="com.avina.watchface"
APK="watchface/build/outputs/apk/debug/watchface-debug.apk"

echo "== Connecting to $TARGET =="
"$ADB" connect "$TARGET"

echo "== Installing $APK =="
"$ADB" -s "$TARGET" install -r -g "$APK"

echo "== Setting active watch face =="
"$ADB" -s "$TARGET" shell am broadcast \
  -a com.google.android.wearable.app.DEBUG_SURFACE \
  --es operation set-watchface --es watchFaceId "$PKG"

echo "Done. Look at your watch."
