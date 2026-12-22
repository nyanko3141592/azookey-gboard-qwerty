#!/bin/bash
# azooKey Gboard-style QWERTY - one-command check
# Stage 1: validate.py (structure / geometry / flick symbol maps / extra keys)
# Stage 2: CustardKit Codable decode check (tools/CustardValidator).
#   If the validator binary has not been built yet, it is built with SwiftPM
#   (fetches azooKey/CustardKit from GitHub; requires network and Swift).
set -u
cd "$(dirname "$0")"
rc=0
echo "== Stage 1: validate.py =="
python3 validate.py || rc=1
echo
echo "== Stage 2: CustardKit decode (custard-validate) =="
BIN="tools/CustardValidator/.build/release/custard-validate"
if [ ! -x "$BIN" ]; then
  echo "validator not built; building with SwiftPM..."
  (cd tools/CustardValidator && swift build -c release) || rc=1
fi
if [ -x "$BIN" ]; then
  "$BIN" japanese-flick/japanese-flick.json japanese-flick/japanese-flick-phone.json japanese-flick/japanese-flick-ipad.json agent-control/agent-control.json agent-control/agent-control-quick.json agent-control/agent-control-command.json agent-control/agent-control-prompt-draft.json ofuzake/ofuzake.json ofuzake/ofuzake-jp.json ofuzake/ofuzake-en.json ipad/flick-qwerty-ipad.json ipad/flick-qwerty-ipad-jp.json ipad/flick-qwerty-ipad-en.json ipad/flick-qwerty-ipad-jp-sym1.json ipad/flick-qwerty-ipad-jp-sym2.json ipad/flick-qwerty-ipad-en-sym1.json ipad/flick-qwerty-ipad-en-sym2.json ipad/flick-qwerty-ipad-arc.json ipad/flick-qwerty-ipad-arc-jp.json ipad/flick-qwerty-ipad-arc-en.json flick-qwerty/flick-qwerty.json flick-qwerty/flick-qwerty-jp.json flick-qwerty/flick-qwerty-en.json flick-qwerty/flick-qwerty-jp-sym1.json flick-qwerty/flick-qwerty-jp-sym2.json flick-qwerty/flick-qwerty-en-sym1.json flick-qwerty/flick-qwerty-en-sym2.json gboard-copy/gboard-copy.json gboard-copy/gboard-copy-jp.json gboard-copy/gboard-copy-en.json gboard-copy/gboard-copy-jp-sym1.json gboard-copy/gboard-copy-jp-sym2.json gboard-copy/gboard-copy-en-sym1.json gboard-copy/gboard-copy-en-sym2.json || rc=1
else
  echo "FAIL: validator binary not found and build failed"
  rc=1
fi
echo
echo "== Stage 3: MCP bundled keyboards sync =="
python3 tools/sync_bundled_keyboards.py --check || rc=1
echo "check.sh exit code: $rc"
exit $rc
