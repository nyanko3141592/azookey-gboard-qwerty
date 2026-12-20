"""Core logic for the azooKey Custard MCP server.

- build_custards(layout): declarative layout description -> Custard JSON dicts
- validate_custards(data): generic Stage 1 validation (structure / geometry /
  reference integrity), distilled from this repository's validate.py
- repo discovery + bundled keyboard listing for list_keyboards / get_keyboard

Custard format notes (see SPEC.md in the repository root, or the custard_spec
tool): grid_fit's "row_count" is the number of HORIZONTAL cells and
"column_count" is the number of VERTICAL cells. This module's declarative
schema uses the saner names "cols" (horizontal) and "rows" (vertical).
"""
import json
import os
from pathlib import Path

DIRECTIONS = ("top", "bottom", "left", "right")

LANGUAGES = {"ja_JP", "en_US", "el_GR", "none", "undefined"}
INPUT_STYLES = {"direct", "roman2kana"}
KEY_STYLES = {"tenkey_style", "pc_style"}
CUSTARD_VERSIONS = {"1.0", "1.1", "1.2"}
KEY_COLORS = {"normal", "special", "selected", "unimportant"}

SYSTEM_KEYS = {
    "change_keyboard",
    "enter",
    "upper_lower",
    "next_candidate",
    "flick_kogaki",
    "flick_kutoten",
    "flick_hira_tab",
    "flick_abc_tab",
    "flick_star123_tab",
}

SYSTEM_TABS = {
    "user_japanese",
    "user_english",
    "flick_japanese",
    "flick_english",
    "flick_numbersymbols",
    "qwerty_japanese",
    "qwerty_english",
    "qwerty_numbers",
    "qwerty_symbols",
    "last_tab",
    "clipboard_history_tab",
    "emoji_tab",
}

# action type -> required fields (beyond "type")
ACTION_FIELDS = {
    "input": ("text",),
    "direct_input": ("text",),
    "paste": (),
    "replace_default": ("replace_type",),
    "replace_last_characters": ("table",),
    "delete": ("count",),
    "smart_delete": (),
    "smart_delete_default": (),
    "select_candidate": ("selection",),
    "complete_character_form": ("forms",),
    "complete": (),
    "move_cursor": ("count",),
    "smart_move_cursor": (),
    "move_tab": ("tab_type", "identifier"),
    "enable_resizing_mode": (),
    "toggle_cursor_bar": (),
    "toggle_caps_lock_state": (),
    "toggle_tab_bar": (),
    "dismiss_keyboard": (),
    "launch_application": ("scheme_type", "target"),
}

KEYBOARD_DIRS = ("flick-qwerty", "gboard-copy", "ipad", "ofuzake",
                 "japanese-flick")


# --------------------------------------------------------------------------
# action construction
# --------------------------------------------------------------------------

def build_action(spec):
    """One action from a shorthand or a raw Custard action dict.

    Accepted forms:
      "text"                        -> {"type": "input", "text": "text"}
      {"input": "x"}                -> {"type": "input", "text": "x"}
      {"direct_input": "x"}         -> {"type": "direct_input", "text": "x"}
      {"move_cursor": -1}           -> {"type": "move_cursor", "count": -1}
      {"delete": 1}                 -> {"type": "delete", "count": 1}
      {"move_tab": "tab_id"}        -> custom move_tab
      {"move_tab": {"tab_type": "system", "identifier": "emoji_tab"}}
      {"replace_default": "dakuten"} -> {"type": "replace_default",
                                          "replace_type": "dakuten"}
      {"replace_default": {"replace_type": "default", "fallbacks": [...]}}
      {"type": "input", ...}        -> passed through unchanged (raw form)
    """
    if isinstance(spec, str):
        return {"type": "input", "text": spec}
    if not isinstance(spec, dict):
        raise ValueError(f"action must be a string or object, got {spec!r}")
    if "type" in spec:
        return dict(spec)
    if len(spec) != 1:
        raise ValueError(f"action shorthand must have exactly one key: {spec!r}")
    (kind, value), = spec.items()
    if kind in ("input", "direct_input"):
        return {"type": kind, "text": value}
    if kind in ("move_cursor", "delete"):
        return {"type": kind, "count": value}
    if kind == "move_tab":
        if isinstance(value, str):
            return {"type": "move_tab", "tab_type": "custom", "identifier": value}
        return {"type": "move_tab", **value}
    if kind == "replace_default":
        if isinstance(value, str):
            return {"type": "replace_default", "replace_type": value}
        if isinstance(value, dict):
            return {"type": "replace_default", **value}
        raise ValueError(f"replace_default shorthand needs a string or object: {spec!r}")
    if kind in ACTION_FIELDS:
        return {"type": kind}
    raise ValueError(f"unknown action shorthand: {kind!r}")


