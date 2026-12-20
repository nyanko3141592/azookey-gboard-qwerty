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
            assert {"flick-qwerty", "gboard-copy", "ipad", "ofuzake"} <= groups, groups
            unique_tabs = {t["identifier"] for kb in ldata["keyboards"]
                           for t in kb["tabs"]}
            print("list_keyboards: OK (%d files, source=%s, %d unique tabs)"
                  % (len(ldata["keyboards"]), ldata.get("source"), len(unique_tabs)))
            assert len(unique_tabs) == 22, sorted(unique_tabs)

            got = await session.call_tool("get_keyboard", {"name": "ofuzake_jp"})
            gtext = _text(got)
            assert "ofuzake_jp" in gtext
            print("get_keyboard: OK (%d chars)" % len(gtext))

            arc = await session.call_tool(
                "get_keyboard", {"name": "flick-qwerty-ipad-arc.json"})
            assert "flick_qwerty_ipad_arc_jp" in _text(arc)
            print("get_keyboard (iPad Arc combined file): OK")
    print("SMOKE TEST PASSED")


if __name__ == "__main__":
    asyncio.run(main())
