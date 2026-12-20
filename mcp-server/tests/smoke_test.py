#!/usr/bin/env python3
"""End-to-end smoke test for the azooKey Custard MCP server.

Starts the server over stdio with the MCP Python client and calls every tool
once, including the generate -> validate -> render round trip.

Usage:
    uv run python tests/smoke_test.py [path-to-server-command...]
Default server command: this package's console script via `uv run`.
"""
import asyncio
import json
import sys

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

LAYOUT = {
    "tabs": [
        {
            "identifier": "smoke_main",
            "display_name": "Smoke Main",
            "language": "en_US",
            "input_style": "direct",
            "grid": {"cols": 20, "rows": 2},
            "rows": [
                [
                    {"label": "Q", "input": "q", "width": 2,
                     "flick": {"top": "1", "bottom": "!"},
                     "longpress": "1"},
                    {"label": "W", "input": "w", "width": 2,
                     "flick": {"top": "2"}, "longpress": "@"},
                    {"label": "（）", "width": 3,
                     "press": [{"input": "（）"}, {"move_cursor": -1}],
                     "flick": {"left": "（", "right": "）"}},
                    {"gap": 7},
                    {"label": "?123", "width": 3, "color": "special",
                     "move_tab": "smoke_sym"},
                    {"system": "enter", "width": 3},
                ],
                [
                    {"system": "upper_lower", "width": 3},
                    {"label": " ", "width": 14, "press": [{"input": " "}],
                     "flick": {"left": {"press": [{"move_cursor": -1}], "label": "◀"},
                               "right": {"press": [{"move_cursor": 1}], "label": "▶"}},
                     "longpress": [{"type": "toggle_cursor_bar"}]},
                    {"label": "⌫", "width": 3, "press": [{"delete": 1}],
                     "longpress_repeat": [{"delete": 1}]},
                ],
            ],
        },
        {
            "identifier": "smoke_sym",
            "display_name": "Smoke Sym",
            "language": "none",
            "input_style": "direct",
            "grid": {"cols": 20, "rows": 2},
            "rows": [
                [{"label": "@", "width": 2}, {"label": "#", "width": 2},
                 {"label": "ABC", "width": 4, "color": "special",
                  "move_tab": "smoke_main"},
                 {"gap": 9}, {"system": "enter", "width": 3}],
                [{"label": ",", "width": 2},
                 {"label": " ", "width": 15, "press": [{"input": " "}]},
                 {"label": ".", "width": 3}],
            ],
        },
    ]
}


def _text(result):
    return "".join(getattr(c, "text", "") for c in result.content)


def _kana(center, left, top, right, bottom=None):
    flick = {"left": left, "top": top, "right": right}
    if bottom is not None:
        flick["bottom"] = bottom
    return {"label": center, "flick": flick}


# The bundled japanese_flick_phone tab, expressed in the declarative
# layout schema. The smoke test asserts that generate_keyboard reproduces
# the bundled tab exactly (modulo key / variation ordering), which pins
# the schema's expressiveness for kana flick keyboards: flick system
# keys, a system_image key face (delete), a flick target with a raw
# system_image label and longpress_repeat (delete / space flicks).
KANA_LAYOUT = {
    "tabs": [
        {
            "identifier": "japanese_flick_phone",
            "display_name": "日本語フリック",
            "language": "ja_JP",
            "input_style": "direct",
            "grid": {"cols": 5, "rows": 4},
            "rows": [
                [
                    {"system": "flick_star123_tab"},
                    _kana("あ", "い", "う", "え", "お"),
                    _kana("か", "き", "く", "け", "こ"),
                    _kana("さ", "し", "す", "せ", "そ"),
                    {"label": {"type": "system_image",
                               "system_image": "delete.left"},
                     "color": "special",
                     "press": [{"delete": 1}],
                     "longpress_repeat": [{"delete": 1}],
                     "flick": {"left": {
                         "press": [{"type": "smart_delete_default"}],
                         "label": {"type": "system_image",
                                   "system_image": "xmark"}}}},
                ],
                [
                    {"system": "flick_abc_tab"},
                    _kana("た", "ち", "つ", "て", "と"),
                    _kana("な", "に", "ぬ", "ね", "の"),
                    _kana("は", "ひ", "ふ", "へ", "ほ"),
                    {"label": "空白", "color": "special",
                     "press": [{"input": " "}],
                     "longpress": [{"type": "toggle_cursor_bar"}],
                     "flick": {
                         "left": {"press": [{"move_cursor": -1}],
                                  "label": "←",
                                  "longpress_repeat": [{"move_cursor": -1}]},
                         "top": {"input": "　", "label": "全角"},
                         "bottom": {"input": "\t", "label": "tab"}}},
                ],
                [
                    {"system": "flick_hira_tab"},
                    _kana("ま", "み", "む", "め", "も"),
                    _kana("や", "「", "ゆ", "」", "よ"),
                    _kana("ら", "り", "る", "れ", "ろ"),
                    {"system": "enter", "height": 2},
                ],
                [
                    {"system": "change_keyboard"},
                    {"system": "flick_kogaki"},
                    _kana("わ", "を", "ん", "ー"),
                    {"system": "flick_kutoten"},
                ],
            ],
        },
        {
            # Exercises the replace_default shorthand (dakuten toggle).
            "identifier": "smoke_kana_extra",
            "display_name": "Smoke Kana Extra",
            "language": "ja_JP",
            "input_style": "direct",
            "grid": {"cols": 5, "rows": 1},
            "rows": [
                [
                    {"label": "小ﾞﾟ", "width": 2, "color": "special",
                     "press": [{"replace_default": "default"}]},
                    {"label": "濁", "width": 2, "color": "special",
                     "press": [{"replace_default": {
                         "replace_type": "dakuten",
                         "fallbacks": ["handakuten"]}}]},
                ],
            ],
        },
    ]
}


