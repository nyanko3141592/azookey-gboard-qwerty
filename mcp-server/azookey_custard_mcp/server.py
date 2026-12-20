"""azooKey Custard MCP server (FastMCP, stdio).

Tools:
  generate_keyboard  declarative layout -> Custard JSON
  validate_custard   Stage 1 (pure Python) + Stage 2 (CustardKit decode)
  render_preview     Custard JSON -> layout preview PNG image(s)
  list_keyboards     bundled keyboards (repo checkout, or package data)
  get_keyboard       one bundled keyboard file / tab as JSON text
  custard_spec       distilled Custard specification notes

Environment variables:
  AZOOKEY_CUSTARD_REPO       path to the azookey-gboard-qwerty repository
                             (auto-detected when the server lives in the repo;
                             when a checkout is found, list/get read its live
                             files, otherwise the package's bundled copies)
  AZOOKEY_CUSTARD_VALIDATOR  path to the custard-validate binary (Stage 2);
                             auto-detected under <repo>/tools/CustardValidator
  AZOOKEY_CUSTARD_FONT       font file for render_preview
"""
import json
import os
import subprocess
import tempfile
from pathlib import Path

from mcp.server.fastmcp import FastMCP, Image

from . import custard as cz
from .render import render_png_bytes
from .spec import SPEC_TEXT

mcp = FastMCP("azookey-custard")


def _parse_custard(custard_json):
    if isinstance(custard_json, (dict, list)):
        return custard_json
    return json.loads(custard_json)


def _repo_root():
    return cz.find_repo_root()


def _known_ids():
    return cz.bundled_identifiers(cz.keyboards_root())


def _stage2(data):
    """CustardKit decode check. Returns {status, detail}."""
    binary = os.environ.get("AZOOKEY_CUSTARD_VALIDATOR")
    if not binary:
        root = _repo_root()
        if root is not None:
            cand = root / "tools" / "CustardValidator" / ".build" / "release" / "custard-validate"
            if cand.is_file() and os.access(cand, os.X_OK):
                binary = str(cand)
    if not binary:
        return {"status": "skipped",
                "detail": "custard-validate binary not found (Stage 2 needs the Swift "
                          "toolchain and the CustardValidator build from "
                          "tools/CustardValidator; set AZOOKEY_CUSTARD_VALIDATOR). "
                          "Stage 1 result only."}
    with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False,
                                     encoding="utf-8") as fh:
        json.dump(data, fh, ensure_ascii=False)
        tmp = fh.name
    try:
        proc = subprocess.run([binary, tmp], capture_output=True, text=True, timeout=120)
    except Exception as exc:  # pragma: no cover
        return {"status": "skipped", "detail": f"could not run validator: {exc}"}
    finally:
        os.unlink(tmp)
    out = (proc.stdout or "") + (proc.stderr or "")
    if proc.returncode == 0:
        lines = [ln for ln in out.splitlines() if ln.strip()]
        return {"status": "passed", "detail": lines[-1] if lines else "decode OK"}
    return {"status": "failed", "detail": out.strip()[:2000]}


@mcp.tool()
def generate_keyboard(layout: dict, save_to: str | None = None) -> dict:
    """Generate azooKey Custard JSON (custard_version 1.0) from a declarative layout.

    Layout schema:
      {"tabs": [tab, ...]}
    Tab:
      identifier (required), display_name, language (ja_JP/en_US/none, default en_US),
      input_style (roman2kana/direct, default direct),
      key_style (tenkey_style default; pc_style ignores flicks!),
      grid: {"cols": 20, "rows": 5}   (cols = horizontal cells, rows = vertical),
      rows: [[key, ...], ...]         (keys flow left to right; widths accumulate;
                                       {"gap": n} leaves n empty cells;
                                       a key may pin itself with explicit x/y),
      keys: [key, ...]                (alternative: fully explicit placement)
    Key (custom):
      label: "A" | {"main": "A", "sub": "@"} |
             {"main": "A", "directions": {"top": "@", ...}} | raw label object.
             With flicks and a plain string label, the label automatically becomes
             main_and_directions showing the flick texts on the key face.
      input: "a"                      (press = input shorthand)
      press: [action, ...]            (overrides input; actions are raw Custard
                                       action objects or shorthands: "text",
                                       {"input": "x"}, {"move_cursor": -1},
                                       {"delete": 1}, {"move_tab": "tab_id"})
      move_tab: "tab_id" | {"tab_type": "system", "identifier": "emoji_tab"}
      flick: {"top": "q" | {"input": "q", "label": "Q"}, "bottom": ..., ...}
             A flick target may also be {"press": [action, ...],
             "label": "x" | {"type": "system_image", "system_image": "xmark"},
             "longpress": [...], "longpress_repeat": [...]} -- the object
             form of "label" is passed through as the variation key's raw
             label, and longpress_repeat fills the variation's
             longpress_actions.repeat (e.g. a cursor flick that keeps
             moving while held).
      longpress: "@" | [action, ...] | {"start": [...], "repeat": [...]}
      longpress_repeat: [action, ...]
      Action shorthands also include {"replace_default": "default" |
      "dakuten" | "handakuten" | "kogaki"} (or the object form
      {"replace_default": {"replace_type": ..., "fallbacks": [...]}}):
      azooKey's dakuten / handakuten / small-kana toggle for kana keys.
      width / height (cells, default 1), color (normal/special/selected/unimportant)
    Key (system): {"system": "upper_lower"|"enter"|"next_candidate"|..., "width": n}
      System keys cannot have flicks or long-press actions.
    Compound actions are just lists, e.g. a bracket-pair key:
      {"label": "（）", "press": [{"input": "（）"}, {"move_cursor": -1}],
       "flick": {"left": "（", "right": "）"}}
    If save_to is given, the combined JSON is also written to that path
    (relative paths resolve against the repository root when detected).
    The generated document is run through Stage 1 validation before returning.
    """
    custards = cz.build_custards(layout)
    validation = cz.validate_custards(custards, known_identifiers=_known_ids())
    result = {
        "json": json.dumps(custards, ensure_ascii=False, indent=2),
        "tabs": validation["tabs"],
        "validation": {"stage1_ok": validation["ok"],
                       "errors": validation["errors"],
                       "warnings": validation["warnings"]},
    }
    if save_to:
        path = Path(save_to)
        if not path.is_absolute():
            root = _repo_root()
            if root is not None:
                path = root / path
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(result["json"] + "\n", encoding="utf-8")
        result["saved_to"] = str(path)
    return result


