#!/usr/bin/env python3
"""Apply main_and_directions key labels to all generated Custard JSONs.

User request 2026-12-19 12:21: flick labels (up/down especially) must be
visible ON the key face, not only in the flick popup. In Custard, the
variation's own design label is what the flick popup shows; the key face
itself renders the main key's design label. CustardKit supports the
label style "main_and_directions" (see CustardKit json/howToMake.md:
the main character in the centre, with labels shown in the four
directions around it), so this script rewrites the design label of
every custom key that has flick variations to:

    {"type": "main_and_directions", "main": <previous main label>,
     "directions": {"top": <top flick label>, "bottom": ..., ...}}

with the direction entries taken from the key's own flick variation
labels (only directions that exist). Keys without flick variations
keep their label untouched (main_and_sub long-press hints etc. stay).

Trade-off: a key that used main_and_sub loses the "sub" slot on the
face. Where the sub character is also a flick assignment (phone /
iPad letter keys: up/down flick = the long-press symbol) it stays
visible via directions. On the ofuzake home row the sub was the
long-press symbol, which is NOT a flick assignment, so that hint no
longer appears on the key face (the long-press action itself is
unchanged). This is the user's stated priority: up/down flick labels.

Run AFTER the make_*.py generators and BEFORE check.sh:
    python3 tools/make_*.py ...        # regenerate JSONs
    python3 tools/apply_direction_labels.py
    ./check.sh

Idempotent: keys already labelled main_and_directions get their
directions rebuilt from their variations.
"""
import glob
import json
import os
import sys

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DIR_ORDER = ["left", "top", "right", "bottom"]


def label_text(label):
    if not label:
        return None
    if label.get("type") == "text":
        return label.get("text")
    return label.get("main")


def convert_key(key):
    variations = [v for v in key.get("variations", [])
                  if v.get("type") == "flick_variation"]
    if not variations:
        return False
    directions = {}
    for v in variations:
        t = label_text(v.get("key", {}).get("design", {}).get("label"))
        if t:
            directions[v["direction"]] = t
    if not directions:
        return False
    design = key.get("design", {})
    label = design.get("label", {})
    if label.get("type") == "system_image":
        return False
    main = label_text(label)
    if not main:
        return False
    ordered = {d: directions[d] for d in DIR_ORDER if d in directions}
    new_label = {"type": "main_and_directions", "main": main,
                 "directions": ordered}
    if label == new_label:
        return False
    design["label"] = new_label
    return True


def main():
    files = sorted(p for d in ("flick-qwerty", "gboard-copy", "ipad", "ofuzake")
               for p in glob.glob(os.path.join(BASE, d, "*.json")))
    total = 0
    for path in files:
        with open(path, encoding="utf-8") as fh:
            data = json.load(fh)
        custards = data if isinstance(data, list) else [data]
        changed = 0
        for custard in custards:
            for k in custard["interface"]["keys"]:
                if k.get("key_type") == "custom" and convert_key(k["key"]):
                    changed += 1
        if changed:
            with open(path, "w", encoding="utf-8") as fh:
                json.dump(data, fh, ensure_ascii=False, indent=2)
        print("%s: %d keys converted" % (os.path.basename(path), changed))
        total += changed
    print("total: %d" % total)
    return 0


if __name__ == "__main__":
    sys.exit(main())
