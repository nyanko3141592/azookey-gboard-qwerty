# azooKey Custard MCP Server

An MCP (Model Context Protocol) server that lets any MCP-capable agent —
Muse, Muse, and others — **generate, validate and preview
azooKey custom keyboards (Custard JSON)**.

azooKey is a Japanese keyboard app for iOS. Its custom tabs ("Custards") are
JSON files defining a keyboard's layout, flick inputs, long-press actions and
tab transitions. This server packages the know-how accumulated in the
[azookey-gboard-qwerty](https://github.com/nyanko3141592/azookey-gboard-qwerty)
repository (spec notes, validation, preview rendering, worked examples) as
tools an agent can call.

## Tools

| Tool | What it does |
|---|---|
| `custard_spec` | Returns distilled Custard spec notes: format structure, the grid_fit naming trap, why flicks need `tenkey_style`, system keys and their limits, the action vocabulary (incl. compound actions and the `replace_default` dakuten toggle), label styles (incl. `system_image`), kana flick (Japanese tenkey) layouts, and what cannot be reproduced from Gboard. **Read this first.** |
| `generate_keyboard` | Builds Custard JSON (`custard_version` 1.0) from a declarative layout description (tabs → rows → keys with label/width/flicks/long-press/actions). Can also write the result to a file (`save_to`). The output is Stage-1-validated before it is returned. |
| `validate_custard` | Two-stage validation. Stage 1 (always, pure Python): structure, geometry (bounds/overlap), label/action shapes, reference integrity. Stage 2 (when available): decode with CustardKit's own Codable `Custard` type — the closest thing to an official check. |
| `render_preview` | Renders layout preview PNGs from Custard JSON and returns them as images (main label centered, flick assignments in the flick direction, long-press in the corner). A geometry diagram, not a device screenshot. |
| `list_keyboards` | Lists the bundled keyboards (flick-qwerty, gboard-copy, iPad, iPad Arc, ofuzake, japanese-flick) with their tabs. Reads the repository checkout when available, otherwise the copies bundled in the package. |
| `get_keyboard` | Returns one bundled keyboard file or tab (by file name or tab identifier) as JSON — worked examples / templates. Same checkout-first, bundled-fallback lookup as `list_keyboards`. |

## Install & run

Requires Python 3.10+ and [uv](https://docs.astral.sh/uv/).

```bash
git clone https://github.com/nyanko3141592/azookey-gboard-qwerty
cd azookey-gboard-qwerty/mcp-server
uv run azookey-custard-mcp        # starts the stdio server
```

Or straight from GitHub, without cloning:

```bash
uvx --from git+https://github.com/nyanko3141592/azookey-gboard-qwerty#subdirectory=mcp-server azookey-custard-mcp
```

> Note: `list_keyboards` / `get_keyboard` work out of the box in both modes.
> The keyboard JSON files are also bundled inside the package itself
> (`azookey_custard_mcp/keyboards/`, with a `SOURCE.json` manifest naming the
> source file and commit of each copy), so even the `uvx` one-liner above can
> serve them as examples / templates. When `AZOOKEY_CUSTARD_REPO` points at a
> repository checkout (or the server runs inside one), the live files from
> the checkout take precedence over the bundled copies. Only Stage 2
> validation still needs the repository checkout, because it runs the Swift
> `custard-validate` binary from it.

## MCP client configuration

Muse (`~/.claude.json` or `.mcp.json` in your project):

```json
{
  "mcpServers": {
    "azookey-custard": {
      "command": "uv",
      "args": ["run", "--directory", "/path/to/azookey-gboard-qwerty/mcp-server", "azookey-custard-mcp"]
    }
  }
}
```

Muse (`~/Library/Application Support/Claude/claude_desktop_config.json`)
uses the same `mcpServers` shape. Any other MCP client that can launch a
stdio server works the same way.

## Environment variables

| Variable | Purpose |
|---|---|
| `AZOOKEY_CUSTARD_REPO` | Path to the azookey-gboard-qwerty checkout. When set (or auto-detected), `list_keyboards` / `get_keyboard` read the live checkout files; otherwise the copies bundled in the package are used. Also used to locate the Stage 2 validator. |
| `AZOOKEY_CUSTARD_VALIDATOR` | Path to the `custard-validate` binary for Stage 2 validation. Auto-detected at `<repo>/tools/CustardValidator/.build/release/custard-validate`. |
| `AZOOKEY_CUSTARD_FONT` | Font file (TTF/TTC) used by `render_preview`. Needed on systems without macOS Hiragino or Linux Noto CJK fonts. |

## Stage 2 validation (optional, Swift)

Stage 2 decodes the JSON with azooKey/CustardKit's own Codable types, using
the small `custard-validate` program in `../tools/CustardValidator`. Build it
once (requires a Swift toolchain and network access to fetch CustardKit):

```bash
cd ../tools/CustardValidator && swift build -c release
```

Without it, `validate_custard` reports `stage2.status: "skipped"` and the
Stage 1 result stands — nothing fails just because Swift is missing.

## The declarative layout format

`generate_keyboard` takes `{"tabs": [tab, ...]}`. A tab has `identifier`,
`display_name`, `language`, `input_style`, `grid: {"cols": 20, "rows": 5}`
(cols = horizontal cells — Custard's `row_count`; rows = vertical cells —
`column_count`), and `rows`: a list of rows, each a list of key specs laid
out left to right (widths accumulate; `{"gap": n}` leaves empty cells).

A key spec:

```json
{"label": "A", "input": "a", "width": 2,
 "flick": {"top": "@", "bottom": "@"},
 "longpress": "@"}
```

- `label`: `"A"`, or `{"main": "A", "sub": "@"}`, or
  `{"main": "A", "directions": {"top": "@"}}`. With flicks and a plain string
  label, the label automatically becomes `main_and_directions` so the flick
  assignments show on the key face.
- `press`: a list of actions (overrides `input`). Actions are raw Custard
  action objects or shorthands: `"text"`, `{"input": "x"}`,
  `{"move_cursor": -1}`, `{"delete": 1}`, `{"move_tab": "tab_id"}`.
  Compound actions are just lists — e.g. a bracket-pair key:
  `"press": [{"input": "（）"}, {"move_cursor": -1}]`.
- `move_tab`: `"tab_id"` or `{"tab_type": "system", "identifier": "emoji_tab"}`.
- `flick`: per-direction (`top`/`bottom`/`left`/`right`), each a string
  (input shorthand) or `{"input": ..., "label": ..., "press": [...]}`.
- `longpress`: a string, a list of actions, or `{"start": [...], "repeat": [...]}`.
- System keys: `{"system": "upper_lower", "width": 3}` (`enter`,
  `next_candidate`, `change_keyboard`, …). System keys cannot carry flicks.
- Fully explicit placement is also available: a tab-level `keys` list where
  each key pins its own `x`/`y`.

Call `custard_spec` for the full constraints (most importantly: **flicks only
work with `key_style: "tenkey_style"`** — in `pc_style`, CustardKit silently
ignores `flick_variation`).

## Development / smoke test

```bash
uv run python tests/smoke_test.py
```

Starts the server over stdio, calls every tool once, and runs a
generate → validate → render round trip on a small two-tab QWERTY layout.

### Bundled keyboard copies (maintainers)

The copies under `azookey_custard_mcp/keyboards/` are generated from the
repository's keyboard JSONs — never edit them by hand. After changing any
keyboard JSON, re-sync and commit the copies together with the originals:

```bash
# from the repository root
python3 tools/sync_bundled_keyboards.py
```

`./check.sh` (Stage 3) fails when the copies are out of sync. The copies'
`SOURCE.json` records each file's source path and the git commit it was
taken from.

## License

MIT (same as the parent repository).
