#!/usr/bin/env python3
"""Render keyboard layout preview images from Custard JSON geometry.

Reads the combined Custard JSON files (by default all five:
flick-qwerty/flick-qwerty.json, gboard-copy/gboard-copy.json,
ipad/flick-qwerty-ipad.json, ipad/flick-qwerty-ipad-arc.json
and ofuzake/ofuzake.json), draws each tab's
key layout (main label in the center, flick assignments as small labels
placed in the flick direction, long-press assignment in a corner) and
writes PNG files as <identifier>.png next to each source JSON
(--out overrides the output directory).

These are layout diagrams computed from the JSON, not device screenshots.

Requires: Pillow (and fontTools for per-glyph font fallback, both optional-ish:
without fontTools the primary font is used for every glyph).
Fonts are NOT bundled; a Japanese font is searched on the system
(macOS Hiragino by default). Override with --font / --font-bold.
"""
import argparse
import json
import os
import sys

from PIL import Image, ImageDraw, ImageFont

SS = 2  # supersampling factor (rendered at 2x, saved at 1x for crispness)
BASE_W = 1200
PAD = 20
TITLE_H = 66
FOOT_H = 36
GAP = 6  # gap between keys (full)

BG = (201, 204, 212)
KEY_NORMAL = (255, 255, 255)
KEY_SPECIAL = (172, 177, 188)
KEY_SHADOW = (158, 163, 173)
TEXT_MAIN = (20, 20, 22)
TEXT_SUB = (92, 96, 104)
TEXT_TITLE = (30, 30, 34)
TEXT_ID = (110, 114, 122)

FONT_CANDIDATES = [
    ("/System/Library/Fonts/ヒラギノ角ゴシック W6.ttc", 0),
    ("/System/Library/Fonts/ヒラギノ角ゴシック W4.ttc", 0),
    ("/System/Library/Fonts/ヒラギノ角ゴシック W3.ttc", 0),
]
FONT_REGULAR_CANDIDATES = [
    ("/System/Library/Fonts/ヒラギノ角ゴシック W3.ttc", 0),
    ("/System/Library/Fonts/ヒラギノ角ゴシック W4.ttc", 0),
]
FALLBACK_FONTS = [
    ("/System/Library/Fonts/Apple Symbols.ttf", 0),
    ("/Library/Fonts/Arial Unicode.ttf", 0),
    ("/System/Library/Fonts/Supplemental/Arial Unicode.ttf", 0),
]


def load_cmap(path, index):
    try:
        from fontTools.ttLib import TTCollection, TTFont

        if path.endswith(".ttc"):
            coll = TTCollection(path, lazy=True)
            return coll.fonts[index].getBestCmap()
        return TTFont(path, fontNumber=index, lazy=True).getBestCmap()
    except Exception:
        return None


class FontSet:
    """Per-glyph font fallback: primary font first, then symbol fonts."""

    def __init__(self, primary, fallbacks, size):
        self.entries = []  # (cmap_or_None, ImageFont)
        for path, index in [primary] + fallbacks:
            if not path or not os.path.exists(path):
                continue
            try:
                font = ImageFont.truetype(path, size * SS, index=index)
            except Exception:
                continue
            self.entries.append((load_cmap(path, index), font))
        if not self.entries:
            raise RuntimeError("no usable font found")

    def _font_for(self, ch):
        for cmap, font in self.entries:
            if cmap is None or ord(ch) in cmap:
                return font
        return self.entries[-1][1]

    def width(self, text):
        return sum(self._font_for(ch).getlength(ch) for ch in text)

    def draw(self, d, cx, cy, text, fill, anchor="center"):
        """Draw text with its center (or left/right edge) at cx, vertical center cy."""
        total = self.width(text)
        if anchor == "center":
            x = cx - total / 2
        elif anchor == "left":
            x = cx
        else:  # right
            x = cx - total
        for ch in text:
            font = self._font_for(ch)
            w = font.getlength(ch)
            # draw with vertical centering using the glyph's own bbox
            d.text((x, cy), ch, font=font, fill=fill, anchor="lm")
            x += w
        return total


def first_existing(candidates):
    for path, index in candidates:
        if os.path.exists(path):
            return (path, index)
    return (None, 0)


SYSTEM_IMAGE_GLYPHS = {"delete.left": "⌫", "xmark": "✕"}


