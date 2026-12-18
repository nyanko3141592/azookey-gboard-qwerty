#!/usr/bin/env python3
# flick_qwerty structural validation for azooKey Gboard-style QWERTY custard JSONs.
import json, os, sys
base = os.path.dirname(os.path.abspath(__file__)) + "/"
results = []
def check(name, ok, detail=""):
    results.append((name, ok))
    print(("PASS" if ok else "FAIL"), name, detail)

EN_SYM = {'a':'@','b':';','c':'"','d':'$','e':'÷','f':'%','g':'^','h':'&','i':'>','j':'*','k':'(','l':')','m':'¿','n':'¡','o':'[','p':']','q':'+','r':'=','s':'#','t':'/','u':'<','v':':','w':'×','x':"'",'y':'_','z':'-'}
JP_SYM = dict(EN_SYM)
JP_SYM.update({'d':'¥','g':'〜','h':'・','k':'（','l':'）','c':'「','v':'」','b':'；','n':'！','m':'？'})
SYMS = {"flick_qwerty_jp": JP_SYM, "flick_qwerty_en": EN_SYM}

combined = json.load(open(base+"flick-qwerty.json"))
jp = json.load(open(base+"flick-qwerty-jp.json"))
en = json.load(open(base+"flick-qwerty-en.json"))
flick_tabs = {i: json.load(open(base+f)) for i, f in {
    "flick_qwerty_jp_sym1": "flick-qwerty-jp-sym1.json",
    "flick_qwerty_jp_sym2": "flick-qwerty-jp-sym2.json",
    "flick_qwerty_en_sym1": "flick-qwerty-en-sym1.json",
    "flick_qwerty_en_sym2": "flick-qwerty-en-sym2.json",
}.items()}
check("a_json_valid", True, "all 7 flick_qwerty files parsed")
check("combined_is_list6", isinstance(combined, list) and len(combined)==6, "tabs=%s" % [t["identifier"] for t in combined])
tabs = {t["identifier"]: t for t in combined}
main_tabs = {i: tabs[i] for i in ("flick_qwerty_jp", "flick_qwerty_en") if i in tabs}
exp = {"flick_qwerty_jp": ("Flick QWERTY JP","ja_JP","roman2kana"), "flick_qwerty_en": ("Flick QWERTY EN","en_US","direct")}
ok, det = True, []
for ident,(dn,lang,style) in exp.items():
    t = tabs.get(ident)
    if not t: ok=False; det.append(ident+" missing"); continue
    got = (t["metadata"]["display_name"], t["language"], t["input_style"])
    if got != (dn,lang,style): ok=False; det.append("%s got=%s" % (ident,got))
check("b_tab_fields", ok, "; ".join(det) or "all match")
check("combined_matches_individual", tabs == dict({"flick_qwerty_jp": jp, "flick_qwerty_en": en}, **flick_tabs))
check("layout_20x5", all(t["interface"]["key_layout"]=={"type":"grid_fit","row_count":20,"column_count":5} for t in main_tabs.values()), str([t["interface"]["key_layout"] for t in main_tabs.values()]))
check("key_style_tenkey", all(t["interface"]["key_style"]=="tenkey_style" for t in combined))
check("e_custard_version", all(t["metadata"]["custard_version"]=="1.0" for t in combined))

def keys_by_row(t, y):
    return sorted([k for k in t["interface"]["keys"] if k["specifier"]["y"]==y], key=lambda k: k["specifier"]["x"])
def press(k):
    if k["key_type"]!="custom": return None
    a = k["key"]["press_actions"]
    return a[0].get("text") if len(a)==1 and a[0].get("type")=="input" else None
def flicks(k):
    return {v["direction"]: v["key"]["press_actions"][0].get("text") for v in k["key"].get("variations",[]) if v["type"]=="flick_variation"}