def build_actions(spec):
    if spec is None:
        return []
    if isinstance(spec, (str, dict)):
        return [build_action(spec)]
    return [build_action(a) for a in spec]


# --------------------------------------------------------------------------
# key construction
# --------------------------------------------------------------------------

def _flick_label_and_actions(fspec):
    """A flick spec -> (label, press_actions, longpress_start, longpress_repeat).

    label is a string (rendered as a text label) or a raw label object
    (a dict with "type", e.g. {"type": "system_image",
    "system_image": "xmark"}), passed through unchanged.
    """
    if isinstance(fspec, str):
        return fspec, [{"type": "input", "text": fspec}], [], []
    if not isinstance(fspec, dict):
        raise ValueError(f"flick spec must be a string or object: {fspec!r}")
    if "press" in fspec or "input" in fspec or "move_tab" in fspec:
        actions = build_actions(fspec.get("press", fspec.get("input", fspec.get("move_tab"))))
        label = fspec.get("label")
        if label is None:
            for a in actions:
                if a.get("type") in ("input", "direct_input"):
                    label = a["text"]
                    break
        return label or "", actions, build_actions(fspec.get("longpress")), \
            build_actions(fspec.get("longpress_repeat"))
    # raw variation key passthrough is not supported; treat dict as actions
    return fspec.get("label", ""), build_actions(fspec.get("actions")), [], []


def _longpress(spec):
    """longpress spec -> (start_actions, repeat_actions)."""
    if spec is None:
        return [], []
    if isinstance(spec, dict) and ("start" in spec or "repeat" in spec):
        return build_actions(spec.get("start")), build_actions(spec.get("repeat"))
    return build_actions(spec), []


def _label(spec, flick_labels):
    """Build the Custard label object for a custom key.

    spec forms:
      "A"                                        -> text label (or
        main_and_directions when flicks exist and label_style allows)
      {"main": "A", "sub": "@"}                  -> main_and_sub
      {"main": "A", "directions": {...}}         -> main_and_directions
      {"type": "text", "text": "A"}              -> raw passthrough
    """
    if isinstance(spec, dict) and "type" in spec:
        return dict(spec)
    if isinstance(spec, dict):
        main = spec.get("main", "")
        if "directions" in spec:
            return {"type": "main_and_directions", "main": main,
                    "directions": dict(spec["directions"])}
        if "sub" in spec:
            return {"type": "main_and_sub", "main": main, "sub": spec["sub"]}
        return {"type": "text", "text": main}
    main = str(spec)
    if flick_labels:
        dirs = {d: t for d, t in flick_labels.items() if t}
        if dirs:
            return {"type": "main_and_directions", "main": main, "directions": dirs}
    return {"type": "text", "text": main}


