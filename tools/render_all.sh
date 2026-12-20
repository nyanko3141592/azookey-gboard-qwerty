#!/bin/bash
# Regenerate all layout previews (24 tabs) from the combined Custard JSONs.
# Each PNG is written next to its source JSON inside flick-qwerty/,
# gboard-copy/, ipad/, ofuzake/ and japanese-flick/ (tools/render_preview.py defaults).
set -eu
cd "$(dirname "$0")/.."
python3 tools/render_preview.py
