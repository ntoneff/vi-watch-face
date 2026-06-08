#!/usr/bin/env bash
# Build the debug APK for the watch face.
set -euo pipefail
export JAVA_HOME="${JAVA_HOME:-/opt/homebrew/opt/openjdk@17}"
export ANDROID_HOME="${ANDROID_HOME:-$HOME/Library/Android/sdk}"
cd "$(dirname "$0")/.."
./gradlew :watchface:assembleDebug "$@"
echo "APK: watchface/build/outputs/apk/debug/watchface-debug.apk"