@mcp.tool()
def validate_custard(custard_json: str) -> dict:
    """Validate Custard JSON (a single tab object or a combined list of tabs).

    Stage 1 (always): structure, geometry (bounds/overlap), label and action
    shapes, and reference integrity (move_tab custom targets must exist in the
    document or in the bundled keyboards). Also warns when a tab uses
    flick_variation under pc_style, where flicks are ignored.
    Stage 2 (when available): decode with CustardKit's own Codable Custard type
    via the custard-validate binary (Swift). When the binary/toolchain is not
    available, stage2.status is "skipped" and the Stage 1 result stands.
    """
    data = _parse_custard(custard_json)
    stage1 = cz.validate_custards(data, known_identifiers=_known_ids())
    stage2 = _stage2(data)
    ok = stage1["ok"] and stage2["status"] != "failed"
    return {"ok": ok,
            "stage1": {"ok": stage1["ok"], "errors": stage1["errors"],
                       "warnings": stage1["warnings"], "tabs": stage1["tabs"]},
            "stage2": stage2}


@mcp.tool()
def render_preview(custard_json: str, identifier: str | None = None) -> list:
    """Render layout preview PNG(s) from Custard JSON.

    Renders the tab with the given identifier, or every tab in the document
    (max 8). Returns image content plus a short text summary. The preview is a
    layout diagram computed from the JSON geometry (main label centered, flick
    assignments as small labels in the flick direction, long-press assignment
    in the corner) — not a device screenshot.
    """
    data = _parse_custard(custard_json)
    tabs = data if isinstance(data, list) else [data]
    if identifier:
        tabs = [t for t in tabs if t.get("identifier") == identifier]
        if not tabs:
            return [f"no tab with identifier {identifier!r} in the document"]
    out = []
    for tab in tabs[:8]:
        png = render_png_bytes(tab)
        out.append(Image(data=png, format="png"))
        out.append(f"{tab.get('identifier')}: "
                   f"{(tab.get('metadata') or {}).get('display_name', '')} "
                   f"({len((tab.get('interface') or {}).get('keys') or [])} keys)")
    if len(tabs) > 8:
        out.append(f"... and {len(tabs) - 8} more tabs (pass identifier to select one)")
    return out


@mcp.tool()
def list_keyboards() -> dict:
    """List the bundled keyboards (azookey-gboard-qwerty): flick-qwerty
    (phone), gboard-copy, iPad, iPad Arc, ofuzake and japanese-flick
    (kana tenkey, phone + iPad split), with each file's tabs
    (identifier, display name, key count). Use get_keyboard to fetch one as
    a worked example / template.

    The keyboards are read from the repository checkout when one is found
    ($AZOOKEY_CUSTARD_REPO or auto-detected), and otherwise from the copies
    bundled inside this package, so this also works in standalone (uvx)
    installs. The result's "source" field says which was used.
    """
    root = cz.keyboards_root()
    if root is None:
        return {"error": "no bundled keyboards found (no repository checkout "
                         "and no package data); set AZOOKEY_CUSTARD_REPO",
                "keyboards": []}
    repo = _repo_root()
    source = "repository" if repo is not None and root == repo else "bundled"
    return {"source": source, "root": str(root),
            "keyboards": cz.list_bundled(root)}


@mcp.tool()
def get_keyboard(name: str) -> str:
    """Return a bundled keyboard as JSON text.

    name may be a file name (e.g. "flick-qwerty.json"), a file stem
    (e.g. "flick-qwerty-jp"), or a tab identifier (e.g. "flick_qwerty_jp",
    which returns just that tab). Useful as a real-world example or template
    before calling generate_keyboard. Reads from the repository checkout
    when available, otherwise from the copies bundled in this package."""
    root = cz.keyboards_root()
    if root is None:
        return "error: no bundled keyboards found; set AZOOKEY_CUSTARD_REPO"
    found = cz.get_bundled(root, name)
    if found is None:
        return f"error: no bundled keyboard or tab named {name!r}; call list_keyboards"
    return found


@mcp.tool()
def custard_spec() -> str:
    """Distilled azooKey Custard specification notes (Japanese): format
    structure, the grid_fit row_count/column_count naming trap, why flicks
    require tenkey_style, system keys and their limits, the action vocabulary
    (including compound actions such as input + move_cursor), label styles
    (text / main_and_sub / main_and_directions), and what cannot be reproduced
    from Gboard. Read this before designing a keyboard."""
    return SPEC_TEXT


def main():
    mcp.run()


if __name__ == "__main__":
    main()
