"""Layout preview rendering for Custard JSON (PNG bytes).

Adapted from this repository's tools/render_preview.py: draws each tab's key
layout (main label centered, flick assignments as small labels placed in the
flick direction, long-press assignment in a corner). These are layout
diagrams computed from the JSON geometry, not device screenshots.

Fonts are searched on the system (macOS Hiragino, Linux Noto CJK / DejaVu).
Override with the AZOOKEY_CUSTARD_FONT environment variable (path to a
.ttf/.ttc that covers the labels you use).
"""
import os

from PIL import Image, ImageDraw, ImageFont

SS = 2  # supersampling factor
BASE_W = 1200
PAD = 20
TITLE_H = 66
FOOT_H = 36
GAP = 6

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
    ("/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc", 0),
    ("/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc", 0),
    ("/usr/share/fonts/truetype/noto/NotoSansCJK-Regular.ttc", 0),
    ("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 0),
    ("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 0),
]
FONT_REGULAR_CANDIDATES = [
    ("/System/Library/Fonts/ヒラギノ角ゴシック W3.ttc", 0),
    ("/System/Library/Fonts/ヒラギノ角ゴシック W4.ttc", 0),
    ("/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc", 0),
    ("/usr/share/fonts/truetype/noto/NotoSansCJK-Regular.ttc", 0),
    ("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 0),
]
FALLBACK_FONTS = [
    ("/System/Library/Fonts/Apple Symbols.ttf", 0),
    ("/Library/Fonts/Arial Unicode.ttf", 0),
    ("/System/Library/Fonts/Supplemental/Arial Unicode.ttf", 0),
    ("/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc", 0),
    ("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 0),
]


def _load_cmap(path, index):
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
        self.entries = []
        for path, index in [primary] + fallbacks:
            if not path or not os.path.exists(path):
                continue
            try:
                font = ImageFont.truetype(path, size * SS, index=index)
            except Exception:
                continue
            self.entries.append((_load_cmap(path, index), font))
        if not self.entries:
            raise RuntimeError("no usable font found; set AZOOKEY_CUSTARD_FONT")

    def _font_for(self, ch):
        for cmap, font in self.entries:
            if cmap is None or ord(ch) in cmap:
                return font
        return self.entries[-1][1]

    def width(self, text):
        return sum(self._font_for(ch).getlength(ch) for ch in text)

    def draw(self, d, cx, cy, text, fill, anchor="center"):
        total = self.width(text)
        if anchor == "center":
            x = cx - total / 2
        elif anchor == "left":
            x = cx
        else:
            x = cx - total
        for ch in text:
            font = self._font_for(ch)
            w = font.getlength(ch)
            d.text((x, cy), ch, font=font, fill=fill, anchor="lm")
            x += w
        return total


def _first_existing(candidates):
    for path, index in candidates:
        if os.path.exists(path):
            return (path, index)
    return (None, 0)


def _make_fonts():
    env_font = os.environ.get("AZOOKEY_CUSTARD_FONT")
    primary = (env_font, 0) if env_font else _first_existing(FONT_CANDIDATES)
    regular = _first_existing(FONT_REGULAR_CANDIDATES)
    if regular[0] is None:
        regular = primary
    if primary[0] is None:
        raise RuntimeError(
            "no suitable font found on this system; set AZOOKEY_CUSTARD_FONT "
            "to a TTF/TTC font that covers your key labels")
    fallbacks = [f for f in FALLBACK_FONTS if os.path.exists(f[0])]
    return {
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


_main_cache = {}


_SYSTEM_IMAGE_GLYPHS = {"delete.left": "⌫", "xmark": "✕"}


def _label_of(key_obj):
    label = (key_obj.get("design", {}) or {}).get("label", {}) or {}
    t = label.get("type")
    if t == "text":
        return label.get("text", ""), None
    if t == "main_and_sub":
        return label.get("main", ""), label.get("sub")
    if t == "main_and_directions":
        return label.get("main", ""), None
    if t == "system_image":
        return _SYSTEM_IMAGE_GLYPHS.get(label.get("system_image", ""),
                                        label.get("system_image", "")), None
    return "", None


def _directions_of(key_obj):
    label = (key_obj.get("design", {}) or {}).get("label", {}) or {}
    if label.get("type") == "main_and_directions":
        return dict(label.get("directions", {}) or {})
    return {}


def _input_texts(actions):
    return [a["text"] for a in actions or []
            if a.get("type") == "input" and a.get("text")]


def _system_label(sys_type, lang):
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


def render_tab_image(custard, fonts):
    """Render one Custard tab dict to a PIL Image."""
    ident = custard["identifier"]
    lang = "en" if "_en" in ident else "jp"
    display = custard.get("metadata", {}).get("display_name", ident)
    iface = custard["interface"]
    layout = iface["key_layout"]
    cols = layout["row_count"]     # horizontal cells
    rows = layout["column_count"]  # vertical cells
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

    fonts["title"].draw(d, S(PAD), S(TITLE_H / 2), display, TEXT_TITLE, anchor="left")
    fonts["id"].draw(d, S(BASE_W - PAD), S(TITLE_H / 2), ident, TEXT_ID, anchor="right")
    note = "小さい文字: フリック割り当て（置かれた位置＝フリック方向）／長押し割り当て"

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
            main = _system_label(k["key"].get("type", ""), lang)
            sub, flicks, longpress = None, {}, []
            font = fonts["sys"]
        else:
            key_obj = k.get("key", {})
            color = key_obj.get("design", {}).get("color", "normal")
            fill = KEY_SPECIAL if color == "special" else KEY_NORMAL
            main, sub = _label_of(key_obj)
            flicks = {}
            for v in key_obj.get("variations", []) or []:
                if v.get("type") == "flick_variation":
                    t, _ = _label_of(v.get("key", {}))
                    if t:
                        flicks[v["direction"]] = t
            flicks.update(_directions_of(key_obj))
            longpress = _input_texts((key_obj.get("longpress_actions") or {}).get("start"))
            font = fonts["main"]
            size = 34
            while size > 12 and font.width(main) > S(kw - 10):
                size -= 2
                if size not in _main_cache:
                    _main_cache[size] = FontSet(fonts["primary"], fonts["fallbacks"], size)
                font = _main_cache[size]

        d.rounded_rectangle([rect[0], rect[1] + S(2), rect[2], rect[3] + S(2)],
                            radius=S(9), fill=KEY_SHADOW)
        d.rounded_rectangle(rect, radius=S(9), fill=fill)
        if main:
            font.draw(d, S(cx), S(cy), main, TEXT_MAIN, anchor="center")

        subfont = fonts["sub"]
        shown = {main}
        if sub:
            shown.add(sub)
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
        if sub and sub not in shown:
            subfont.draw(d, S(x1 - 6), S(y0 + 13), sub, TEXT_SUB, anchor="right")
            shown.add(sub)
        lp = "".join(longpress)
        if lp and lp not in shown:
            fonts["lp"].draw(d, S(x0 + 6), S(y0 + 12), lp, TEXT_SUB, anchor="left")

    fonts["foot"].draw(d, S(PAD), S(TITLE_H + board_h + FOOT_H / 2), note,
                       TEXT_SUB, anchor="left")
    return img.resize((BASE_W, total_h), Image.LANCZOS)


def render_png_bytes(custard):
    """Render one Custard tab dict to PNG bytes."""
    import io

    fonts = _make_fonts()
    img = render_tab_image(custard, fonts)
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    return buf.getvalue()