for ident, t in main_tabs.items():
    keys = t["interface"]["keys"]
    rects = [(k["specifier"]["x"],k["specifier"]["y"],k["specifier"]["width"],k["specifier"]["height"]) for k in keys]
    ok, det = True, ""
    for i,(x,y,w,h) in enumerate(rects):
        if x<0 or y<0 or x+w>20 or y+h>5: ok=False; det="out of bounds %s" % ((x,y,w,h),); break
        for (x2,y2,w2,h2) in rects[i+1:]:
            if x < x2+w2 and x2 < x+w and y < y2+h2 and y2 < y+h: ok=False; det="overlap %s vs %s" % ((x,y,w,h),(x2,y2,w2,h2)); break
    check("c_geometry_"+ident, ok, det or "%d keys no overlap, within 20x5" % len(rects))
    # number row y=0: tap-only digits 1..0
    row0 = keys_by_row(t, 0)
    got = [press(k) for k in row0]
    check("number_row_"+ident, got==list("1234567890") and all(not k["key"].get("variations") for k in row0), "digits=%s" % got)
    # letter flick symbols
    sym = SYMS[ident]; ok, det = True, ""
    letters = {}
    for k in keys:
        p = press(k)
        if p and len(p)==1 and p in "abcdefghijklmnopqrstuvwxyz": letters[p]=k
    if len(letters)!=26: ok=False; det="letters=%d" % len(letters)
    for ch, want in sym.items():
        k = letters.get(ch)
        if not k: ok=False; det+=" %s missing" % ch; continue
        f = flicks(k)
        if f.get("top")!=want or f.get("bottom")!=want: ok=False; det+=" %s flick=%s want=%s" % (ch,f,want)
        lp = [a.get("text") for a in k["key"].get("longpress_actions",{}).get("start",[]) if a.get("type")=="input"]
        if lp!=[want]: ok=False; det+=" %s longpress=%s" % (ch,lp)
        lbl = k["key"]["design"]["label"]
        if lbl.get("main")!=ch.upper() or lbl.get("sub")!=want: ok=False; det+=" %s label=%s" % (ch,lbl)
    check("letter_flick_symbols_"+ident, ok, det or "26 letters match SPEC map")
    # ?123 key revived: move_tab custom -> own sym1 (never the system numbersymbols tab)
    mt = [k["key"]["press_actions"][0].get("identifier") for k in keys if k["key_type"]=="custom" and k["key"]["press_actions"][0].get("type")=="move_tab"]
    want_sym1 = "flick_qwerty_jp_sym1" if ident.endswith("_jp") else "flick_qwerty_en_sym1"
    check("has_123_flick_"+ident, want_sym1 in mt and "flick_numbersymbols" not in mt and "qwerty_numbers1" not in mt, "move_tabs=%s" % mt)
    bot_spec = sorted((k["specifier"]["x"], k["specifier"]["width"]) for k in keys_by_row(t, 4))
    want_bot = [(0,2),(2,3),(5,3),(8,4),(12,1),(13,1),(14,2),(16,4)] if ident.endswith("_jp") else [(0,3),(3,2),(5,2),(7,5),(12,2),(14,3),(17,3)]
    check("bottom_row_layout_"+ident, bot_spec==want_bot, "got=%s" % bot_spec)

# JP extras: choon key (y=3) + kutoten key (y=4)
choon = [k for k in jp["interface"]["keys"] if press(k)=="ー"]
ok = len(choon)==1 and choon[0]["specifier"]["y"]==2 and choon[0]["specifier"]["x"]==18 and flicks(choon[0])=={"left":"、","top":"。","right":"！","bottom":"？"}
check("jp_choon_key", ok, "count=%d" % len(choon))
# flick_qwerty JP base rows follow Gboard JP: A row starts at x=0, Z row shift/delete are w3
arow = sorted((k["specifier"]["x"], k["specifier"]["width"]) for k in keys_by_row(jp, 2))
check("jp_flick_arow_layout", arow==[(0,2),(2,2),(4,2),(6,2),(8,2),(10,2),(12,2),(14,2),(16,2),(18,2)], "got=%s" % arow)
zrow = sorted((k["specifier"]["x"], k["specifier"]["width"]) for k in keys_by_row(jp, 3))
check("jp_flick_zrow_layout", zrow==[(0,3),(3,2),(5,2),(7,2),(9,2),(11,2),(13,2),(15,2),(17,3)], "got=%s" % zrow)
cursors = sorted(a.get("count") for k in jp["interface"]["keys"] for a in k["key"].get("press_actions", []) if a.get("type")=="move_cursor") if True else []
check("jp_flick_cursor_keys", cursors==[-1, 1], "counts=%s" % cursors)
kuto = [k for k in jp["interface"]["keys"] if press(k)=="、"]
ok = len(kuto)==1 and kuto[0]["specifier"]["y"]==4 and flicks(kuto[0])=={"left":"。","top":"？","right":"！","bottom":"…"}
check("jp_kutoten_key", ok, "count=%d" % len(kuto))
# EN extras: comma + period in bottom row
bot = [press(k) for k in keys_by_row(en, 4)]
check("en_comma_period", "," in bot and "." in bot, "bottom=%s" % bot)
# ---- Gboard faithful copy version ----
COPY_SYM = {'a':'@','s':'#','d':'$','f':'%','g':'&','h':'-','j':'+','k':'(','l':')','z':'*','x':'"','c':"'",'v':':','b':';','n':'!','m':'?'}
cc = json.load(open(base+"gboard-copy.json"))
cjp = json.load(open(base+"gboard-copy-jp.json"))
cen = json.load(open(base+"gboard-copy-en.json"))
ctabs = {t["identifier"]: t for t in cc if t["identifier"] in ("gboard_copy_jp", "gboard_copy_en")}
check("copy_combined_matches", ctabs == {"gboard_copy_jp": cjp, "gboard_copy_en": cen})
cexp = {"gboard_copy_jp": ("Gboard Copy JP","ja_JP","roman2kana"), "gboard_copy_en": ("Gboard Copy EN","en_US","direct")}
ok, det = True, []
for ident,(dn,lang,style) in cexp.items():
    t = ctabs.get(ident)
    if not t: ok=False; det.append(ident+" missing"); continue
    got = (t["metadata"]["display_name"], t["language"], t["input_style"])
    if got != (dn,lang,style): ok=False; det.append("%s got=%s" % (ident,got))