def _canonical(tab):
    tab = json.loads(json.dumps(tab, ensure_ascii=False))
    keys = tab["interface"]["keys"]
    for k in keys:
        if k["key_type"] == "custom":
            k["key"]["variations"] = sorted(
                k["key"].get("variations", []),
                key=lambda v: v.get("direction", ""))
    tab["interface"]["keys"] = sorted(
        keys, key=lambda k: (k["specifier"]["y"], k["specifier"]["x"]))
    return tab


async def main():
    if len(sys.argv) > 1:
        command, args = sys.argv[1], sys.argv[2:]
    else:
        command, args = "uv", ["run", "azookey-custard-mcp"]
    params = StdioServerParameters(command=command, args=args)
    async with stdio_client(params) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()
            tools = await session.list_tools()
            names = [t.name for t in tools.tools]
            print("tools:", names)
            for expected in ("generate_keyboard", "validate_custard", "render_preview",
                             "list_keyboards", "get_keyboard", "custard_spec"):
                assert expected in names, f"missing tool {expected}"

            spec = await session.call_tool("custard_spec", {})
            assert "tenkey_style" in _text(spec)
            print("custard_spec: OK (%d chars)" % len(_text(spec)))

            gen = await session.call_tool("generate_keyboard", {"layout": LAYOUT})
            payload = json.loads(_text(gen))
            assert payload["validation"]["stage1_ok"], payload["validation"]
            doc = payload["json"]
            tabs = json.loads(doc)
            assert [t["identifier"] for t in tabs] == ["smoke_main", "smoke_sym"]
            pair = [k for k in tabs[0]["interface"]["keys"]
                    if k["specifier"]["x"] == 4][0]
            assert pair["key"]["press_actions"] == [
                {"type": "input", "text": "（）"},
                {"type": "move_cursor", "count": -1}], pair
            print("generate_keyboard: OK (stage1 validation passed)")

            val = await session.call_tool("validate_custard", {"custard_json": doc})
            vpayload = json.loads(_text(val))
            print("validate_custard: stage1 ok=%s, stage2=%s"
                  % (vpayload["stage1"]["ok"], vpayload["stage2"]["status"]))
            assert vpayload["stage1"]["ok"]

            ren = await session.call_tool("render_preview",
                                          {"custard_json": doc, "identifier": "smoke_main"})
            kinds = [type(c).__name__ for c in ren.content]
            assert "ImageContent" in kinds, kinds
            print("render_preview: OK (content types: %s)" % kinds)

            lst = await session.call_tool("list_keyboards", {})
            ldata = json.loads(_text(lst))
            groups = {kb["group"] for kb in ldata["keyboards"]}
            assert {"flick-qwerty", "gboard-copy", "ipad", "ofuzake",
                    "japanese-flick"} <= groups, groups
            unique_tabs = {t["identifier"] for kb in ldata["keyboards"]
                           for t in kb["tabs"]}
            print("list_keyboards: OK (%d files, source=%s, %d unique tabs)"
                  % (len(ldata["keyboards"]), ldata.get("source"), len(unique_tabs)))
            assert len(unique_tabs) == 24, sorted(unique_tabs)

            got = await session.call_tool("get_keyboard", {"name": "ofuzake_jp"})
            gtext = _text(got)
            assert "ofuzake_jp" in gtext
            print("get_keyboard: OK (%d chars)" % len(gtext))

            arc = await session.call_tool(
                "get_keyboard", {"name": "flick-qwerty-ipad-arc.json"})
            assert "flick_qwerty_ipad_arc_jp" in _text(arc)
            print("get_keyboard (iPad Arc combined file): OK")

            kgen = await session.call_tool(
                "generate_keyboard", {"layout": KANA_LAYOUT})
            kpayload = json.loads(_text(kgen))
            assert kpayload["validation"]["stage1_ok"], kpayload["validation"]
            ktabs = json.loads(kpayload["json"])
            extra = [k for k in ktabs[1]["interface"]["keys"]]
            assert extra[0]["key"]["press_actions"] == [
                {"type": "replace_default", "replace_type": "default"}], extra
            assert extra[1]["key"]["press_actions"] == [
                {"type": "replace_default", "replace_type": "dakuten",
                 "fallbacks": ["handakuten"]}], extra
            bundled = await session.call_tool(
                "get_keyboard", {"name": "japanese_flick_phone"})
            btab = json.loads(_text(bundled))
            assert _canonical(ktabs[0]) == _canonical(btab), \
                "generate_keyboard does not reproduce japanese_flick_phone"
            print("generate_keyboard (kana flick phone == bundled tab, "
                  "replace_default shorthand): OK")
    print("SMOKE TEST PASSED")


if __name__ == "__main__":
    asyncio.run(main())
