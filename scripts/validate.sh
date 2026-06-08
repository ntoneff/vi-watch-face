#!/usr/bin/env bash
# Validate the watch face XML and the APK's memory footprint.
# Run scripts/build.sh first so the APK exists.
set -euo pipefail
export JAVA_HOME="${JAVA_HOME:-/opt/homebrew/opt/openjdk@17}"
export PATH="$JAVA_HOME/bin:$PATH"
cd "$(dirname "$0")/.."

# Format version must match the value in AndroidManifest.xml
# (property com.google.wear.watchface.format.version).
FORMAT_VERSION="${1:-1}"
APK="watchface/build/outputs/apk/debug/watchface-debug.apk"

echo "== WFF XML validation (format v$FORMAT_VERSION) =="
java -jar tools/wff-validator.jar "$FORMAT_VERSION" watchface/src/main/res/raw/watchface.xml

echo ""
echo "== Memory footprint =="
java -jar tools/memory-footprint.jar \
  --watch-face "$APK" \
  --ambient-limit-mb 10 --active-limit-mb 100