def build_key(kspec, x, y):
    """Build one Custard key entry from a declarative key spec."""
    width = int(kspec.get("width", 1))
    height = int(kspec.get("height", 1))
    specifier = {"x": int(kspec.get("x", x)), "y": int(kspec.get("y", y)),
                 "width": width, "height": height}
    if "system" in kspec:
        stype = kspec["system"]
        if stype not in SYSTEM_KEYS:
            raise ValueError(f"unknown system key type: {stype!r}")
        return {"specifier_type": "grid_fit", "specifier": specifier,
                "key_type": "system", "key": {"type": stype}}

    flicks = kspec.get("flick") or {}
    flick_labels = {}
    variations = []
    for direction in DIRECTIONS:
        if direction not in flicks:
            continue
        flabel, factions, flong, flong_repeat = _flick_label_and_actions(flicks[direction])
        if isinstance(flabel, dict):
            vlabel = dict(flabel)
            flick_labels[direction] = flabel.get("text") or flabel.get("main") or ""
        else:
            vlabel = {"type": "text", "text": flabel}
            flick_labels[direction] = flabel
        vdesign = {"label": vlabel}
        fspec = flicks[direction]
        if isinstance(fspec, dict) and "color" in fspec:
            vdesign["color"] = fspec["color"]
        vkey = {
            "design": vdesign,
            "press_actions": factions,
            "longpress_actions": {"start": flong, "repeat": flong_repeat},
        }
        variations.append({"type": "flick_variation", "direction": direction, "key": vkey})

    if "press" in kspec:
        press = build_actions(kspec["press"])
    elif "input" in kspec:
        press = build_actions(kspec["input"])
    elif "move_tab" in kspec:
        press = build_actions({"move_tab": kspec["move_tab"]})
    elif "actions" in kspec:
        press = build_actions(kspec["actions"])
    else:
        label = kspec.get("label", "")
        main = label.get("main", "") if isinstance(label, dict) else str(label)
        press = [{"type": "input", "text": main}] if main else []

    lp_start, lp_repeat = _longpress(kspec.get("longpress"))
    if "longpress_repeat" in kspec:
        lp_repeat = build_actions(kspec["longpress_repeat"])

    key = {
        "design": {"label": _label(kspec.get("label", ""), flick_labels),
                   "color": kspec.get("color", "normal")},
        "press_actions": press,
        "longpress_actions": {"start": lp_start, "repeat": lp_repeat},
        "variations": variations,
    }
    return {"specifier_type": "grid_fit", "specifier": specifier,
            "key_type": "custom", "key": key}


def build_tab(tspec):
    identifier = tspec["identifier"]
    grid = tspec.get("grid") or {}
    cols = int(grid.get("cols", tspec.get("cols", 20)))
    rows = int(grid.get("rows", tspec.get("rows", 5)))
    keys = []
    for y, row in enumerate(tspec.get("rows") or []):
        x = 0
        for kspec in row:
            if isinstance(kspec, dict) and "gap" in kspec:
                x += int(kspec["gap"])
                continue
            key = build_key(kspec, x, y)
            keys.append(key)
            x = key["specifier"]["x"] + key["specifier"]["width"]
    for kspec in tspec.get("keys") or []:
        keys.append(build_key(kspec, kspec.get("x", 0), kspec.get("y", 0)))
    return {
        "identifier": identifier,
        "language": tspec.get("language", "en_US"),
        "input_style": tspec.get("input_style", "direct"),
        "metadata": {
            "custard_version": tspec.get("custard_version", "1.0"),
            "display_name": tspec.get("display_name", identifier),
        },
        "interface": {
            "key_layout": {"type": "grid_fit", "row_count": cols, "column_count": rows},
            "key_style": tspec.get("key_style", "tenkey_style"),
            "keys": keys,
        },
    }


def build_custards(layout):
    """layout: {"tabs": [tab spec, ...]} -> list of Custard dicts."""
    tabs = layout.get("tabs")
    if not tabs:
        raise ValueError("layout must contain a non-empty 'tabs' list")
    return [build_tab(t) for t in tabs]


# --------------------------------------------------------------------------
# Stage 1 validation (generic; distilled from this repo's validate.py)
# --------------------------------------------------------------------------