check("copy_tab_fields", ok, "; ".join(det) or "all match")
check("copy_layout_20x4", all(t["interface"]["key_layout"]=={"type":"grid_fit","row_count":20,"column_count":4} for t in cc))
check("copy_custard_version", all(t["metadata"]["custard_version"]=="1.0" for t in cc))
digits = dict(zip("qwertyuiop","1234567890"))
for ident, t in ctabs.items():
    keys = t["interface"]["keys"]
    rects = [(k["specifier"]["x"],k["specifier"]["y"],k["specifier"]["width"],k["specifier"]["height"]) for k in keys]
    ok, det = True, ""
    for i,(x,y,w,h) in enumerate(rects):
        if x<0 or y<0 or x+w>20 or y+h>4: ok=False; det="out of bounds %s" % ((x,y,w,h),); break
        for (x2,y2,w2,h2) in rects[i+1:]:
            if x < x2+w2 and x2 < x+w and y < y2+h2 and y2 < y+h: ok=False; det="overlap %s vs %s" % ((x,y,w,h),(x2,y2,w2,h2)); break
    check("copy_geometry_"+ident, ok, det or "%d keys no overlap, within 20x4" % len(rects))
    ok, det = True, ""
    for k in keys_by_row(t, 0):
        p = press(k); want = digits.get(p)
        f = flicks(k)
        lp = [a.get("text") for a in k["key"].get("longpress_actions",{}).get("start",[]) if a.get("type")=="input"]
        if not want or f.get("top")!=want or f.get("bottom")!=want or lp!=[want]: ok=False; det+=" %s flick=%s lp=%s want=%s" % (p,f,lp,want)
    check("copy_toprow_digits_"+ident, ok, det or "Q-P flick/longpress = 1-0")
    ok, det = True, ""
    letters = {}
    for k in keys:
        p = press(k)
        if p and len(p)==1 and p in "abcdefghijklmnopqrstuvwxyz": letters[p]=k
    for ch, want in COPY_SYM.items():
        k = letters.get(ch)
        if not k: ok=False; det+=" %s missing" % ch; continue
        f = flicks(k)
        lp = [a.get("text") for a in k["key"].get("longpress_actions",{}).get("start",[]) if a.get("type")=="input"]
        if f.get("top")!=want or f.get("bottom")!=want or lp!=[want]: ok=False; det+=" %s flick=%s lp=%s want=%s" % (ch,f,lp,want)
    check("copy_letter_symbols_"+ident, ok, det or "A-L/Z-M symbols match copy map")
    mt = [k["key"]["press_actions"][0].get("identifier") for k in keys if k["key_type"]=="custom" and k["key"]["press_actions"][0].get("type")=="move_tab"]
    want_sym1 = "gboard_copy_jp_sym1" if ident.endswith("_jp") else "gboard_copy_en_sym1"
    check("copy_has_123_"+ident, want_sym1 in mt and "flick_numbersymbols" not in mt, "move_tabs=%s" % mt)
