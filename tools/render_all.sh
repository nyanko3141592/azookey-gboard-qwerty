#!/bin/bash
# Regenerate all layout previews (20 tabs) from the combined Custard JSONs.
# Each PNG is written next to its source JSON inside flick-qwerty/,
# gboard-copy/, ipad/ and ofuzake/ (tools/render_preview.py defaults).
set -eu
cd "$(dirname "$0")/.."
python3 tools/render_preview.py