def _check_actions(actions, where, errors, move_tab_refs):
    if not isinstance(actions, list):
        errors.append(f"{where}: actions must be a list")
        return
    for a in actions:
        if not isinstance(a, dict) or "type" not in a:
            errors.append(f"{where}: action without type: {a!r}")
            continue
        atype = a["type"]
        if atype not in ACTION_FIELDS:
            errors.append(f"{where}: unknown action type {atype!r}")
            continue
        for field in ACTION_FIELDS[atype]:
            if field not in a:
                errors.append(f"{where}: action {atype} missing field {field!r}")
        if atype == "move_tab":
            move_tab_refs.append((where, a.get("tab_type"), a.get("identifier")))


def _check_key(key_obj, where, errors, move_tab_refs):
    design = key_obj.get("design") or {}
    label = design.get("label") or {}
    ltype = label.get("type")
    if ltype == "text":
        if "text" not in label:
            errors.append(f"{where}: text label without text")
    elif ltype == "main_and_sub":
        if "main" not in label or "sub" not in label:
            errors.append(f"{where}: main_and_sub label needs main and sub")
    elif ltype == "main_and_directions":
        if "main" not in label:
            errors.append(f"{where}: main_and_directions label without main")
        for d in (label.get("directions") or {}):
            if d not in DIRECTIONS:
                errors.append(f"{where}: label direction {d!r} is not one of {DIRECTIONS}")
    elif ltype == "system_image":
        if "system_image" not in label:
            errors.append(f"{where}: system_image label without system_image")
    else:
        errors.append(f"{where}: unknown label type {ltype!r}")
    if design.get("color", "normal") not in KEY_COLORS:
        errors.append(f"{where}: unknown key color {design.get('color')!r}")
    _check_actions(key_obj.get("press_actions"), where + ".press", errors, move_tab_refs)
    lp = key_obj.get("longpress_actions") or {}
    _check_actions(lp.get("start"), where + ".longpress.start", errors, move_tab_refs)
    _check_actions(lp.get("repeat"), where + ".longpress.repeat", errors, move_tab_refs)
    seen_dirs = set()
    for v in key_obj.get("variations") or []:
        vtype = v.get("type")
        if vtype == "flick_variation":
            d = v.get("direction")
            if d not in DIRECTIONS:
                errors.append(f"{where}: flick_variation with bad direction {d!r}")
            if d in seen_dirs:
                errors.append(f"{where}: duplicate flick_variation for {d!r}")
            seen_dirs.add(d)
            _check_key(v.get("key") or {}, f"{where}.flick[{d}]", errors, move_tab_refs)
        elif vtype == "longpress_variation":
            _check_key(v.get("key") or {}, f"{where}.longpress_variation", errors, move_tab_refs)
        else:
            errors.append(f"{where}: unknown variation type {vtype!r}")


