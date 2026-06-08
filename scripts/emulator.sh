#!/usr/bin/env bash
# Launch the Wear OS 6 'watch8' emulator (a round Galaxy Watch 8-like virtual device).
# Leave it running; use scripts/preview.sh to push the face into it.
set -euo pipefail
export ANDROID_HOME="${ANDROID_HOME:-$HOME/Library/Android/sdk}"
"$ANDROID_HOME/emulator/emulator" -avd watch8 "$@"