def label_of(key_obj):
    design = key_obj.get("design", {})
    label = design.get("label", {}) or {}
    t = label.get("type")
    if t == "text":
        return label.get("text", ""), None
    if t == "main_and_sub":
        return label.get("main", ""), label.get("sub")
    if t == "main_and_directions":
        return label.get("main", ""), None
    if t == "system_image":
        return SYSTEM_IMAGE_GLYPHS.get(label.get("system_image", ""),
                                       label.get("system_image", "")), None
    return "", None


def directions_of(key_obj):
    """Directional labels declared on the key face itself
    (label type main_and_directions) -- what azooKey draws on the key."""
    label = key_obj.get("design", {}).get("label", {}) or {}
    if label.get("type") == "main_and_directions":
        return dict(label.get("directions", {}) or {})
    return {}


def input_texts(actions):
    out = []
    for a in actions or []:
        if a.get("type") == "input" and a.get("text"):
            out.append(a["text"])
    return out


def system_label(sys_type, lang):
    if sys_type == "upper_lower":
        return "⇧"
    if sys_type == "enter":
        return "改行" if lang == "jp" else "Enter"
    if sys_type == "next_candidate":
        return "次候補" if lang == "jp" else "Space"
    if sys_type == "change_keyboard":
        return "🌐"
    if sys_type == "flick_kogaki":
        return "小ﾞﾟ"
    if sys_type == "flick_kutoten":
        return "、。？！"
    if sys_type == "flick_hira_tab":
        return "あいう"
    if sys_type == "flick_abc_tab":
        return "abc"
    if sys_type == "flick_star123_tab":
        return "☆123"
    return sys_type


def render_tab(custard, out_path, fonts):
    ident = custard["identifier"]
    lang = "en" if "_en" in ident else "jp"
    display = custard.get("metadata", {}).get("display_name", ident)
    iface = custard["interface"]
    layout = iface["key_layout"]
    cols = layout["row_count"]  # grid_fit: row_count = horizontal cells
    rows = layout["column_count"]  # column_count = vertical cells
    keys = iface["keys"]

    inner_w = BASE_W - 2 * PAD
    cell_w = inner_w / cols
    cell_h = 118 if rows >= 5 else 128
    board_h = cell_h * rows
    total_h = TITLE_H + board_h + FOOT_H

    img = Image.new("RGB", (BASE_W * SS, total_h * SS), BG)
    d = ImageDraw.Draw(img)

    def S(v):
        return v * SS

    # title
    fonts["title"].draw(d, S(PAD), S(TITLE_H / 2), display, TEXT_TITLE, anchor="left")
    fonts["id"].draw(d, S(BASE_W - PAD), S(TITLE_H / 2), ident, TEXT_ID, anchor="right")

    shown_note = "小さい文字: フリック割り当て（置かれた位置＝フリック方向）／長押し割り当て"

    for k in keys:
        spec = k["specifier"]
        x0 = PAD + spec["x"] * cell_w + GAP / 2
        y0 = TITLE_H + spec["y"] * cell_h + GAP / 2
        x1 = PAD + (spec["x"] + spec["width"]) * cell_w - GAP / 2
        y1 = TITLE_H + (spec["y"] + spec["height"]) * cell_h - GAP / 2
        rect = [S(x0), S(y0), S(x1), S(y1)]
        kw, kh = x1 - x0, y1 - y0
        cx, cy = (x0 + x1) / 2, (y0 + y1) / 2

        if k["key_type"] == "system":
            fill = KEY_SPECIAL
            main = system_label(k["key"].get("type", ""), lang)
            sub, flicks, longpress = None, {}, []
            font = fonts["sys"]
        else:
            key_obj = k.get("key", {})
            color = key_obj.get("design", {}).get("color", "normal")
            fill = KEY_SPECIAL if color == "special" else KEY_NORMAL
            main, sub = label_of(key_obj)
            flicks = {}
            for v in key_obj.get("variations", []) or []:
                if v.get("type") == "flick_variation":
                    t, _ = label_of(v.get("key", {}))
                    if t:
                        flicks[v["direction"]] = t
            flicks.update(directions_of(key_obj))
            longpress = input_texts(
                (key_obj.get("longpress_actions") or {}).get("start")
            )
            font = fonts["main"]
            # shrink main label to fit
            size = 34
            while size > 12 and font.width(main) > S(kw - 10):
                size -= 2
                if size not in fonts_main_cache:
                    fonts_main_cache[size] = FontSet(
                        fonts["primary"], fonts["fallbacks"], size
                    )
                font = fonts_main_cache[size]

        # shadow + body
        d.rounded_rectangle(
            [rect[0], rect[1] + S(2), rect[2], rect[3] + S(2)],
            radius=S(9),
            fill=KEY_SHADOW,
        )
        d.rounded_rectangle(rect, radius=S(9), fill=fill)

        if main:
            font.draw(d, S(cx), S(cy), main, TEXT_MAIN, anchor="center")

        subfont = fonts["sub"]
        shown = {main}
        if sub:
            shown.add(sub)
        # flick labels
        top = flicks.get("top")
        bottom = flicks.get("bottom")
        left = flicks.get("left")
        right = flicks.get("right")
        if top:
            subfont.draw(d, S(cx), S(y0 + 13), top, TEXT_SUB, anchor="center")
            shown.add(top)
        if bottom:
            subfont.draw(d, S(cx), S(y1 - 13), bottom, TEXT_SUB, anchor="center")
            shown.add(bottom)
        if left:
            subfont.draw(d, S(x0 + 6), S(cy), left, TEXT_SUB, anchor="left")
            shown.add(left)
        if right:
            subfont.draw(d, S(x1 - 6), S(cy), right, TEXT_SUB, anchor="right")
            shown.add(right)
        # sub label at top-right corner (skip duplicates)
        if sub and sub not in shown:
            subfont.draw(d, S(x1 - 6), S(y0 + 13), sub, TEXT_SUB, anchor="right")
            shown.add(sub)
        # long-press assignment, if not already visible, at top-left corner
        lp = "".join(longpress)
        if lp and lp not in shown:
            fonts["lp"].draw(d, S(x0 + 6), S(y0 + 12), lp, TEXT_SUB, anchor="left")

    fonts["foot"].draw(
        d, S(PAD), S(TITLE_H + board_h + FOOT_H / 2), shown_note, TEXT_SUB, anchor="left"
    )

    img = img.resize((BASE_W, total_h), Image.LANCZOS)
    img.save(out_path)
    return out_path