def validate_custards(data, known_identifiers=None):
    """Generic Stage 1 validation.

    known_identifiers: extra tab identifiers that move_tab custom targets may
    legitimately point at (e.g. the bundled keyboards of this repository).
    Returns {"ok", "errors", "warnings", "tabs": [{identifier, display_name, keys}]}.
    """
    errors, warnings = [], []
    if isinstance(data, dict):
        tabs = [data]
    elif isinstance(data, list):
        tabs = data
    else:
        return {"ok": False, "errors": ["top level must be a Custard object or a list of them"],
                "warnings": [], "tabs": []}
    identifiers = set()
    summaries = []
    move_tab_refs = []
    for i, tab in enumerate(tabs):
        where = f"tab[{i}]"
        if not isinstance(tab, dict):
            errors.append(f"{where}: not an object")
            continue
        ident = tab.get("identifier")
        if not ident or not isinstance(ident, str):
            errors.append(f"{where}: missing identifier")
            ident = f"tab[{i}]"
        where = f"tab[{ident}]"
        if ident in identifiers:
            errors.append(f"{where}: duplicate identifier")
        identifiers.add(ident)
        if tab.get("language") not in LANGUAGES:
            errors.append(f"{where}: language {tab.get('language')!r} not in {sorted(LANGUAGES)}")
        if tab.get("input_style") not in INPUT_STYLES:
            errors.append(f"{where}: input_style {tab.get('input_style')!r} not in {sorted(INPUT_STYLES)}")
        meta = tab.get("metadata") or {}
        if meta.get("custard_version") not in CUSTARD_VERSIONS:
            errors.append(f"{where}: custard_version {meta.get('custard_version')!r} not supported")
        if not meta.get("display_name"):
            warnings.append(f"{where}: metadata.display_name is empty")
        iface = tab.get("interface") or {}
        style = iface.get("key_style")
        if style not in KEY_STYLES:
            errors.append(f"{where}: key_style {style!r} not in {sorted(KEY_STYLES)}")
        layout = iface.get("key_layout") or {}
        if layout.get("type") != "grid_fit":
            errors.append(f"{where}: only grid_fit key_layout is supported by this validator")
            cols = rows = 0
        else:
            cols = layout.get("row_count", 0)     # horizontal cells
            rows = layout.get("column_count", 0)  # vertical cells
            if not (isinstance(cols, int) and cols > 0 and isinstance(rows, int) and rows > 0):
                errors.append(f"{where}: grid_fit row_count/column_count must be positive integers")
        keys = iface.get("keys") or []
        rects = []
        has_flick = False
        for j, k in enumerate(keys):
            kwhere = f"{where}.key[{j}]"
            if k.get("specifier_type") != "grid_fit":
                errors.append(f"{kwhere}: specifier_type must be grid_fit")
            spec = k.get("specifier") or {}
            try:
                x, y, w, h = (int(spec["x"]), int(spec["y"]),
                              int(spec["width"]), int(spec["height"]))
            except Exception:
                errors.append(f"{kwhere}: specifier needs integer x/y/width/height")
                continue
            if w < 1 or h < 1:
                errors.append(f"{kwhere}: width/height must be >= 1")
            if x < 0 or y < 0 or x + w > cols or y + h > rows:
                errors.append(f"{kwhere}: rect {(x, y, w, h)} outside grid {cols}x{rows}")
            for (ox, oy, ow, oh) in rects:
                if x < ox + ow and ox < x + w and y < oy + oh and oy < y + h:
                    errors.append(f"{kwhere}: rect {(x, y, w, h)} overlaps {(ox, oy, ow, oh)}")
            rects.append((x, y, w, h))
            ktype = k.get("key_type")
            if ktype == "system":
                stype = (k.get("key") or {}).get("type")
                if stype not in SYSTEM_KEYS:
                    errors.append(f"{kwhere}: unknown system key type {stype!r}")
            elif ktype == "custom":
                _check_key(k.get("key") or {}, kwhere, errors, move_tab_refs)
                for v in (k.get("key") or {}).get("variations") or []:
                    if v.get("type") == "flick_variation":
                        has_flick = True
            else:
                errors.append(f"{kwhere}: key_type must be custom or system, got {ktype!r}")
        if style == "pc_style" and has_flick:
            warnings.append(
                f"{where}: key_style is pc_style but the tab uses flick_variation; "
                "CustardKit ignores flick_variation in pc_style, so the flicks will not fire. "
                "Use tenkey_style if you need flicks.")
        summaries.append({"identifier": ident,
                          "display_name": meta.get("display_name", ""),
                          "keys": len(keys)})
    known = set(known_identifiers or ()) | identifiers
    for where, tab_type, target in move_tab_refs:
        if tab_type == "custom":
            if target not in known:
                errors.append(f"{where}: move_tab custom target {target!r} is not a tab in "
                              "this document and not a bundled keyboard tab")
        elif tab_type == "system":
            if target not in SYSTEM_TABS:
                errors.append(f"{where}: move_tab system target {target!r} is not a known system tab")
        else:
            errors.append(f"{where}: move_tab tab_type must be custom or system, got {tab_type!r}")
    return {"ok": not errors, "errors": errors, "warnings": warnings, "tabs": summaries}