choon = [k for k in cjp["interface"]["keys"] if press(k)=="ー" and k["specifier"]["y"]==1 and k["specifier"]["x"]==18]
ok = len(choon)==1 and flicks(choon[0])=={"top":"-","bottom":"-"} and [a.get("text") for a in choon[0]["key"].get("longpress_actions",{}).get("start",[])]==["-"]
check("copy_jp_choon_trailing", ok, "count=%d flicks=%s" % (len(choon), flicks(choon[0]) if choon else None))
# copy JP bottom row = real Gboard JP order: ?123 / combined emoji-punct / EN / space / 。 / cursor / cursor / enter
bot_spec = sorted((k["specifier"]["x"], k["specifier"]["width"]) for k in keys_by_row(cjp, 3))
check("copy_jp_bottom_layout", bot_spec==[(0,3),(3,2),(5,2),(7,4),(11,2),(13,2),(15,2),(17,3)], "got=%s" % bot_spec)
ccur = sorted(a.get("count") for k in cjp["interface"]["keys"] for a in k["key"].get("press_actions", []) if a.get("type")=="move_cursor")
check("copy_jp_cursor_keys", ccur==[-1, 1], "counts=%s" % ccur)
comb = [k for k in keys_by_row(cjp, 3) if press(k)=="、"]
lp = comb[0]["key"].get("longpress_actions",{}).get("start",[]) if comb else []
check("copy_jp_combined_emoji_punct", len(comb)==1 and len(lp)==1 and lp[0].get("type")=="move_tab" and lp[0].get("identifier")=="emoji_tab", "lp=%s" % lp)
bot_jp = [press(k) for k in keys_by_row(cjp, 3)]
check("copy_jp_bottom_punct", "、" in bot_jp and "。" in bot_jp, "bottom=%s" % bot_jp)
bot_en = [press(k) for k in keys_by_row(cen, 3)]
check("copy_en_bottom_punct", "," in bot_en and "." in bot_en, "bottom=%s" % bot_en)

# ---- Gboard copy: dedicated symbol tabs (sym1/sym2 per language) ----
SYM_FILES = {
    "gboard_copy_jp_sym1": "gboard-copy-jp-sym1.json",
    "gboard_copy_jp_sym2": "gboard-copy-jp-sym2.json",
    "gboard_copy_en_sym1": "gboard-copy-en-sym1.json",
    "gboard_copy_en_sym2": "gboard-copy-en-sym2.json",
}
sym_tabs = {}
for ident, fn in SYM_FILES.items():
    sym_tabs[ident] = json.load(open(base+fn))
check("sym_combined_is_6", len(cc)==6 and set(ctabs) | set(sym_tabs) == {t["identifier"] for t in cc}, "combined tabs=%s" % [t["identifier"] for t in cc])
check("sym_combined_matches", all(next(t for t in cc if t["identifier"]==i)==st for i, st in sym_tabs.items()))
check("sym_fields", all(t["language"]=="none" and t["input_style"]=="direct" and t["metadata"]["custard_version"]=="1.0" and t["interface"]["key_layout"]=={"type":"grid_fit","row_count":20,"column_count":4} and t["interface"]["key_style"]=="tenkey_style" for t in sym_tabs.values()))
def move_targets(t):
    out = {}
    for k in t["interface"]["keys"]:
        if k["key_type"]=="custom":
            a = k["key"]["press_actions"]
            if len(a)==1 and a[0].get("type")=="move_tab":
                out[k["key"]["design"]["label"].get("text")] = a[0].get("identifier")
    return out
