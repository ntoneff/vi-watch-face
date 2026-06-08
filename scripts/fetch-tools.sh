#!/usr/bin/env bash
# Download the WFF validator + memory-footprint tools and the XSD schema into tools/.
# These are gitignored (large, re-downloadable). Run once after cloning the repo.
set -euo pipefail
cd "$(dirname "$0")/.."
mkdir -p tools
base="https://github.com/google/watchface/releases/download/release"
echo "Fetching WFF tools from $base ..."
curl -sL -o tools/wff-validator.jar   "$base/wff-validator.jar"
curl -sL -o tools/memory-footprint.jar "$base/memory-footprint.jar"
curl -sL -o tools/wff-xsd.zip          "$base/wff-xsd.zip"
( cd tools && rm -rf wff-xsd && mkdir wff-xsd && cd wff-xsd && unzip -oq ../wff-xsd.zip )
echo "Done: tools/wff-validator.jar, tools/memory-footprint.jar, tools/wff-xsd/"