# --------------------------------------------------------------------------
# repository discovery / bundled keyboards
# --------------------------------------------------------------------------

def find_repo_root():
    """Locate the azookey-gboard-qwerty repository root, or None.

    Order: $AZOOKEY_CUSTARD_REPO, ancestors of this package (the server lives
    in <repo>/mcp-server/), then the current working directory's ancestors.
    """
    candidates = []
    env = os.environ.get("AZOOKEY_CUSTARD_REPO")
    if env:
        candidates.append(Path(env))
    here = Path(__file__).resolve()
    candidates.extend(here.parents)
    candidates.append(Path.cwd())
    candidates.extend(Path.cwd().parents)
    for cand in candidates:
        if (cand / "flick-qwerty").is_dir() and (cand / "ofuzake").is_dir():
            return cand
    return None


def bundled_data_root():
    """Keyboards shipped inside the MCP package itself.

    tools/sync_bundled_keyboards.py copies the repository's keyboard JSONs
    into azookey_custard_mcp/keyboards/ (same directory layout), so a
    standalone install (e.g. via uvx, with no repository checkout) can still
    serve them. Returns that directory, or None when no copies are present.
    """
    cand = Path(__file__).resolve().parent / "keyboards"
    if cand.is_dir() and any((cand / d).is_dir() for d in KEYBOARD_DIRS):
        return cand
    return None


def keyboards_root():
    """Root that bundled-keyboard lookups (list / get / identifiers) read from.

    Order: the repository checkout ($AZOOKEY_CUSTARD_REPO or auto-detected)
    takes precedence, so a checkout always serves its live files; otherwise
    fall back to the copies bundled inside the MCP package.
    """
    repo = find_repo_root()
    if repo is not None:
        return repo
    return bundled_data_root()


def bundled_files(root):
    """Combined + individual Custard JSON files of the bundled keyboards."""
    out = []
    for dirname in KEYBOARD_DIRS:
        folder = root / dirname
        if not folder.is_dir():
            continue
        for path in sorted(folder.glob("*.json")):
            out.append((dirname, path))
    return out


def bundled_identifiers(root):
    ids = set()
    if root is None:
        return ids
    for _dirname, path in bundled_files(root):
        try:
            data = json.loads(path.read_text(encoding="utf-8"))
        except Exception:
            continue
        for tab in (data if isinstance(data, list) else [data]):
            if isinstance(tab, dict) and tab.get("identifier"):
                ids.add(tab["identifier"])
    return ids


def list_bundled(root):
    result = []
    for dirname, path in bundled_files(root):
        try:
            data = json.loads(path.read_text(encoding="utf-8"))
        except Exception as exc:
            result.append({"file": f"{dirname}/{path.name}", "error": str(exc)})
            continue
        tabs = data if isinstance(data, list) else [data]
        result.append({
            "file": f"{dirname}/{path.name}",
            "group": dirname,
            "tabs": [{"identifier": t.get("identifier"),
                      "display_name": (t.get("metadata") or {}).get("display_name", ""),
                      "keys": len((t.get("interface") or {}).get("keys") or [])}
                     for t in tabs if isinstance(t, dict)],
        })
    return result


def get_bundled(root, name):
    """Find a bundled tab by identifier, or a whole file by file stem/name."""
    for _dirname, path in bundled_files(root):
        if name in (path.name, path.stem):
            return path.read_text(encoding="utf-8")
    for _dirname, path in bundled_files(root):
        try:
            data = json.loads(path.read_text(encoding="utf-8"))
        except Exception:
            continue
        for tab in (data if isinstance(data, list) else [data]):
            if isinstance(tab, dict) and tab.get("identifier") == name:
                return json.dumps(tab, ensure_ascii=False, indent=2)
    return None
