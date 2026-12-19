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
  "$BIN" ofuzake.json ofuzake-jp.json ofuzake-en.json flick-qwerty-ipad.json flick-qwerty-ipad-jp.json flick-qwerty-ipad-en.json flick-qwerty-ipad-jp-sym1.json flick-qwerty-ipad-jp-sym2.json flick-qwerty-ipad-en-sym1.json flick-qwerty-ipad-en-sym2.json flick-qwerty.json flick-qwerty-jp.json flick-qwerty-en.json flick-qwerty-jp-sym1.json flick-qwerty-jp-sym2.json flick-qwerty-en-sym1.json flick-qwerty-en-sym2.json gboard-copy.json gboard-copy-jp.json gboard-copy-en.json gboard-copy-jp-sym1.json gboard-copy-jp-sym2.json gboard-copy-en-sym1.json gboard-copy-en-sym2.json || rc=1
else
  echo "FAIL: validator binary not found and build failed"
  rc=1
fi
echo "check.sh exit code: $rc"
exit $rc