fonts_main_cache = {}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("files", nargs="*", help="combined Custard JSON files")
    ap.add_argument("--out", default=None, help="output directory (default: same folder as each source JSON)")
    ap.add_argument("--font", default=None, help="primary font path (bold/main)")
    ap.add_argument("--font-regular", default=None, help="font path for small labels")
    args = ap.parse_args()

    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    files = args.files or [
        os.path.join(root, "flick-qwerty", "flick-qwerty.json"),
        os.path.join(root, "gboard-copy", "gboard-copy.json"),
        os.path.join(root, "ipad", "flick-qwerty-ipad.json"),
        os.path.join(root, "ipad", "flick-qwerty-ipad-arc.json"),
        os.path.join(root, "ofuzake", "ofuzake.json"),
        os.path.join(root, "japanese-flick", "japanese-flick.json"),
    ]

    primary = (args.font, 0) if args.font else first_existing(FONT_CANDIDATES)
    regular = (
        (args.font_regular, 0)
        if args.font_regular
        else first_existing(FONT_REGULAR_CANDIDATES)
    )
    if primary[0] is None:
        print("error: no Japanese font found; pass --font", file=sys.stderr)
        return 1
    fallbacks = [f for f in FALLBACK_FONTS if os.path.exists(f[0])]

    fonts = {
        "primary": primary,
        "fallbacks": fallbacks,
        "title": FontSet(primary, fallbacks, 30),
        "id": FontSet(regular, fallbacks, 19),
        "main": FontSet(primary, fallbacks, 34),
        "sys": FontSet(primary, fallbacks, 21),
        "sub": FontSet(regular, fallbacks, 15),
        "lp": FontSet(regular, fallbacks, 13),
        "foot": FontSet(regular, fallbacks, 16),
    }

    if args.out:
        os.makedirs(args.out, exist_ok=True)
    made = []
    for path in files:
        with open(path, encoding="utf-8") as fh:
            data = json.load(fh)
        custards = data if isinstance(data, list) else [data]
        for custard in custards:
            out = os.path.join(args.out or os.path.dirname(path), custard["identifier"] + ".png")
            render_tab(custard, out, fonts)
            made.append(out)
            print("wrote", out)
    print(f"{len(made)} previews")
    return 0


if __name__ == "__main__":
    sys.exit(main())
