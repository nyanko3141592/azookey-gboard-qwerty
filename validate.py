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

combined = json.load(open(base+"flick-qwerty/flick-qwerty.json"))
jp = json.load(open(base+"flick-qwerty/flick-qwerty-jp.json"))
en = json.load(open(base+"flick-qwerty/flick-qwerty-en.json"))
flick_tabs = {i: json.load(open(base+f)) for i, f in {
    "flick_qwerty_jp_sym1": "flick-qwerty/flick-qwerty-jp-sym1.json",
    "flick_qwerty_jp_sym2": "flick-qwerty/flick-qwerty-jp-sym2.json",
    "flick_qwerty_en_sym1": "flick-qwerty/flick-qwerty-en-sym1.json",
    "flick_qwerty_en_sym2": "flick-qwerty/flick-qwerty-en-sym2.json",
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
        if lbl.get("type")!="main_and_directions" or lbl.get("main")!=ch.upper() or lbl.get("directions",{}).get("top")!=want or lbl.get("directions",{}).get("bottom")!=want: ok=False; det+=" %s label=%s" % (ch,lbl)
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
cc = json.load(open(base+"gboard-copy/gboard-copy.json"))
cjp = json.load(open(base+"gboard-copy/gboard-copy-jp.json"))
cen = json.load(open(base+"gboard-copy/gboard-copy-en.json"))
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
    "gboard_copy_jp_sym1": "gboard-copy/gboard-copy-jp-sym1.json",
    "gboard_copy_jp_sym2": "gboard-copy/gboard-copy-jp-sym2.json",
    "gboard_copy_en_sym1": "gboard-copy/gboard-copy-en-sym1.json",
    "gboard_copy_en_sym2": "gboard-copy/gboard-copy-en-sym2.json",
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

# ---- iPad version: mains + symbol tabs (grid 30x5) ----
icomb = json.load(open(base+"ipad/flick-qwerty-ipad.json"))
i_jp = json.load(open(base+"ipad/flick-qwerty-ipad-jp.json"))
i_en = json.load(open(base+"ipad/flick-qwerty-ipad-en.json"))
i_sym_tabs = {}
for _i, _f in {"flick_qwerty_ipad_jp_sym1": "ipad/flick-qwerty-ipad-jp-sym1.json",
               "flick_qwerty_ipad_jp_sym2": "ipad/flick-qwerty-ipad-jp-sym2.json",
               "flick_qwerty_ipad_en_sym1": "ipad/flick-qwerty-ipad-en-sym1.json",
               "flick_qwerty_ipad_en_sym2": "ipad/flick-qwerty-ipad-en-sym2.json"}.items():
    i_sym_tabs[_i] = json.load(open(base+_f))
itabs = {t["identifier"]: t for t in icomb}
check("ipad_combined_is_list6", isinstance(icomb, list) and len(icomb)==6 and set(itabs)=={"flick_qwerty_ipad_jp","flick_qwerty_ipad_en"} | set(i_sym_tabs), "tabs=%s" % [t["identifier"] for t in icomb])
check("ipad_combined_matches_individual", itabs == dict({"flick_qwerty_ipad_jp": i_jp, "flick_qwerty_ipad_en": i_en}, **i_sym_tabs))
imains = {"flick_qwerty_ipad_jp": i_jp, "flick_qwerty_ipad_en": i_en}
iexp = {"flick_qwerty_ipad_jp": ("Flick QWERTY iPad JP","ja_JP","roman2kana"), "flick_qwerty_ipad_en": ("Flick QWERTY iPad EN","en_US","direct")}
ok, det = True, []
for ident,(dn,lang,style) in iexp.items():
    t = itabs.get(ident)
    if not t: ok=False; det.append(ident+" missing"); continue
    got = (t["metadata"]["display_name"], t["language"], t["input_style"])
    if got != (dn,lang,style): ok=False; det.append("%s got=%s" % (ident,got))
check("ipad_tab_fields", ok, "; ".join(det) or "all match")
check("ipad_layout_30x5", all(t["interface"]["key_layout"]=={"type":"grid_fit","row_count":30,"column_count":5} for t in itabs.values()))
check("ipad_key_style_tenkey", all(t["interface"]["key_style"]=="tenkey_style" for t in itabs.values()))
check("ipad_custard_version", all(t["metadata"]["custard_version"]=="1.0" for t in itabs.values()))
IPAD_SYMS = {"flick_qwerty_ipad_jp": JP_SYM, "flick_qwerty_ipad_en": EN_SYM}
def var_actions(k):
    return {v["direction"]: v["key"]["press_actions"][0] for v in k["key"].get("variations",[]) if v["type"]=="flick_variation" and v["key"].get("press_actions")}
for ident, t in imains.items():
    kind = "jp" if ident.endswith("_jp") else "en"
    keys = t["interface"]["keys"]
    rects = [(k["specifier"]["x"],k["specifier"]["y"],k["specifier"]["width"],k["specifier"]["height"]) for k in keys]
    ok, det = True, ""
    for i,(x,y,w,h) in enumerate(rects):
        if x<0 or y<0 or x+w>30 or y+h>5: ok=False; det="out of bounds %s" % ((x,y,w,h),); break
        for (x2,y2,w2,h2) in rects[i+1:]:
            if x < x2+w2 and x2 < x+w and y < y2+h2 and y2 < y+h: ok=False; det="overlap %s vs %s" % ((x,y,w,h),(x2,y2,w2,h2)); break
    check("ipad_geometry_"+ident, ok, det or "%d keys no overlap, within 30x5" % len(rects))
    # number row: digits tap-only in the side clusters (1-5 left, 6-0
    # right); centre x=10..20 is symmetric on both tabs (user,
    # 2026-12-18 22:24 / 22:25): pair key (w3, x=10) / symbol key
    # (w4, x=13) / pair key (w3, x=17). Pair tap = [input both
    # brackets, move_cursor -1] so the cursor lands inside the pair;
    # flicks are opening-only (left) / closing-only (right).
    row0 = keys_by_row(t, 0)
    dpos = {press(k): (k["specifier"]["x"], k["specifier"]["width"]) for k in row0 if press(k) and press(k) in "1234567890"}
    check("ipad_digits_"+ident, dpos=={d: ((int(d)-1)*2, 2) if d in "12345" else ((20+(int(d)-6)*2) if d!="0" else 28, 2) for d in "1234567890"} and all(not k["key"].get("variations") for k in row0 if press(k) and press(k) in "1234567890"), "dpos=%s" % dpos)
    pairs = [k for k in row0 if not (press(k) and press(k) in "1234567890")]
    def pair_ok(k, pair_text, open_t, close_t, x, w):
        want_actions = [{"type":"input","text":pair_text},{"type":"move_cursor","count":-1}]
        return k["key"].get("press_actions")==want_actions and flicks(k)=={"left":open_t,"right":close_t} and (k["specifier"]["x"],k["specifier"]["width"])==(x,w)
    if kind=="jp":
        want_lr = [("「」","「","」",10,3), ("（）","（","）",17,3)]
        sym_tap, sym_flicks = "〜", {"left":"「","top":"…","right":"」","bottom":"～"}
    else:
        want_lr = [("[]","[","]",10,3), ("()","(",")",17,3)]
        sym_tap, sym_flicks = "~", {"left":"`","top":"^","right":"|","bottom":"\\"}
    pok = len(pairs)==3 and pair_ok(pairs[0], *want_lr[0]) and press(pairs[1])==sym_tap and flicks(pairs[1])==sym_flicks and (pairs[1]["specifier"]["x"],pairs[1]["specifier"]["width"])==(13,4) and pair_ok(pairs[2], *want_lr[1])
    check("ipad_pair_keys_"+ident, pok, "pairs=%s" % [(press(k), k["key"].get("press_actions"), k["specifier"]) for k in pairs])
    # letter flick symbols: same maps as flick_qwerty (JP has no Q key)
    sym = IPAD_SYMS[ident]; ok, det = True, ""
    letters = {}
    for k in keys:
        p = press(k)
        if p and len(p)==1 and p in "abcdefghijklmnopqrstuvwxyz": letters[p]=k
    want_letters = set("abcdefghijklmnopqrstuvwxyz") - ({"q"} if kind=="jp" else set())
    if set(letters)!=want_letters: ok=False; det="letters=%s" % "".join(sorted(letters))
    for ch in want_letters:
        k = letters.get(ch)
        if not k: continue
        want = sym[ch]; f = flicks(k)
        if f.get("top")!=want or f.get("bottom")!=want: ok=False; det+=" %s flick=%s want=%s" % (ch,f,want)
        lp = [a.get("text") for a in k["key"].get("longpress_actions",{}).get("start",[]) if a.get("type")=="input"]
        if lp!=[want]: ok=False; det+=" %s longpress=%s" % (ch,lp)
    check("ipad_letter_flick_symbols_"+ident, ok, det or "letters match flick_qwerty map (JP: Q merged into W)")
    # letter widths: no wide (1.5-key) keys remain -- every letter is
    # w2 except the JP W (w4, Q merged into W)
    widths = {p: [k for k in keys if press(k)==p][0]["specifier"]["width"] for p in "abcdefghijklmnopqrstuvwxyz" if any(press(k)==p for k in keys)}
    check("ipad_letter_widths_"+ident, all(w==(4 if (kind=="jp" and p=="w") else 2) for p, w in widths.items()), "widths=%s" % widths)
    # design condition (user, 2026-12-18 21:30, amended 21:39, order
    # corrected 21:46, symbol column doubled 22:06): the middle third
    # x=10..20 holds NO alphabet keys EXCEPT the redundancy duplicates
    # of the innermost columns -- the opposite hand's column at x=10
    # and the own hand's column at x=18 (w2, assignment-identical
    # copies of the originals; identity is checked separately below),
    # with the two symbol keys between them at x=12 and x=15. Any
    # other alphabet key must lie completely inside a side cluster.
    DUPCENTER = {1: {10: "y", 18: "t"}, 2: {10: "h", 18: "g"}, 3: {10: "b", 18: "v"}}
    def _center_ok(k, p):
        s = k["specifier"]
        if s["x"]+s["width"]<=10 or s["x"]>=20: return True
        return DUPCENTER.get(s["y"], {}).get(s["x"]) == p and s["width"] == 2
    center_alpha = [(p, (k["specifier"]["x"], k["specifier"]["y"], k["specifier"]["width"])) for k in keys for p in [press(k)] if p and len(p)==1 and p in "abcdefghijklmnopqrstuvwxyz" and not _center_ok(k, p)]
    check("ipad_no_alphabet_in_center_third_"+ident, not center_alpha, "violations=%s" % center_alpha)
    # redundancy duplicates must be assignment-identical to the
    # originals in the side clusters (the whole key object: design /
    # press_actions / longpress_actions / variations)
    DUP_PAIRS = {1: [(10, "y", 20), (18, "t", 8)], 2: [(10, "h", 20), (18, "g", 8)], 3: [(10, "b", 20), (18, "v", 8)]}
    by_pos = {}
    for k in keys:
        s = k["specifier"]; by_pos[(s["y"], s["x"], press(k))] = k
    dupok, dupdet = True, ""
    for y, pairs in DUP_PAIRS.items():
        for dup_x, ch, orig_x in pairs:
            dup, orig = by_pos.get((y, dup_x, ch)), by_pos.get((y, orig_x, ch))
            if dup is None or orig is None: dupok=False; dupdet="missing %s row%d" % (ch, y); continue
            if dup["key"] != orig["key"]: dupok=False; dupdet="assignment differs %s row%d" % (ch, y)
    check("ipad_center_duplicates_match_"+ident, dupok, dupdet or "centre duplicates identical to originals")
    # centre symbol keys: TWO w3 symbol keys per letter row at x=12
    # and x=15 (BETWEEN the redundancy duplicate columns at x=10 and
    # x=18, no gaps), carrying high-frequency symbols (taps revised 2026-12-18 22:21); the check
    # below uses both SYMZONE entries of each row
    SYMZONE = {"jp": {1: [("！", {"left":"‼","top":"⁉","right":"？","bottom":"!"}), ("？", {"left":"！","top":"⁇","right":"⁈","bottom":"?"})],
                      2: [("：", {"left":"；","top":"…","right":"‥","bottom":":"}), ("・", {"left":"／","top":"＼","right":"｜","bottom":"："})],
                      3: [("〜", {"left":"～","top":"…","right":"‥","bottom":"ー"}), ("＆", {"left":"＊","top":"＃","right":"＠","bottom":"&"})]},
               "en": {1: [("!", {"left":"¡","top":"‼","right":"?","bottom":"⁉"}), ("?", {"left":"!","top":"⁇","right":"¿","bottom":"⁈"})],
                      2: [(":", {"left":";","top":"…","right":"·","bottom":"‥"}), (";", {"left":":","top":"·","right":"…","bottom":","})],
                      3: [("&", {"left":"@","top":"#","right":"*","bottom":"§"}), ("*", {"left":"×","top":"†","right":"·","bottom":"°"})]}}
    symzone = {}
    symok = True
    for y in (1, 2, 3):
        kk = sorted([k for k in keys_by_row(t, y) if 10 <= k["specifier"]["x"] and k["specifier"]["x"]+k["specifier"]["width"] <= 20 and k["key"]["design"].get("color")=="special"], key=lambda k: k["specifier"]["x"])
        want = SYMZONE[kind][y]
        got = [(k["specifier"]["x"], k["specifier"]["width"], press(k), flicks(k)) for k in kk]
        symzone[y] = got
        if len(kk) != 2:
            symok = False; continue
        for k0, (want_tap, want_flicks), want_x in zip(kk, want, (12, 15)):
            lp = [a.get("text") for a in k0["key"].get("longpress_actions",{}).get("start",[]) if a.get("type")=="input"]
            if k0["specifier"]["x"] != want_x or k0["specifier"]["width"] != 3 or press(k0) != want_tap or flicks(k0) != want_flicks or lp != [want_flicks["top"]]:
                symok = False
    check("ipad_symbol_zone_"+ident, symok, "symzone=%s" % symzone)
    # bottom row shape + thumb zones + custom spaces + ?123 target
    bot = keys_by_row(t, 4)
    bot_spec = [(k["specifier"]["x"], k["specifier"]["width"]) for k in bot]
    check("ipad_bottom_layout_"+ident, bot_spec==[(0,4),(4,4),(8,7),(15,7),(22,2),(24,2),(26,4)], "got=%s" % bot_spec)
    def span(k):
        s = k["specifier"]; return s["x"], s["x"]+s["width"]
    # left-side order is the user's explicit ordering (2026-12-19
    # 00:41 / 00:43 / 00:46): ?123 at the bottom-left, then the
    # language switch -- both fill the left thumb zone (x=0..8) --
    # then the space, split at x=15 (2026-12-19 01:07: the split
    # sits at the boundary between the two centre symbol keys
    # of the letter rows, x=12..15 and x=15..18, so both space
    # halves are w7); the
    # right thumb zone (x=22..30) fully holds 、/, , 。/. and
    # enter, so from the right edge the order reads enter /
    # 。/. / 、/, / space.
    zones_ok = all(span(k)[0]>=0 and span(k)[1]<=8 for k in (bot[0], bot[1])) and span(bot[2])==(8,15) and span(bot[3])==(15,22) and all(span(k)[0]>=22 and span(k)[1]<=30 for k in (bot[4], bot[5], bot[6]))
    check("ipad_thumb_zones_"+ident, zones_ok, "spans=%s" % [span(k) for k in bot])
    sp_l, sp_r = bot[2], bot[3]
    va_l, va_r = var_actions(sp_l), var_actions(sp_r)
    lp_l = sp_l["key"].get("longpress_actions",{}).get("start",[])
    lp_r = sp_r["key"].get("longpress_actions",{}).get("start",[])
    # both spaces are custom keys since 2026-12-19 00:46 (the hybrid
    # system next_candidate arrangement was abolished at the user's
    # direction: the next-candidate role is unnecessary); since
    # 2026-12-19 10:15 (user approval) BOTH halves carry BOTH
    # cursor flicks (left = -1, right = +1), so either thumb can
    # move the cursor either way -- the same redundancy principle
    # as the duplicated letter columns
    check("ipad_space_custom_"+ident, sp_l["key_type"]=="custom" and press(sp_l)==" " and set(va_l)=={"left","right"} and va_l["left"].get("type")=="move_cursor" and va_l["left"].get("count")==(-1) and va_l["right"].get("type")=="move_cursor" and va_l["right"].get("count")==1 and [a.get("type") for a in lp_l]==["toggle_cursor_bar"] and press(sp_r)==" " and set(va_r)=={"left","right"} and va_r["left"].get("type")=="move_cursor" and va_r["left"].get("count")==(-1) and va_r["right"].get("type")=="move_cursor" and va_r["right"].get("count")==1 and [a.get("type") for a in lp_r]==["toggle_cursor_bar"], "spaceL vars=%s lp=%s spaceR vars=%s lp=%s" % (list(va_l), lp_l, list(va_r), lp_r))
    mt = [(a.get("tab_type"), a.get("identifier")) for k in keys if k["key_type"]=="custom" for a in k["key"].get("press_actions",[]) if a.get("type")=="move_tab"]
    other = "flick_qwerty_ipad_en" if kind=="jp" else "flick_qwerty_ipad_jp"
    own_sym1 = "flick_qwerty_ipad_" + kind + "_sym1"
    check("ipad_move_tabs_"+ident, ("custom", own_sym1) in mt and ("custom", other) in mt and ("system","flick_numbersymbols") not in mt and all(x[1] in (own_sym1, other) for x in mt if x[0]=="custom"), "move_tabs=%s" % mt)
    comma, mid = bot[4], bot[5]
    check("ipad_bottom_punct_keys_"+ident, press(comma)==("、" if kind=="jp" else ",") and not comma["key"].get("variations") and press(mid)==("。" if kind=="jp" else ".") and not mid["key"].get("variations"), "comma=%s mid=%s" % (press(comma), press(mid)))
    # edge keys: no outward flick (space halves excepted by design)
    ok, det = True, ""
    for k in keys:
        if k["key_type"]!="custom" or press(k)==" ": continue
        s = k["specifier"]
        for v in k["key"].get("variations",[]):
            if s["x"]==0 and v.get("direction")=="left": ok=False; det="left flick at x=0 %s" % (s,)
            if s["x"]+s["width"]==30 and v.get("direction")=="right": ok=False; det="right flick at x=30 %s" % (s,)
    check("ipad_edge_flicks_"+ident, ok, det or "no outward flicks on edge keys")
# ---- iPad symbol tabs (2026-12-19): same split skeleton as the
# mains; symbol sets / flick / long-press assignments are the phone
# flick_qwerty symbol tabs' (the authority), spread over three
# symbol rows with boundary duplicates and two centre symbol keys
# per row; the bottom row is the mains' shape with a return key at
# x=0 and the page switch at the number-row centre (x=13, w4) ----
BS = chr(92)
ISYM_OUTER = {
 "flick_qwerty_ipad_jp_sym1": {1: (["@","#","¥","%","&"], ["-","+","(",")","_"]),
                               2: (["*","\"","'",":",";"], ["!","?","$","／","…"]),
                               3: (["『","』","【","】","※"], ["→","←","☆"])},
 "flick_qwerty_ipad_en_sym1": {1: (["@","#","$","%","&"], ["-","+","(",")","_"]),
                               2: (["*","\"","'",":",";"], ["!","?","/","`","="]),
                               3: (["£","€","¢","¥","§"], ["©","®","™"])},
 "flick_qwerty_ipad_jp_sym2": {1: (["~","`","|","•","√"], ["π","÷","×","¶","∆"]),
                               2: (["£","¢","€","¥","^"], ["°","=","{","}",BS]),
                               3: (["%","©","®","™","✓"], ["[","]","†"])},
 "flick_qwerty_ipad_en_sym2": {1: (["~","`","|","•","√"], ["π","÷","×","¶","∆"]),
                               2: (["£","¢","€","¥","^"], ["°","=","{","}",BS]),
                               3: (["%","©","®","™","✓"], ["[","]","»"])},
}
ISYM_CENTRE_EXTRA = {
 ("jp",1,3): [("↑", {"left":"←","top":"↗","right":"→","bottom":"↓"}), ("♪", {"left":"♫","top":"♬","right":"★","bottom":"☆"})],
 ("en",1,3): [("•", {"left":"·","top":"‥","right":"…","bottom":"●"}), ("°", {"left":"′","top":"″","right":"ª","bottom":"º"})],
 ("jp",2,2): [("＝", {"left":"≠","top":"≒","right":"≤","bottom":"≥"}), ("∞", {"left":"π","top":"Ω","right":"µ","bottom":"°"})],
 ("jp",2,3): [("※", {"left":"§","top":"¶","right":"†","bottom":"‡"}), ("♪", {"left":"♫","top":"♬","right":"★","bottom":"☆"})],
 ("en",2,2): [("=", {"left":"≠","top":"≈","right":"≤","bottom":"≥"}), ("§", {"left":"¶","top":"†","right":"‡","bottom":"•"})],
 ("en",2,3): [("†", {"left":"‡","top":"§","right":"¶","bottom":"•"}), ("«", {"left":"»","top":"‹","right":"›","bottom":"„"})],
}
def isym_centre(kind, page, y):
    if (kind, page, y) in ISYM_CENTRE_EXTRA: return ISYM_CENTRE_EXTRA[(kind, page, y)]
    if page == 1 and y in (1, 2): return SYMZONE[kind][y]
    if page == 2 and y == 1: return SYMZONE[kind][3]
    raise KeyError((kind, page, y))
ISYM_EXP = {"flick_qwerty_ipad_jp_sym1": "Flick QWERTY iPad JP 記号1", "flick_qwerty_ipad_jp_sym2": "Flick QWERTY iPad JP 記号2",
            "flick_qwerty_ipad_en_sym1": "Flick QWERTY iPad EN Sym1", "flick_qwerty_ipad_en_sym2": "Flick QWERTY iPad EN Sym2"}
for ident, t in i_sym_tabs.items():
    kind = "jp" if "_jp_" in ident else "en"
    page = 1 if ident.endswith("sym1") else 2
    own_main = "flick_qwerty_ipad_" + kind
    other_main = "flick_qwerty_ipad_en" if kind == "jp" else "flick_qwerty_ipad_jp"
    sibling = own_main + ("_sym2" if page == 1 else "_sym1")
    keys = t["interface"]["keys"]
    check("ipad_sym_fields_"+ident, t["metadata"]["display_name"]==ISYM_EXP[ident] and t["language"]=="none" and t["input_style"]=="direct" and t["metadata"]["custard_version"]=="1.0", "display=%s lang=%s style=%s" % (t["metadata"]["display_name"], t["language"], t["input_style"]))
    rects = [(k["specifier"]["x"],k["specifier"]["y"],k["specifier"]["width"],k["specifier"]["height"]) for k in keys]
    ok, det = True, ""
    for i,(x,y,w,h) in enumerate(rects):
        if x<0 or y<0 or x+w>30 or y+h>5: ok=False; det="out of bounds %s" % ((x,y,w,h),); break
        for (x2,y2,w2,h2) in rects[i+1:]:
            if x < x2+w2 and x2 < x+w and y < y2+h2 and y2 < y+h: ok=False; det="overlap %s vs %s" % ((x,y,w,h),(x2,y2,w2,h2)); break
    check("ipad_sym_geometry_"+ident, ok, det or "%d keys no overlap, within 30x5" % len(rects))
    by_pos = {}
    for k in keys:
        s = k["specifier"]; by_pos[(s["y"], s["x"])] = k
    # number row: digits as on the mains; pair keys flank the page switch
    row0 = keys_by_row(t, 0)
    dpos = {press(k): (k["specifier"]["x"], k["specifier"]["width"]) for k in row0 if press(k) and press(k) in "1234567890"}
    check("ipad_sym_digits_"+ident, dpos=={d: ((int(d)-1)*2, 2) if d in "12345" else ((20+(int(d)-6)*2) if d!="0" else 28, 2) for d in "1234567890"} and all(not k["key"].get("variations") for k in row0 if press(k) and press(k) in "1234567890"), "dpos=%s" % dpos)
    want_pairs = [("「」","「","」"), ("（）","（","）")] if kind=="jp" else [("[]","[","]"), ("()","(",")")]
    pok = True
    for (pair_text, open_t, close_t), px in zip(want_pairs, (10, 17)):
        pk = by_pos.get((0, px))
        if not pk or pk["key"].get("press_actions") != [{"type":"input","text":pair_text},{"type":"move_cursor","count":-1}] or flicks(pk) != {"left":open_t,"right":close_t} or pk["specifier"]["width"] != 3: pok = False
    psw = by_pos.get((0, 13))
    want_label = "=\\" + "<" if page == 1 else "?123"
    if not psw or psw["specifier"]["width"] != 4 or psw["key"]["design"]["label"].get("text") != want_label or psw["key"].get("press_actions") != [{"type":"move_tab","tab_type":"custom","identifier":sibling}]: pok = False
    check("ipad_sym_number_row_"+ident, pok, "pairs + page switch (label=%s -> %s)" % (want_label, sibling))
    # symbol rows: outer taps, centre duplicates identical, centre groups
    symok, symdet = True, ""
    for y in (1, 2, 3):
        want_l, want_r = ISYM_OUTER[ident][y]
        got_l = [press(by_pos.get((y, x))) for x in (0, 2, 4, 6, 8)]
        got_r = [press(by_pos.get((y, x))) for x in (20, 22, 24, 26, 28)[:len(want_r)]]
        if got_l != want_l or got_r != want_r: symok=False; symdet="row%d outer L=%s R=%s" % (y, got_l, got_r)
        if by_pos[(y, 10)]["key"] != by_pos[(y, 20)]["key"] or by_pos[(y, 18)]["key"] != by_pos[(y, 8)]["key"]: symok=False; symdet="row%d centre duplicate differs" % y
        for sx, (want_tap, want_flicks) in zip((12, 15), isym_centre(kind, page, y)):
            ck = by_pos.get((y, sx))
            lp = [a.get("text") for a in ck["key"].get("longpress_actions",{}).get("start",[]) if a.get("type")=="input"] if ck else []
            if not ck or ck["specifier"]["width"] != 3 or press(ck) != want_tap or flicks(ck) != want_flicks or lp != [want_flicks["top"]]: symok=False; symdet="row%d centre x=%d got=%s" % (y, sx, (press(ck) if ck else None, flicks(ck) if ck else None))
    check("ipad_sym_rows_"+ident, symok, symdet or "outer taps / duplicates / centre groups match")
    # phone-face extras kept: JP sym1 ¥ (LP $, flick $) and ? (flick /);
    # sym2 [ ] carry the < > flicks
    exok, exdet = True, ""
    if ident == "flick_qwerty_ipad_jp_sym1":
        yen = by_pos.get((1, 4)); ques = by_pos.get((2, 22))
        ylp = [a.get("text") for a in yen["key"].get("longpress_actions",{}).get("start",[]) if a.get("type")=="input"] if yen else []
        if not yen or press(yen) != "¥" or flicks(yen) != {"top":"$","bottom":"$"} or ylp != ["$"]: exok=False; exdet="¥ extras=%s %s" % (flicks(yen) if yen else None, ylp)
        if not ques or press(ques) != "?" and press(ques) != "？": exok=False; exdet="? key missing"
        if ques and flicks(ques) != {"top":"/","bottom":"/"}: exok=False; exdet="? flicks=%s" % flicks(ques)
    if page == 2:
        ob, cb = by_pos.get((3, 20)), by_pos.get((3, 22))
        if not ob or press(ob) != "[" or flicks(ob) != {"top":"<","bottom":"<"}: exok=False; exdet="[ flicks=%s" % (flicks(ob) if ob else None)
        if not cb or press(cb) != "]" or flicks(cb) != {"top":">","bottom":">"}: exok=False; exdet="] flicks=%s" % (flicks(cb) if cb else None)
    check("ipad_sym_extras_"+ident, exok, exdet or "phone-face flick/LP extras kept")
    dele = by_pos.get((3, 26))
    check("ipad_sym_delete_"+ident, dele is not None and dele["specifier"]["width"]==4 and dele["key"].get("press_actions")==[{"type":"delete","count":1}], "delete=%s" % (dele["key"].get("press_actions") if dele else None))
    # bottom row: mains' shape; return -> own main, switch -> other
    # main, spaces object-identical to the mains' spaces
    bot = keys_by_row(t, 4)
    bot_spec = [(k["specifier"]["x"], k["specifier"]["width"]) for k in bot]
    mbot = keys_by_row(imains[own_main], 4)
    bok = bot_spec == [(0,4),(4,4),(8,7),(15,7),(22,2),(24,2),(26,4)]
    bok = bok and bot[0]["key"].get("press_actions") == [{"type":"move_tab","tab_type":"custom","identifier":own_main}] and bot[0]["key"]["design"]["label"].get("text") == ("あa1" if kind=="jp" else "ABC")
    bok = bok and bot[1]["key"].get("press_actions") == [{"type":"move_tab","tab_type":"custom","identifier":other_main}]
    bok = bok and bot[2]["key"] == mbot[2]["key"] and bot[3]["key"] == mbot[3]["key"]
    bok = bok and press(bot[4]) == ("、" if kind=="jp" else ",") and not bot[4]["key"].get("variations") and press(bot[5]) == ("。" if kind=="jp" else ".") and not bot[5]["key"].get("variations")
    check("ipad_sym_bottom_"+ident, bok, "spec=%s ret=%s sw=%s" % (bot_spec, bot[0]["key"].get("press_actions"), bot[1]["key"].get("press_actions")))
    mt = {(a.get("tab_type"), a.get("identifier")) for k in keys if k["key_type"]=="custom" for a in k["key"].get("press_actions",[]) if a.get("type")=="move_tab"}
    check("ipad_sym_move_tabs_"+ident, mt == {("custom", own_main), ("custom", other_main), ("custom", sibling)}, "move_tabs=%s" % mt)
    ok, det = True, ""
    for k in keys:
        if k["key_type"]!="custom" or press(k)==" ": continue
        s = k["specifier"]
        for v in k["key"].get("variations",[]):
            if s["x"]==0 and v.get("direction")=="left": ok=False; det="left flick at x=0 %s" % (s,)
            if s["x"]+s["width"]==30 and v.get("direction")=="right": ok=False; det="right flick at x=30 %s" % (s,)
    check("ipad_sym_edge_flicks_"+ident, ok, det or "no outward flicks on edge keys")
# JP/EN letter + digit positions identical except the Q/W area
def letter_pos(t):
    out = {}
    for k in t["interface"]["keys"]:
        p = press(k)
        if p and len(p)==1 and p in "abcdefghijklmnopqrstuvwxyz":
            s = k["specifier"]; out[p] = (s["x"], s["y"], s["width"])
    return out
lj, le = letter_pos(i_jp), letter_pos(i_en)
diff = {c: (lj.get(c), le.get(c)) for c in set(lj)|set(le) if lj.get(c)!=le.get(c)}
check("ipad_letter_positions_jp_en", set(diff)<={"q","w"} and "q" not in lj and lj.get("w")==(0,1,4) and le.get("q")==(0,1,2) and le.get("w")==(2,1,2), "diff=%s" % diff)
def digit_pos(t):
    return {press(k): (k["specifier"]["x"], k["specifier"]["width"]) for k in t["interface"]["keys"] if press(k) and press(k) in "1234567890"}
check("ipad_digit_positions_jp_en", digit_pos(i_jp)==digit_pos(i_en), "%s vs %s" % (digit_pos(i_jp), digit_pos(i_en)))
# JP extras: choon at A-row end (right flick stripped as an edge key);
# bottom 、 is a standalone tap-only key at x=22 since 2026-12-19
# 00:56 (it rode on the centre key's left flick only in the
# 00:46 layout; the bottom centre symbol key itself is gone)
choon = [k for k in i_jp["interface"]["keys"] if press(k)=="ー" and k["specifier"]["y"]==2]
check("ipad_jp_choon", len(choon)==1 and (choon[0]["specifier"]["x"], choon[0]["specifier"]["y"], choon[0]["specifier"]["width"])==(28,2,2) and flicks(choon[0])=={"left":"、","top":"。","bottom":"？"}, "choon=%s" % [(k["specifier"], flicks(k)) for k in choon])
ten = [k for k in i_jp["interface"]["keys"] if press(k)=="、" and k["specifier"]["y"]==4]
check("ipad_jp_bottom_punct", len(ten)==1 and (ten[0]["specifier"]["x"], ten[0]["specifier"]["width"])==(22,2) and not ten[0]["key"].get("variations") and not [k for k in i_jp["interface"]["keys"] if press(k)=="・" and k["specifier"]["y"]==4], "ten=%s" % [(k["specifier"], flicks(k)) for k in ten])
cen = [k for k in i_en["interface"]["keys"] if press(k)=="," and k["specifier"]["y"]==4]
check("ipad_en_bottom_punct", len(cen)==1 and (cen[0]["specifier"]["x"], cen[0]["specifier"]["width"])==(22,2) and not cen[0]["key"].get("variations") and not [k for k in i_en["interface"]["keys"] if press(k)=="/" and k["specifier"]["y"]==4], "comma=%s" % [(k["specifier"], flicks(k)) for k in cen])
apos = [k for k in i_en["interface"]["keys"] if press(k)=="'"]
check("ipad_en_apostrophe", len(apos)==1 and (apos[0]["specifier"]["x"], apos[0]["specifier"]["y"])==(28,2), "apos=%d" % len(apos))
for ident, t in itabs.items():
    print(ident, "keys=", len(t["interface"]["keys"]))

for ident, t in flick_tabs.items():
    print(ident, "keys=", len(t["interface"]["keys"]))
for ident, t in sym_tabs.items():
    print(ident, "keys=", len(t["interface"]["keys"]))
for ident, t in tabs.items():
    print(ident, "keys=", len(t["interface"]["keys"]))
for ident, t in ctabs.items():
    print(ident, "keys=", len(t["interface"]["keys"]))
# ---- iPad arc variant (measured thumb-reach layout; user decisions 2026-12-20 11:52-11:53, Q-row update 12:11) ----
# Independent variant of the iPad tabs: letter clusters follow the thumb
# ranges measured from the user's finger-range screenshot.  Two draft
# conclusions were overridden by the user and are asserted here as spec:
# the boundary-duplicate columns stay (x=10 / x=18, identical to the
# originals) even though they sit in the measured dead zone, and the
# number row is identical to production (digits are real tap keys; the
# draft's digit flicks on R/T/Y/U are withdrawn).  Centre symbol keys
# (x=12 / x=15) are NOT restored.
# Update (2026-12-20 12:11): the Y duplicate at x=10 must sit directly next
# to the original T (x=8, width 2), and JP restores Q as its own key --
# the Q row reads Q W E R T (each width 2, x=0/2/4/6/8) on both tabs, with
# JP's Q/W key bodies identical to the phone flick_qwerty JP keys.
arc_combined = json.load(open(base + "ipad/flick-qwerty-ipad-arc.json"))
arc_jp = json.load(open(base + "ipad/flick-qwerty-ipad-arc-jp.json"))
arc_en = json.load(open(base + "ipad/flick-qwerty-ipad-arc-en.json"))
arc_tabs = {t["identifier"]: t for t in arc_combined}
check("ipad_arc_combined_is_list2", isinstance(arc_combined, list) and len(arc_combined) == 2, "tabs=%s" % [t["identifier"] for t in arc_combined])
check("ipad_arc_combined_matches_individual", arc_tabs == {"flick_qwerty_ipad_arc_jp": arc_jp, "flick_qwerty_ipad_arc_en": arc_en})
arc_exp = {"flick_qwerty_ipad_arc_jp": ("Flick QWERTY iPad Arc JP", "ja_JP", "roman2kana"), "flick_qwerty_ipad_arc_en": ("Flick QWERTY iPad Arc EN", "en_US", "direct")}
ok, det = True, []
for ident, (dn, lang, style) in arc_exp.items():
    t = arc_tabs.get(ident)
    if not t:
        ok = False; det.append(ident + " missing"); continue
    got = (t["metadata"]["display_name"], t["language"], t["input_style"])
    if got != (dn, lang, style): ok = False; det.append("%s got=%s" % (ident, got))
    if t["metadata"]["custard_version"] != "1.0": ok = False; det.append(ident + " custard_version")
    if t["interface"]["key_layout"] != {"type": "grid_fit", "row_count": 30, "column_count": 5}: ok = False; det.append(ident + " layout")
    if t["interface"]["key_style"] != "tenkey_style": ok = False; det.append(ident + " key_style")
check("ipad_arc_tab_fields", ok, "; ".join(det) or "all match")
arc_src = {"flick_qwerty_ipad_arc_jp": i_jp, "flick_qwerty_ipad_arc_en": i_en}
for ident, t in arc_tabs.items():
    kind = "jp" if ident.endswith("_jp") else "en"
    keys = t["interface"]["keys"]
    rects = [(k["specifier"]["x"], k["specifier"]["y"], k["specifier"]["width"], k["specifier"]["height"]) for k in keys]
    ok, det = True, ""
    for i, (x, y, w, h) in enumerate(rects):
        if x < 0 or y < 0 or x + w > 30 or y + h > 5: ok = False; det = "out of bounds %s" % ((x, y, w, h),); break
        for (x2, y2, w2, h2) in rects[i + 1:]:
            if x < x2 + w2 and x2 < x + w and y < y2 + h2 and y2 < y + h: ok = False; det = "overlap %s vs %s" % ((x, y, w, h), (x2, y2, w2, h2)); break
    check("ipad_arc_geometry_" + ident, ok, det or "%d keys no overlap, within 30x5" % len(rects))
    by_pos = {(k["specifier"]["y"], k["specifier"]["x"]): k for k in keys}
    src_by_pos = {(k["specifier"]["y"], k["specifier"]["x"]): k for k in arc_src[ident]["interface"]["keys"]}
    check("ipad_arc_number_row_" + ident, all(by_pos[(0, x)] == src_by_pos[(0, x)] for x in (0, 2, 4, 6, 8, 10, 13, 17, 20, 22, 24, 26, 28)), "row0 identical to production (digits are tap keys, pairs + centre symbol)")
    dig = [(k["specifier"], a.get("text")) for k in keys for v in k["key"].get("variations", []) for a in v["key"].get("press_actions", []) if a.get("type") == "input" and a.get("text", "").isdigit()]
    check("ipad_arc_no_digit_flicks_" + ident, not dig, "digit flicks=%s" % dig)
    def kbody(k): return {kk: vv for kk, vv in k.items() if kk != "specifier"}
    dupok, dupdet = True, ""
    for y in (1, 2, 3):
        left_last = max(x for (yy, x) in by_pos if yy == y and x < 10)
        if kbody(by_pos[(y, 10)]) != kbody(by_pos[(y, 20)]): dupok = False; dupdet = "y=%d x=10 dup != original at x=20" % y
        if kbody(by_pos[(y, 18)]) != kbody(by_pos[(y, left_last)]): dupok = False; dupdet = "y=%d x=18 dup != original at x=%d" % (y, left_last)
    check("ipad_arc_duplicates_match_" + ident, dupok, dupdet or "duplicates at x=10/18 identical to originals (rows 1-3)")
    # Q row shape + Y-duplicate adjacency to T (user instruction 2026-12-20 12:11)
    qrow = []
    for x in (0, 2, 4, 6, 8, 10):
        kk = by_pos[(1, x)]
        lab = kk["key"]["design"]["label"]
        qrow.append((kk["specifier"]["x"], kk["specifier"]["width"], lab.get("main") if isinstance(lab, dict) else None))
    check("ipad_arc_qrow_shape_" + ident, qrow == [(0, 2, "Q"), (2, 2, "W"), (4, 2, "E"), (6, 2, "R"), (8, 2, "T"), (10, 2, "Y")], "qrow=%s" % qrow)
    t_sp = by_pos[(1, 8)]["specifier"]
    check("ipad_arc_ydup_adjacent_t_" + ident, t_sp["x"] + t_sp["width"] == by_pos[(1, 10)]["specifier"]["x"] == 10, "T spans %d..%d, Y dup at x=%d" % (t_sp["x"], t_sp["x"] + t_sp["width"], by_pos[(1, 10)]["specifier"]["x"]))
    if kind == "jp":
        phone_by_pos = {(k["specifier"]["y"], k["specifier"]["x"]): k for k in jp["interface"]["keys"]}
        check("ipad_arc_jp_qw_match_phone", kbody(by_pos[(1, 0)]) == kbody(phone_by_pos[(1, 0)]) and kbody(by_pos[(1, 2)]) == kbody(phone_by_pos[(1, 2)]), "JP Q/W bodies identical to phone flick_qwerty JP Q/W")
    centre = [(k["specifier"]["y"], k["specifier"]["x"]) for k in keys if k["specifier"]["y"] in (1, 2, 3) and k["specifier"]["x"] in (12, 15)]
    check("ipad_arc_centre_symbols_absent_" + ident, not centre, "centre=%s" % centre)
    prof = {y: sorted(k["specifier"]["x"] for k in keys if k["specifier"]["y"] == y) for y in range(5)}
    exp_prof = {0: [0, 2, 4, 6, 8, 10, 13, 17, 20, 22, 24, 26, 28],
                1: [0, 2, 4, 6, 8, 10, 18, 20, 22, 24, 26, 28],
                2: [0, 2, 4, 6, 8, 10, 18, 20, 22, 24, 26, 28],
                3: [0, 2, 4, 6, 8, 10, 18, 20, 22, 24, 26],
                4: [0, 4, 8, 15, 22, 24, 26]}
    check("ipad_arc_row_profiles_" + ident, prof == exp_prof, "prof=%s" % prof)
    bot_diff = []
    for x in (0, 4, 8, 15, 22, 24, 26):
        a, b = by_pos[(4, x)], src_by_pos[(4, x)]
        if x == 4:
            aa, bb = json.loads(json.dumps(a)), json.loads(json.dumps(b))
            for kk in (aa, bb):
                for act in kk["key"]["press_actions"]:
                    if act.get("type") == "move_tab": act["identifier"] = "*"
            if aa != bb: bot_diff.append(x)
        elif a != b: bot_diff.append(x)
    check("ipad_arc_bottom_row_" + ident, not bot_diff, "diff at x=%s (bottom row == production except switch target)" % bot_diff)
    mt = [(a.get("tab_type"), a.get("identifier")) for k in keys if k["key_type"] == "custom" for a in k["key"].get("press_actions", []) if a.get("type") == "move_tab"]
    other = "flick_qwerty_ipad_arc_en" if kind == "jp" else "flick_qwerty_ipad_arc_jp"
    own_sym1 = "flick_qwerty_ipad_" + kind + "_sym1"
    check("ipad_arc_move_tabs_" + ident, ("custom", own_sym1) in mt and ("custom", other) in mt and all(x[1] in (own_sym1, other) for x in mt if x[0] == "custom"), "move_tabs=%s" % mt)
    print(ident, "keys=", len(keys))

# ---- Ofuzake keyboard (2-row ultra-low QWERTY, user request 2026-12-19) ----
OF_UP = {"a": "q", "s": "w", "d": "e", "f": "r", "g": "t", "h": "y", "j": "u", "k": "i", "l": "o"}
OF_DOWN = {"a": "z", "s": "x", "d": "c", "f": "v", "g": "b", "h": "n", "j": "m"}
OF_EN_SYM = {"a": "@", "s": "#", "d": "$", "f": "%", "g": "&", "h": "-", "j": "+", "k": "("}
OF_JP_SYM = dict(OF_EN_SYM)
OF_JP_SYM.update({"d": "¥", "g": "〜", "h": "・", "k": "（"})
OF_PUNCT = {"ofuzake_jp": {"k": "、", "l": "。"}, "ofuzake_en": {"k": ",", "l": "."}}
of_combined = json.load(open(base + "ofuzake/ofuzake.json"))
of_jp = json.load(open(base + "ofuzake/ofuzake-jp.json"))
of_en = json.load(open(base + "ofuzake/ofuzake-en.json"))
of_tabs = {t["identifier"]: t for t in of_combined}
check("ofuzake_combined_is_list2", isinstance(of_combined, list) and len(of_combined) == 2, "tabs=%s" % [t["identifier"] for t in of_combined])
check("ofuzake_combined_matches_individual", of_tabs == {"ofuzake_jp": of_jp, "ofuzake_en": of_en})
of_exp = {"ofuzake_jp": ("おふざけキーボード JP", "ja_JP", "roman2kana"), "ofuzake_en": ("おふざけキーボード EN", "en_US", "direct")}
ok, det = True, []
for ident, (dn, lang, style) in of_exp.items():
    t = of_tabs.get(ident)
    if not t:
        ok = False; det.append(ident + " missing"); continue
    got = (t["metadata"]["display_name"], t["language"], t["input_style"])
    if got != (dn, lang, style):
        ok = False; det.append("%s got=%s" % (ident, got))
    if t["metadata"]["custard_version"] != "1.0":
        ok = False; det.append(ident + " custard_version")
    if t["interface"]["key_layout"] != {"type": "grid_fit", "row_count": 20, "column_count": 2}:
        ok = False; det.append(ident + " layout=%s" % t["interface"]["key_layout"])
    if t["interface"]["key_style"] != "tenkey_style":
        ok = False; det.append(ident + " key_style")
check("ofuzake_tab_fields", ok, "; ".join(det) or "all match")


def flick_actions(k):
    return {v["direction"]: v["key"]["press_actions"] for v in k["key"].get("variations", []) if v["type"] == "flick_variation"}


for ident, t in of_tabs.items():
    kind = "jp" if ident.endswith("_jp") else "en"
    sym = OF_JP_SYM if kind == "jp" else OF_EN_SYM
    keys = t["interface"]["keys"]
    rects = [(k["specifier"]["x"], k["specifier"]["y"], k["specifier"]["width"], k["specifier"]["height"]) for k in keys]
    ok, det = True, ""
    for i, (x, y, w, h) in enumerate(rects):
        if x < 0 or y < 0 or x + w > 20 or y + h > 2:
            ok = False; det = "out of bounds %s" % ((x, y, w, h),); break
        for (x2, y2, w2, h2) in rects[i + 1:]:
            if x < x2 + w2 and x2 < x + w and y < y2 + h2 and y2 < y + h:
                ok = False; det = "overlap %s vs %s" % ((x, y, w, h), (x2, y2, w2, h2)); break
    check("ofuzake_geometry_" + ident, ok, det or "%d keys no overlap, within 20x2" % len(rects))
    # home row: A-L only, up flick = Q row, down flick = Z row / punctuation
    letters = {}
    for k in keys:
        p = press(k)
        if p and len(p) == 1 and p in "asdfghjkl":
            letters[p] = k
    ok, det = len(letters) == 9, "letters=%d" % len(letters)
    for ch in "asdfghjkl":
        k = letters.get(ch)
        if not k:
            ok = False; det += " %s missing" % ch; continue
        if (k["specifier"]["x"], k["specifier"]["y"], k["specifier"]["width"]) != ("asdfghjkl".index(ch) * 2, 0, 2):
            ok = False; det += " %s pos=%s" % (ch, k["specifier"])
        fa = flick_actions(k)
        if fa.get("top") != [{"type": "input", "text": OF_UP[ch]}]:
            ok = False; det += " %s top=%s" % (ch, fa.get("top"))
        want_bot = OF_DOWN.get(ch) or OF_PUNCT[ident][ch]
        if fa.get("bottom") != [{"type": "input", "text": want_bot}]:
            ok = False; det += " %s bottom=%s" % (ch, fa.get("bottom"))
        lp = k["key"].get("longpress_actions", {}).get("start", [])
        lbl = k["key"]["design"]["label"]
        if ch == "l":
            if lp != [{"type": "input", "text": "p"}]:
                ok = False; det += " l longpress=%s" % lp
            if lbl.get("type") != "main_and_directions" or lbl.get("main") != "L" or lbl.get("directions", {}).get("top") != "O" or lbl.get("directions", {}).get("bottom") != OF_PUNCT[ident]["l"] or (kind == "jp" and lbl.get("directions", {}).get("right") != "ー"):
                ok = False; det += " l label=%s" % lbl
        else:
            if lp != [{"type": "input", "text": sym[ch]}]:
                ok = False; det += " %s longpress=%s" % (ch, lp)
            if lbl.get("type") != "main_and_directions" or lbl.get("main") != ch.upper() or lbl.get("directions", {}).get("top") != OF_UP[ch].upper() or lbl.get("directions", {}).get("bottom") != want_bot.upper():
                ok = False; det += " %s label=%s" % (ch, lbl)
        dirs = set(fa)
        if ch == "l" and kind == "jp":
            if fa.get("right") != [{"type": "input", "text": "ー"}]:
                ok = False; det += " l right=%s" % fa.get("right")
            if dirs != {"top", "bottom", "right"}:
                ok = False; det += " l dirs=%s" % dirs
        elif dirs != {"top", "bottom"}:
            ok = False; det += " %s dirs=%s" % (ch, dirs)
    check("ofuzake_home_row_" + ident, ok, det or "A-L: tap + up/down flick + longpress match SPEC")
    # no Q-row / Z-row letters as real keys, no digits
    real_inputs = [press(k) for k in keys if press(k)]
    check("ofuzake_no_extra_letter_keys_" + ident, sorted(c for c in real_inputs if len(c) == 1 and c.isalpha()) == sorted("asdfghjkl") and not [c for c in real_inputs if c.isdigit()], "inputs=%s" % real_inputs)
    # delete at (18,0) w2, tap-only, no variations (right-edge key: no outward flick)
    dels = [k for k in keys if k["key_type"] == "custom" and k["key"]["press_actions"] and k["key"]["press_actions"][0].get("type") == "delete"]
    ok = len(dels) == 1 and (dels[0]["specifier"]["x"], dels[0]["specifier"]["y"], dels[0]["specifier"]["width"]) == (18, 0, 2) and not dels[0]["key"].get("variations")
    check("ofuzake_delete_" + ident, ok, "dels=%d" % len(dels))
    # function row y=1: shift(3) / ?123(3) / lang(3) / space(7) / enter(4)
    row1 = keys_by_row(t, 1)
    spec = sorted((k["specifier"]["x"], k["specifier"]["width"]) for k in row1)
    ok = spec == [(0, 3), (3, 3), (6, 3), (9, 7), (16, 4)]
    det = "spec=%s" % spec
    shift = [k for k in row1 if k["key_type"] == "system" and k["key"].get("type") == "upper_lower"]
    enter = [k for k in row1 if k["key_type"] == "system" and k["key"].get("type") == "enter"]
    if not (len(shift) == 1 and shift[0]["specifier"]["x"] == 0):
        ok = False; det += " shift"
    if not (len(enter) == 1 and enter[0]["specifier"]["x"] == 16):
        ok = False; det += " enter"
    mt = {k["key"]["press_actions"][0].get("identifier"): k for k in row1 if k["key_type"] == "custom" and k["key"]["press_actions"][0].get("type") == "move_tab"}
    want_sym1 = "flick_qwerty_jp_sym1" if kind == "jp" else "flick_qwerty_en_sym1"
    want_other = "ofuzake_en" if kind == "jp" else "ofuzake_jp"
    if want_sym1 not in mt or mt[want_sym1]["specifier"]["x"] != 3:
        ok = False; det += " 123=%s" % list(mt)
    if want_other not in mt or mt[want_other]["specifier"]["x"] != 6:
        ok = False; det += " lang=%s" % list(mt)
    sp = [k for k in row1 if press(k) == " "]
    if len(sp) != 1:
        ok = False; det += " space count=%d" % len(sp)
    else:
        sk = sp[0]
        if (sk["specifier"]["x"], sk["specifier"]["width"]) != (9, 7):
            ok = False; det += " space geom"
        if sk["key"].get("longpress_actions", {}).get("start") != [{"type": "toggle_cursor_bar"}]:
            ok = False; det += " space longpress"
        fa = flick_actions(sk)
        if fa.get("left") != [{"type": "move_cursor", "count": -1}] or fa.get("right") != [{"type": "move_cursor", "count": 1}] or set(fa) != {"left", "right"}:
            ok = False; det += " space flicks=%s" % fa
    check("ofuzake_function_row_" + ident, ok, det)
    print(ident, "keys=", len(keys))

# ---- Japanese flick (kana tenkey) keyboards (user request 2026-12-20) ----
# Phone tab = Custard port of azooKey's built-in flick Japanese tab
# (FlickJapaneseCustard.swift); iPad tab = split clusters inside the
# measured thumb-reach ranges (finger-range.md).
JF_FLICKS = {
    "あ": {"left": "い", "top": "う", "right": "え", "bottom": "お"},
    "か": {"left": "き", "top": "く", "right": "け", "bottom": "こ"},
    "さ": {"left": "し", "top": "す", "right": "せ", "bottom": "そ"},
    "た": {"left": "ち", "top": "つ", "right": "て", "bottom": "と"},
    "な": {"left": "に", "top": "ぬ", "right": "ね", "bottom": "の"},
    "は": {"left": "ひ", "top": "ふ", "right": "へ", "bottom": "ほ"},
    "ま": {"left": "み", "top": "む", "right": "め", "bottom": "も"},
    "や": {"left": "「", "top": "ゆ", "right": "」", "bottom": "よ"},
    "ら": {"left": "り", "top": "る", "right": "れ", "bottom": "ろ"},
    "わ": {"left": "を", "top": "ん", "right": "ー"},
}
JF_DELETE = {"design": {"label": {"type": "system_image",
                                  "system_image": "delete.left"},
                        "color": "special"},
             "press_actions": [{"type": "delete", "count": 1}],
             "longpress_actions": {"start": [],
                                   "repeat": [{"type": "delete",
                                               "count": 1}]},
             "variations": [
                 {"type": "flick_variation", "direction": "left",
                  "key": {"design": {"label": {"type": "system_image",
                                               "system_image": "xmark"}},
                          "press_actions": [{"type": "smart_delete_default"}],
                          "longpress_actions": {"start": [], "repeat": []}}}]}
JF_SPACE = {"design": {"label": {"type": "main_and_directions",
                                 "main": "空白",
                                 "directions": {"left": "←", "top": "全角",
                                                "bottom": "tab"}},
                       "color": "special"},
            "press_actions": [{"type": "input", "text": " "}],
            "longpress_actions": {"start": [{"type": "toggle_cursor_bar"}],
                                  "repeat": []},
            "variations": [
                {"type": "flick_variation", "direction": "left",
                 "key": {"design": {"label": {"type": "text", "text": "←"}},
                         "press_actions": [{"type": "move_cursor",
                                            "count": -1}],
                         "longpress_actions": {
                             "start": [],
                             "repeat": [{"type": "move_cursor",
                                         "count": -1}]}}},
                {"type": "flick_variation", "direction": "top",
                 "key": {"design": {"label": {"type": "text", "text": "全角"}},
                         "press_actions": [{"type": "input", "text": "　"}],
                         "longpress_actions": {"start": [], "repeat": []}}},
                {"type": "flick_variation", "direction": "bottom",
                 "key": {"design": {"label": {"type": "text", "text": "tab"}},
                         "press_actions": [{"type": "input", "text": "\t"}],
                         "longpress_actions": {"start": [], "repeat": []}}}]}
jf_combined = json.load(open(base + "japanese-flick/japanese-flick.json"))
jf_phone = json.load(open(base + "japanese-flick/japanese-flick-phone.json"))
jf_ipad = json.load(open(base + "japanese-flick/japanese-flick-ipad.json"))
jf_tabs = {t["identifier"]: t for t in jf_combined}
check("jf_combined_is_list2", isinstance(jf_combined, list) and len(jf_combined) == 2, "tabs=%s" % [t["identifier"] for t in jf_combined])
check("jf_combined_matches_individual", jf_tabs == {"japanese_flick_phone": jf_phone, "japanese_flick_ipad": jf_ipad})
jf_exp = {"japanese_flick_phone": ("日本語フリック", {"type": "grid_fit", "row_count": 5, "column_count": 4}),
          "japanese_flick_ipad": ("日本語フリック iPad", {"type": "grid_fit", "row_count": 30, "column_count": 5})}
ok, det = True, []
for ident, (dn, layout) in jf_exp.items():
    t = jf_tabs.get(ident)
    if not t:
        ok = False; det.append(ident + " missing"); continue
    if t["metadata"]["display_name"] != dn:
        ok = False; det.append("%s display_name=%s" % (ident, t["metadata"]["display_name"]))
    if (t["language"], t["input_style"]) != ("ja_JP", "direct"):
        ok = False; det.append("%s lang/style=%s/%s" % (ident, t["language"], t["input_style"]))
    if t["metadata"]["custard_version"] != "1.0":
        ok = False; det.append(ident + " custard_version")
    if t["interface"]["key_layout"] != layout:
        ok = False; det.append("%s layout=%s" % (ident, t["interface"]["key_layout"]))
    if t["interface"]["key_style"] != "tenkey_style":
        ok = False; det.append(ident + " key_style")
check("jf_tab_fields", ok, "; ".join(det) or "all match")


def jf_geometry(t, cols, rows):
    rects = [(k["specifier"]["x"], k["specifier"]["y"], k["specifier"]["width"], k["specifier"]["height"]) for k in t["interface"]["keys"]]
    for i, (x, y, w, h) in enumerate(rects):
        if x < 0 or y < 0 or x + w > cols or y + h > rows:
            return False, "out of bounds %s" % ((x, y, w, h),)
        for (x2, y2, w2, h2) in rects[i + 1:]:
            if x < x2 + w2 and x2 < x + w and y < y2 + h2 and y2 < y + h:
                return False, "overlap %s vs %s" % ((x, y, w, h), (x2, y2, w2, h2))
    return True, "%d keys no overlap, within %dx%d" % (len(rects), cols, rows)


def jf_kana_check(t, count=1):
    keys = t["interface"]["keys"]
    ok, det = True, ""
    for ch, want in JF_FLICKS.items():
        ks = [k for k in keys if press(k) == ch]
        if len(ks) != count:
            ok = False; det += " %s count=%d" % (ch, len(ks)); continue
        k = ks[0]
        if flicks(k) != want:
            ok = False; det += " %s flicks=%s" % (ch, flicks(k))
        lbl = k["key"]["design"]["label"]
        if lbl.get("type") != "main_and_directions" or lbl.get("main") != ch or lbl.get("directions") != want:
            ok = False; det += " %s label=%s" % (ch, lbl)
        if k["key"].get("longpress_actions") != {"start": [], "repeat": []}:
            ok = False; det += " %s longpress" % ch
    return ok, det


def jf_system_map(t):
    return {(k["specifier"]["x"], k["specifier"]["y"]): k["key"]["type"] for k in t["interface"]["keys"] if k["key_type"] == "system"}


for ident, cols, rows in (("japanese_flick_phone", 5, 4), ("japanese_flick_ipad", 30, 5)):
    ok, det = jf_geometry(jf_tabs[ident], cols, rows)
    check("jf_geometry_" + ident, ok, det)
    ok, det = jf_kana_check(jf_tabs[ident], 2 if ident == "japanese_flick_ipad" else 1)
    check("jf_kana_flicks_" + ident, ok, det or "10 kana rows match the built-in flick map")

# phone: system keys exactly where the built-in tab puts them
p = jf_phone
check("jf_phone_key_count", len(p["interface"]["keys"]) == 19, "keys=%d" % len(p["interface"]["keys"]))
want_sys = {(0, 0): "flick_star123_tab", (0, 1): "flick_abc_tab",
            (0, 2): "flick_hira_tab", (0, 3): "change_keyboard",
            (1, 3): "flick_kogaki", (3, 3): "flick_kutoten", (4, 2): "enter"}
got_sys = jf_system_map(p)
check("jf_phone_system_keys", got_sys == want_sys, "got=%s" % got_sys)
ent = [k for k in p["interface"]["keys"] if k["key_type"] == "system" and k["key"]["type"] == "enter"]
check("jf_phone_enter_span", len(ent) == 1 and ent[0]["specifier"]["height"] == 2, "enter=%s" % [k["specifier"] for k in ent])
p_del = [k["key"] for k in p["interface"]["keys"] if k["key_type"] == "custom" and k["key"]["press_actions"] and k["key"]["press_actions"][0].get("type") == "delete"]
p_sp = [k["key"] for k in p["interface"]["keys"] if press(k) == " "]
check("jf_phone_delete_replica", len(p_del) == 1 and p_del[0] == JF_DELETE, "count=%d" % len(p_del))
check("jf_phone_space_replica", len(p_sp) == 1 and p_sp[0] == JF_SPACE, "count=%d" % len(p_sp))
kana_pos = {press(k): (k["specifier"]["x"], k["specifier"]["y"]) for k in p["interface"]["keys"] if press(k) in JF_FLICKS}
want_pos = {"あ": (1, 0), "た": (1, 1), "ま": (1, 2), "か": (2, 0), "な": (2, 1),
            "や": (2, 2), "わ": (2, 3), "さ": (3, 0), "は": (3, 1), "ら": (3, 2)}
check("jf_phone_kana_positions", kana_pos == want_pos, "got=%s" % kana_pos)

# iPad: two complete tenkey blocks (one per hand) + reach ranges +
# per-cluster function keys (user correction 2026-12-20 14:22: NOT one
# tenkey split in two -- a full tenkey inside each thumb's reach)
q = jf_ipad
check("jf_ipad_key_count", len(q["interface"]["keys"]) == 41, "keys=%d" % len(q["interface"]["keys"]))
kana_pos = sorted((press(k), k["specifier"]["x"], k["specifier"]["y"]) for k in q["interface"]["keys"] if press(k) in JF_FLICKS)
want_pos = sorted([(ch, x0 + dx, y) for x0 in (0, 21) for dx, col in ((0, ("\u3042", "\u305f", "\u307e")), (3, ("\u304b", "\u306a", "\u3084")), (6, ("\u3055", "\u306f", "\u3089"))) for y, ch in enumerate(col)] + [("\u308f", 3, 3), ("\u308f", 24, 3)])
check("jf_ipad_kana_positions", kana_pos == want_pos, "got=%s" % kana_pos)
check("jf_ipad_no_kana_in_center", all(x + 3 <= 9 or x >= 21 for ch, x, y in kana_pos), "all kana keys inside the two tenkey blocks")
want_sys = {(0, 3): "flick_kogaki", (6, 3): "flick_kutoten",
            (21, 3): "flick_kogaki", (27, 3): "flick_kutoten",
            (9, 3): "flick_star123_tab", (12, 3): "flick_abc_tab",
            (15, 3): "flick_hira_tab", (18, 3): "change_keyboard",
            (12, 4): "enter"}
got_sys = jf_system_map(q)
check("jf_ipad_system_keys", got_sys == want_sys, "got=%s" % got_sys)
q_del = [k["key"] for k in q["interface"]["keys"] if k["key_type"] == "custom" and k["key"]["press_actions"] and k["key"]["press_actions"][0].get("type") == "delete"]
q_sp = [k["key"] for k in q["interface"]["keys"] if press(k) == " "]
check("jf_ipad_delete_replicas", len(q_del) == 2 and all(d == JF_DELETE for d in q_del), "count=%d" % len(q_del))
check("jf_ipad_space_replicas", len(q_sp) == 2 and all(s == JF_SPACE for s in q_sp), "count=%d" % len(q_sp))
del_pos = sorted((k["specifier"]["x"], k["specifier"]["y"]) for k in q["interface"]["keys"] if k["key_type"] == "custom" and k["key"]["press_actions"] and k["key"]["press_actions"][0].get("type") == "delete")
sp_pos = sorted((k["specifier"]["x"], k["specifier"]["y"]) for k in q["interface"]["keys"] if press(k) == " ")
check("jf_ipad_function_positions", del_pos == [(6, 4), (21, 4)] and sp_pos == [(0, 4), (24, 4)], "delete=%s space=%s" % (del_pos, sp_pos))
center = {press(k): (k["specifier"]["x"], k["specifier"]["y"]) for k in q["interface"]["keys"] if k["key_type"] == "custom" and k["specifier"]["x"] >= 9 and k["specifier"]["x"] + k["specifier"]["width"] <= 21}
want_center = {"\uff08": (9, 1), "\uff09": (12, 1), "\u3010": (15, 1), "\u3011": (18, 1),
               "\u30fb": (9, 2), "\u301c": (12, 2), "\u2026": (15, 2), "\u3005": (18, 2)}
check("jf_ipad_center_symbols", center == want_center and all(not k["key"].get("variations") for k in q["interface"]["keys"] if press(k) in want_center), "got=%s" % center)
# Reach: cluster-side keys (x+w<=9 or x>=21) must have their centre inside
# the RAW measured reach for their row; inside the 1.5-unit margined range
# too, except the two documented boundary kana (left sa at y=0 centre 7.5,
# right a at y=0 centre 22.5 -- the centre-side top-row kana of each block).
JF_RAW = {0: (7.6, 21.3), 1: (9.6, 18.9), 2: (10.8, 17.8), 3: (10.9, 17.6), 4: (9.7, 17.6)}
JF_SAFE = {0: (6.1, 22.8), 1: (8.1, 20.4), 2: (9.3, 19.3), 3: (9.4, 19.1), 4: (8.2, 19.1)}
ok, det = True, ""
for k in q["interface"]["keys"]:
    s = k["specifier"]
    if not (s["x"] + s["width"] <= 9 or s["x"] >= 21):
        continue
    cx = s["x"] + s["width"] / 2
    raw_l, raw_r = JF_RAW[s["y"]]
    safe_l, safe_r = JF_SAFE[s["y"]]
    if s["x"] + s["width"] <= 9:
        if cx > raw_l:
            ok = False; det += " %s centre %s > raw %s" % ((s["x"], s["y"]), cx, raw_l)
        if cx > safe_l and not (press(k) == "\u3055" and s["y"] == 0):
            ok = False; det += " %s centre %s > safe %s" % ((s["x"], s["y"]), cx, safe_l)
    else:
        if cx < raw_r:
            ok = False; det += " %s centre %s < raw %s" % ((s["x"], s["y"]), cx, raw_r)
        if cx < safe_r and not (press(k) == "\u3042" and s["y"] == 0):
            ok = False; det += " %s centre %s < safe %s" % ((s["x"], s["y"]), cx, safe_r)
check("jf_ipad_reach", ok, det or "cluster key centres inside measured reach (sa/a top-row centre-side = documented boundary keys)")
print("japanese_flick_phone keys=", len(p["interface"]["keys"]), " japanese_flick_ipad keys=", len(q["interface"]["keys"]))


# ---- Agent Control (2026-12-22): phrase/command keyboard for AI agents.
# Compact flick-bundled design: 3 tabs x (tab row + 2 content rows +
# footer) on a 12x4 grid. All phrase texts are original to this
# project; slash commands are the agents' official commands.
ACQ = ["\u3044\u3044\u3088\u3001\u305d\u306e\u5185\u5bb9\u3067\u9032\u3081\u3066\u3002",
       "\u627f\u8a8d\u3059\u308b\u306e\u3067\u9032\u3081\u3066\u3002",
       "\u4eca\u56de\u306f\u3084\u3081\u3066\u304a\u304d\u307e\u3059\u3002",
       "\u7d50\u8ad6\u306e\u307f\u3001\u77ed\u304f\u3002",
       "\u307e\u3060\u5b9f\u884c\u3057\u306a\u3044\u3067\u3002\u5148\u306b\u76f8\u8ac7\u3057\u305f\u3044\u3002"]
ac = json.load(open(base+"agent-control/agent-control.json"))
acq = json.load(open(base+"agent-control/agent-control-quick.json"))
acc = json.load(open(base+"agent-control/agent-control-command.json"))
acp = json.load(open(base+"agent-control/agent-control-prompt-draft.json"))
actabs = {t["identifier"]: t for t in ac}
check("ac_combined_matches", actabs == {"agent_control_quick": acq, "agent_control_command": acc, "agent_control_prompt_draft": acp})
check("ac_fields", all(t["language"]=="ja_JP" and t["input_style"]=="direct" and t["metadata"]["custard_version"]=="1.0" for t in ac))
check("ac_layout_12x4", all(t["interface"]["key_layout"]=={"type":"grid_fit","row_count":12,"column_count":4} and t["interface"]["key_style"]=="tenkey_style" for t in ac))
for ident, t in actabs.items():
    keys = t["interface"]["keys"]
    rects = [(k["specifier"]["x"],k["specifier"]["y"],k["specifier"]["width"],k["specifier"]["height"]) for k in keys]
    ok, det = True, ""
    for i,(x,y,w,h) in enumerate(rects):
        if x<0 or y<0 or x+w>12 or y+h>4: ok=False; det="oob %s" % ((x,y,w,h),); break
        for (x2,y2,w2,h2) in rects[i+1:]:
            if x < x2+w2 and x2 < x+w and y < y2+h2 and y2 < y+h: ok=False; det="overlap %s vs %s" % ((x,y,w,h),(x2,y2,w2,h2)); break
    check("ac_geometry_"+ident, ok, det or "%d keys no overlap, within 12x4" % len(rects))
    mt = sorted(k["key"]["press_actions"][0].get("identifier") for k in keys if k["key_type"]=="custom" and k["key"]["press_actions"][0].get("type")=="move_tab")
    check("ac_move_tabs_"+ident, mt==["agent_control_command","agent_control_prompt_draft","agent_control_quick"], "move_tabs=%s" % mt)
    # undo alternative: delete key left flick = replace_last_characters
    # whose table covers every text this tab can insert
    inserted = set()
    for k in keys:
        if k["key_type"]!="custom": continue
        for a in k["key"].get("press_actions",[]):
            if a.get("type")=="input" and a.get("text")!=" ": inserted.add(a["text"])
        for v in k["key"].get("variations",[]):
            for a in v["key"].get("press_actions",[]):
                if a.get("type")=="input": inserted.add(a["text"])
    undo_tables = [v["key"]["press_actions"][0]["table"] for k in keys if k["key_type"]=="custom" for v in k["key"].get("variations",[]) if v["key"]["press_actions"] and v["key"]["press_actions"][0].get("type")=="replace_last_characters"]
    check("ac_undo_"+ident, len(undo_tables)==1 and set(undo_tables[0].keys())==inserted and all(v=="" for v in undo_tables[0].values()), "inserted=%d table=%d" % (len(inserted), len(undo_tables[0]) if undo_tables else 0))
qtexts = set()
for k in acq["interface"]["keys"]:
    if k["key_type"]!="custom": continue
    for a in k["key"].get("press_actions",[]):
        if a.get("type")=="input": qtexts.add(a["text"])
    for v in k["key"].get("variations",[]):
        for a in v["key"].get("press_actions",[]):
            if a.get("type")=="input": qtexts.add(a["text"])
check("ac_quick_original5", all(t in qtexts for t in ACQ), "quick texts=%d" % len(qtexts))
ctexts = set()
for k in acc["interface"]["keys"]:
    if k["key_type"]!="custom": continue
    for a in k["key"].get("press_actions",[]):
        if a.get("type")=="input": ctexts.add(a["text"])
    for v in k["key"].get("variations",[]):
        for a in v["key"].get("press_actions",[]):
            if a.get("type")=="input": ctexts.add(a["text"])
check("ac_command_set", {"$", "/plan", "/review", "/fast", "/fork", "/compact"} <= ctexts, "commands=%s" % sorted(c for c in ctexts if c.startswith(("/", "$"))))
check("ac_prompt_draft_marker", acp["identifier"]=="agent_control_prompt_draft" and "\u4e0b\u66f8\u304d" in acp["metadata"]["display_name"])

# ---- direction labels (2026-12-19, user request 12:21): every custom key
# with flick variations carries a main_and_directions label whose directions
# match the variation labels, so azooKey shows the flick labels on the key face.
import glob as _glob
def _lab_text(lab):
    if not lab: return None
    return lab.get("text") if lab.get("type") == "text" else lab.get("main")
ok, det = True, ""
for _path in sorted(p for d in ("flick-qwerty", "gboard-copy", "ipad", "ofuzake", "japanese-flick", "agent-control") for p in _glob.glob(base + d + "/*.json")):
    _data = json.load(open(_path))
    for _t in (_data if isinstance(_data, list) else [_data]):
        for _k in _t["interface"]["keys"]:
            if _k.get("key_type") != "custom": continue
            _key = _k["key"]
            _vars = {v["direction"]: _lab_text(v["key"].get("design", {}).get("label")) for v in _key.get("variations", []) if v.get("type") == "flick_variation"}
            _vars = {d: t for d, t in _vars.items() if t}
            if not _vars: continue
            _lab = _key.get("design", {}).get("label", {})
            if _lab.get("type") != "main_and_directions" or _lab.get("directions") != _vars:
                ok = False; det += " %s/%s label=%s vars=%s" % (os.path.basename(_path), _t["identifier"], _lab, _vars)
check("direction_labels_all", ok, det or "all flick keys carry main_and_directions matching variation labels")

fails = [r for r in results if not r[1]]
print("SUMMARY:", "ALL PASS" if not fails else "%d FAIL" % len(fails))
sys.exit(1 if fails else 0)