SYM1_ROW1_EN = ["@","#","$","%","&","-","+","(",")","_"]
SYM1_ROW1_JP = ["@","#","¥","%","&","-","+","(",")","_"]
SYM1_ROW2 = ["*","\"","'",":",";","!","?"]
SYM2_ROW0 = ["~","`","|","•","√","π","÷","×","¶","∆"]
SYM2_ROW1 = ["£","¢","€","¥","^","°","=","{","}","\\"]
SYM2_ROW2 = ["%","©","®","™","✓","[","]"]
for ident, t in sym_tabs.items():
    kind = "jp" if "_jp_" in ident else "en"
    page = 1 if ident.endswith("sym1") else 2
    keys = t["interface"]["keys"]
    rects = [(k["specifier"]["x"],k["specifier"]["y"],k["specifier"]["width"],k["specifier"]["height"]) for k in keys]
    ok, det = True, ""
    for i,(x,y,w,h) in enumerate(rects):
        if x<0 or y<0 or x+w>20 or y+h>4: ok=False; det="out of bounds %s" % ((x,y,w,h),); break
        for (x2,y2,w2,h2) in rects[i+1:]:
            if x < x2+w2 and x2 < x+w and y < y2+h2 and y2 < y+h: ok=False; det="overlap %s vs %s" % ((x,y,w,h),(x2,y2,w2,h2)); break
    check("sym_geometry_"+ident, ok, det or "%d keys no overlap, within 20x4" % len(rects))
    mt = move_targets(t)
    want_page = ("gboard_copy_%s_sym2" % kind) if page==1 else ("gboard_copy_%s_sym1" % kind)
    want_label = "=\\<" if page==1 else "?123"
    check("sym_page_switch_"+ident, mt.get(want_label)==want_page, "moves=%s" % mt)
    check("sym_abc_return_"+ident, mt.get("ABC")=="gboard_copy_%s" % kind, "ABC->%s" % mt.get("ABC"))
    has_del = any(k["key_type"]=="custom" and k["key"]["press_actions"] and k["key"]["press_actions"][0].get("type")=="delete" for k in keys)
    has_enter = any(k["key_type"]=="system" and k["key"].get("type")=="enter" for k in keys)
    has_space = any(k["key_type"]=="system" and k["key"].get("type")=="next_candidate" for k in keys)
    check("sym_common_keys_"+ident, has_del and has_enter and has_space, "delete=%s enter=%s space=%s" % (has_del, has_enter, has_space))
    bot = [press(k) for k in keys_by_row(t, 3)]
    want_punct = ("、" in bot and "。" in bot) if kind=="jp" else ("," in bot and "." in bot)
    check("sym_bottom_punct_"+ident, want_punct, "bottom=%s" % bot)
    if page==1:
        got0 = [press(k) for k in keys_by_row(t, 0)]
        check("sym1_digits_"+ident, got0==list("1234567890"), "row0=%s" % got0)
        got1 = [press(k) for k in keys_by_row(t, 1)]
        check("sym1_row1_"+ident, got1==(SYM1_ROW1_JP if kind=="jp" else SYM1_ROW1_EN), "row1=%s" % got1)
        got2 = [press(k) for k in keys_by_row(t, 2) if press(k)]
        check("sym1_row2_"+ident, got2==SYM1_ROW2, "row2=%s" % got2)
    else:
        got0 = [press(k) for k in keys_by_row(t, 0)]
        check("sym2_row0_"+ident, got0==SYM2_ROW0, "row0=%s" % got0)
        got1 = [press(k) for k in keys_by_row(t, 1)]
        check("sym2_row1_"+ident, got1==SYM2_ROW1, "row1=%s" % got1)
        got2 = [press(k) for k in keys_by_row(t, 2) if press(k)]
        check("sym2_row2_"+ident, got2==SYM2_ROW2, "row2=%s" % got2)
        lb = [k for k in keys if press(k)=="["][0]; rb = [k for k in keys if press(k)=="]"][0]
        check("sym2_angle_flicks_"+ident, flicks(lb).get("top")=="<" and flicks(rb).get("top")==">", "lb=%s rb=%s" % (flicks(lb), flicks(rb)))
# ---- flick_qwerty: dedicated symbol tabs (sym1/sym2 per language, cloned from copy) ----
FLICK_SYM_EXP = {
    "flick_qwerty_jp_sym1": "Flick QWERTY JP 記号1",
    "flick_qwerty_jp_sym2": "Flick QWERTY JP 記号2",
    "flick_qwerty_en_sym1": "Flick QWERTY EN Sym1",
    "flick_qwerty_en_sym2": "Flick QWERTY EN Sym2",
}
check("flicksym_fields", all(t["language"]=="none" and t["input_style"]=="direct" and t["metadata"]["custard_version"]=="1.0" and t["metadata"]["display_name"]==FLICK_SYM_EXP[i] and t["interface"]["key_layout"]=={"type":"grid_fit","row_count":20,"column_count":4} and t["interface"]["key_style"]=="tenkey_style" for i, t in flick_tabs.items()))
for ident, t in flick_tabs.items():
    kind = "jp" if "_jp_" in ident else "en"
    page = 1 if ident.endswith("sym1") else 2
    keys = t["interface"]["keys"]
    rects = [(k["specifier"]["x"],k["specifier"]["y"],k["specifier"]["width"],k["specifier"]["height"]) for k in keys]
    ok, det = True, ""
    for i,(x,y,w,h) in enumerate(rects):
        if x<0 or y<0 or x+w>20 or y+h>4: ok=False; det="out of bounds %s" % ((x,y,w,h),); break
        for (x2,y2,w2,h2) in rects[i+1:]:
            if x < x2+w2 and x2 < x+w and y < y2+h2 and y2 < y+h: ok=False; det="overlap %s vs %s" % ((x,y,w,h),(x2,y2,w2,h2)); break
    check("flicksym_geometry_"+ident, ok, det or "%d keys no overlap, within 20x4" % len(rects))
    mt = move_targets(t)
    want_page = ("flick_qwerty_%s_sym2" % kind) if page==1 else ("flick_qwerty_%s_sym1" % kind)
    want_label = "=\\<" if page==1 else "?123"
    check("flicksym_page_switch_"+ident, mt.get(want_label)==want_page, "moves=%s" % mt)
    check("flicksym_abc_return_"+ident, mt.get("ABC")=="flick_qwerty_%s" % kind, "ABC->%s" % mt.get("ABC"))
    has_del = any(k["key_type"]=="custom" and k["key"]["press_actions"] and k["key"]["press_actions"][0].get("type")=="delete" for k in keys)
    has_enter = any(k["key_type"]=="system" and k["key"].get("type")=="enter" for k in keys)
    has_space = any(k["key_type"]=="system" and k["key"].get("type")=="next_candidate" for k in keys)
    check("flicksym_common_keys_"+ident, has_del and has_enter and has_space, "delete=%s enter=%s space=%s" % (has_del, has_enter, has_space))
    bot = [press(k) for k in keys_by_row(t, 3)]
    want_punct = ("、" in bot and "。" in bot) if kind=="jp" else ("," in bot and "." in bot)
    check("flicksym_bottom_punct_"+ident, want_punct, "bottom=%s" % bot)
    if page==1:
        got0 = [press(k) for k in keys_by_row(t, 0)]
        check("flicksym1_digits_"+ident, got0==list("1234567890"), "row0=%s" % got0)
        got1 = [press(k) for k in keys_by_row(t, 1)]
        check("flicksym1_row1_"+ident, got1==(SYM1_ROW1_JP if kind=="jp" else SYM1_ROW1_EN), "row1=%s" % got1)
        got2 = [press(k) for k in keys_by_row(t, 2) if press(k)]
        check("flicksym1_row2_"+ident, got2==SYM1_ROW2, "row2=%s" % got2)
    else:
        got0 = [press(k) for k in keys_by_row(t, 0)]
        check("flicksym2_row0_"+ident, got0==SYM2_ROW0, "row0=%s" % got0)
        got1 = [press(k) for k in keys_by_row(t, 1)]
        check("flicksym2_row1_"+ident, got1==SYM2_ROW1, "row1=%s" % got1)
        got2 = [press(k) for k in keys_by_row(t, 2) if press(k)]
        check("flicksym2_row2_"+ident, got2==SYM2_ROW2, "row2=%s" % got2)
        lb = [k for k in keys if press(k)=="["][0]; rb = [k for k in keys if press(k)=="]"][0]
        check("flicksym2_angle_flicks_"+ident, flicks(lb).get("top")=="<" and flicks(rb).get("top")==">", "lb=%s rb=%s" % (flicks(lb), flicks(rb)))
for ident, t in flick_tabs.items():
    print(ident, "keys=", len(t["interface"]["keys"]))
for ident, t in sym_tabs.items():
    print(ident, "keys=", len(t["interface"]["keys"]))
for ident, t in tabs.items():
    print(ident, "keys=", len(t["interface"]["keys"]))
for ident, t in ctabs.items():
    print(ident, "keys=", len(t["interface"]["keys"]))
fails = [r for r in results if not r[1]]
print("SUMMARY:", "ALL PASS" if not fails else "%d FAIL" % len(fails))
sys.exit(1 if fails else 0)
