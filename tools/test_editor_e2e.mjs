#!/usr/bin/env node
/**
 * Headless Chrome E2E test for Custard Editor (served from docs/ just like GitHub Pages).
 * Zero external npm dependencies: uses Node built-in http, WebSocket, fetch, child_process.
 *
 * Verifies:
 *  1. Pages-compatible serving of docs/editor/index.html + ./samples.js (no console/page errors)
 *  2. All 6 sample packs (24 tabs incl. flick_qwerty, japanese_flick phone/ipad, ipad, gboard-copy, ofuzake)
 *  3. Combined JSON tab switching (both sample packs and pasted combined array JSON)
 *  4. Multi-select (row gutter, Shift+click), bulk width/height edit, pack-left
 *  5. Column/row move, arrow keys, neighbor swap, row swap
 *  6. Overlap detection banner & export error blocking
 *  7. Undo / Redo & Duplicate
 *  8. Key Palette (char, symbol, system, custom_action, move_tab system/custom) + rejection of invented types
 *  9. Export JSON -> real CustardKit Codable decode via tools/CustardValidator/.build/release/custard-validate
 * 10. Exhaustive decode check of ALL 9 system keys, ALL 12 system tabs, and ALL custom action presets
 */

import http from "node:http";
import fs from "node:fs";
import path from "node:path";
import os from "node:os";
import { spawn, execFileSync } from "node:child_process";
import { fileURLToPath } from "node:url";

const __dirname = path.dirname(fileURLToPath(import.meta.url));
const REPO_ROOT = path.resolve(__dirname, "..");
const DOCS_DIR = path.join(REPO_ROOT, "docs");
const VALIDATOR_BIN = path.join(REPO_ROOT, "tools", "CustardValidator", ".build", "release", "custard-validate");

const CHROME_CANDIDATES = [
  process.env.CHROME_BIN,
  "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
  "/Applications/Chromium.app/Contents/MacOS/Chromium",
  "/usr/bin/google-chrome",
  "/usr/bin/chromium",
  "/usr/bin/chromium-browser",
].filter(Boolean);

function findChrome() {
  for (const p of CHROME_CANDIDATES) {
    if (fs.existsSync(p)) return p;
  }
  throw new Error("Headless Chrome/Chromium binary not found. Set CHROME_BIN.");
}

function startStaticServer(rootDir) {
  const mime = {
    ".html": "text/html; charset=utf-8",
    ".js": "application/javascript; charset=utf-8",
    ".json": "application/json; charset=utf-8",
    ".css": "text/css; charset=utf-8",
    ".png": "image/png",
  };
  return new Promise((resolve, reject) => {
    const server = http.createServer((req, res) => {
      const urlPath = (req.url || "/").split("?")[0];
      let rel = decodeURIComponent(urlPath);
      if (rel.endsWith("/")) rel += "index.html";
      const filePath = path.resolve(rootDir, "." + rel);
      if (!filePath.startsWith(rootDir) || !fs.existsSync(filePath) || fs.statSync(filePath).isDirectory()) {
        res.writeHead(404);
        res.end("Not found: " + rel);
        return;
      }
      const ext = path.extname(filePath);
      res.writeHead(200, { "Content-Type": mime[ext] || "application/octet-stream" });
      fs.createReadStream(filePath).pipe(res);
    });
    server.on("error", reject);
    server.listen(0, "127.0.0.1", () => {
      const addr = server.address();
      resolve({ server, baseUrl: `http://127.0.0.1:${addr.port}` });
    });
  });
}

async function launchChrome(chromeBin) {
  const userDataDir = fs.mkdtempSync(path.join(os.tmpdir(), "custard-editor-e2e-"));
  const proc = spawn(chromeBin, [
    "--headless=new",
    "--disable-gpu",
    "--no-sandbox",
    "--remote-debugging-port=0",
    "--window-size=1280,960",
    `--user-data-dir=${userDataDir}`,
    "about:blank",
  ], { stdio: ["ignore", "pipe", "pipe"] });

  const wsUrl = await new Promise((resolve, reject) => {
    let stderr = "";
    const timer = setTimeout(() => reject(new Error("Timed out waiting for Chrome DevTools URL:\n" + stderr)), 15000);
    proc.stderr.on("data", chunk => {
      stderr += chunk.toString();
      const m = stderr.match(/DevTools listening on (ws:\/\/[^\s]+)/);
      if (m) {
        clearTimeout(timer);
        resolve(m[1]);
      }
    });
    proc.on("exit", code => {
      clearTimeout(timer);
      reject(new Error(`Chrome exited early (${code}):\n${stderr}`));
    });
  });

  const baseHttp = wsUrl.replace(/^ws:/, "http:").replace(/\/devtools\/browser\/.*$/, "");
  const targets = await (await fetch(`${baseHttp}/json/list`)).json();
  const pageTarget = targets.find(t => t.type === "page") || targets[0];
  if (!pageTarget || !pageTarget.webSocketDebuggerUrl) {
    throw new Error("No page target found in Chrome");
  }

  return {
    proc,
    userDataDir,
    pageWsUrl: pageTarget.webSocketDebuggerUrl,
    close() {
      try { proc.kill("SIGKILL"); } catch {}
      try { fs.rmSync(userDataDir, { recursive: true, force: true }); } catch {}
    },
  };
}

class CDPClient {
  constructor(wsUrl) {
    this.wsUrl = wsUrl;
    this.nextId = 1;
    this.pending = new Map();
    this.listeners = new Map();
  }
  async connect() {
    this.ws = new WebSocket(this.wsUrl);
    await new Promise((resolve, reject) => {
      this.ws.addEventListener("open", resolve, { once: true });
      this.ws.addEventListener("error", reject, { once: true });
    });
    this.ws.addEventListener("message", ev => {
      const msg = JSON.parse(String(ev.data));
      if (msg.id && this.pending.has(msg.id)) {
        const { resolve, reject } = this.pending.get(msg.id);
        this.pending.delete(msg.id);
        if (msg.error) reject(new Error(msg.error.message || JSON.stringify(msg.error)));
        else resolve(msg.result);
      } else if (msg.method && this.listeners.has(msg.method)) {
        for (const fn of this.listeners.get(msg.method)) fn(msg.params);
      }
    });
  }
  on(method, fn) {
    if (!this.listeners.has(method)) this.listeners.set(method, []);
    this.listeners.get(method).push(fn);
  }
  send(method, params = {}) {
    const id = this.nextId++;
    return new Promise((resolve, reject) => {
      this.pending.set(id, { resolve, reject });
      this.ws.send(JSON.stringify({ id, method, params }));
    });
  }
  async eval(expr) {
    const res = await this.send("Runtime.evaluate", {
      expression: `(async () => { ${expr} })()`,
      returnByValue: true,
      awaitPromise: true,
    });
    if (res.exceptionDetails) {
      const desc = res.exceptionDetails.exception?.description || res.exceptionDetails.text || "JS exception";
      throw new Error(desc);
    }
    return res.result ? res.result.value : undefined;
  }
  close() {
    try { this.ws.close(); } catch {}
  }
}

let passed = 0;
let failed = 0;
function assert(name, cond, detail = "") {
  if (cond) {
    passed++;
    console.log(`PASS ${name}${detail ? " — " + detail : ""}`);
  } else {
    failed++;
    console.error(`FAIL ${name}${detail ? " — " + detail : ""}`);
  }
}

function validateWithCustardKit(jsonText, label, tmpDir) {
  if (!fs.existsSync(VALIDATOR_BIN)) {
    throw new Error("custard-validate binary missing at " + VALIDATOR_BIN);
  }
  const outPath = path.join(tmpDir, `${label}.json`);
  fs.writeFileSync(outPath, jsonText, "utf8");
  const out = execFileSync(VALIDATOR_BIN, [outPath], { encoding: "utf8" });
  return { outPath, out };
}

async function run() {
  const chromeBin = findChrome();
  const { server, baseUrl } = await startStaticServer(DOCS_DIR);
  const chrome = await launchChrome(chromeBin);
  const cdp = new CDPClient(chrome.pageWsUrl);
  const tmpDir = fs.mkdtempSync(path.join(os.tmpdir(), "custard-e2e-out-"));
  const consoleErrors = [];
  const pageErrors = [];

  try {
    await cdp.connect();
    await cdp.send("Page.enable");
    await cdp.send("Runtime.enable");
    cdp.on("Runtime.consoleAPICalled", p => {
      if (p.type === "error") consoleErrors.push(p.args.map(a => a.value ?? a.description).join(" "));
    });
    cdp.on("Runtime.exceptionThrown", p => {
      pageErrors.push(p.exceptionDetails.exception?.description || p.exceptionDetails.text);
    });

    const loaded = new Promise(resolve => cdp.on("Page.loadEventFired", resolve));
    await cdp.send("Page.navigate", { url: `${baseUrl}/editor/` });
    await loaded;

    // 1. Samples loaded & required packs exist
    const sampleInfo = await cdp.eval(`
      const s = window.EDITOR_SAMPLES;
      const opts = Array.from(document.querySelectorAll("#sample-select option")).map(o => o.value);
      return {
        packIds: s ? s.packs.map(p => p.id) : [],
        totalTabs: s ? s.packs.reduce((a, p) => a + p.tabs.length, 0) : 0,
        optionCount: opts.length,
        initialId: document.getElementById("meta-identifier").value,
        keyCount: document.querySelectorAll("#board .ed-key").length,
      };
    `);
    assert("samples_loaded", sampleInfo.packIds.length === 6 && sampleInfo.totalTabs === 24,
      `packs=${sampleInfo.packIds.join(",")} tabs=${sampleInfo.totalTabs}`);
    for (const reqPack of ["flick_qwerty", "japanese_flick", "flick_qwerty_ipad", "gboard_copy", "ofuzake"]) {
      assert(`sample_pack_${reqPack}`, sampleInfo.packIds.includes(reqPack));
    }
    assert("initial_render_keys", sampleInfo.keyCount === 47 && sampleInfo.initialId === "flick_qwerty_jp",
      `id=${sampleInfo.initialId} keys=${sampleInfo.keyCount}`);

    // 2. Switch to japanese_flick sample & test combined tab switcher (phone <-> ipad)
    const jfInfo = await cdp.eval(`
      const sel = document.getElementById("sample-select");
      sel.value = "japanese_flick:0";
      sel.dispatchEvent(new Event("change"));
      const phoneId = document.getElementById("meta-identifier").value;
      const phoneKeys = document.querySelectorAll("#board .ed-key").length;
      const pills = Array.from(document.querySelectorAll("#tab-bar .tab-pill"));
      pills[1].click();
      const ipadId = document.getElementById("meta-identifier").value;
      const ipadKeys = document.querySelectorAll("#board .ed-key").length;
      return { phoneId, phoneKeys, pillCount: pills.length, ipadId, ipadKeys };
    `);
    assert("japanese_flick_combined_tabs",
      jfInfo.phoneId === "japanese_flick_phone" && jfInfo.phoneKeys === 19 &&
      jfInfo.pillCount === 2 && jfInfo.ipadId === "japanese_flick_ipad" && jfInfo.ipadKeys === 41,
      JSON.stringify(jfInfo));

    // 3. Paste a combined JSON array (ofuzake.json) and switch tabs
    const ofuzakeRaw = fs.readFileSync(path.join(REPO_ROOT, "ofuzake", "ofuzake.json"), "utf8");
    const pasteRes = await cdp.eval(`
      document.getElementById("btn-paste").click();
      document.getElementById("load-text").value = ${JSON.stringify(ofuzakeRaw)};
      document.getElementById("btn-load-text").click();
      const id0 = document.getElementById("meta-identifier").value;
      const pills = Array.from(document.querySelectorAll("#tab-bar .tab-pill"));
      pills[1].click();
      const id1 = document.getElementById("meta-identifier").value;
      return { id0, id1, pillCount: pills.length };
    `);
    assert("paste_combined_array_json",
      pasteRes.id0 === "ofuzake_jp" && pasteRes.id1 === "ofuzake_en" && pasteRes.pillCount === 2,
      JSON.stringify(pasteRes));

    // 4. Main E2E workflow on flick_qwerty_jp:
    //    - Load flick_qwerty:0 (flick_qwerty_jp, 20x5, 47 keys)
    //    - Select row y=0 via row gutter (10 digit keys, each width=2)
    //    - Bulk width -1 (all 10 become width=1) -> pack left -> frees x=10..19 on y=0!
    //    - Add multiple keys from palette (char, symbol pair, system flick_kogaki, custom flick_delete, move_tab system emoji_tab, move_tab custom flick_qwerty_en_sym1)
    //    - Test arrow key move, neighbor swap, row swap, duplicate, overlap block + undo/redo
    //    - Export and pass custard-validate!
    const workflow = await cdp.eval(`
      const sel = document.getElementById("sample-select");
      sel.value = "flick_qwerty:0";
      sel.dispatchEvent(new Event("change"));

      // Select row y=0 via row gutter button
      document.querySelector('#row-gutter .row-btn[data-row-y="0"]').click();
      const selAfterRow = document.getElementById("sel-badge").textContent;

      // Bulk width -1 (10 digit keys go from width 2 -> width 1)
      document.getElementById("btn-bulk-w-dec").click();
      // Pack left so x=0..9 are packed, leaving x=10..19 (10 units) free!
      document.getElementById("btn-pack-left").click();

      const row0After = JSON.parse(window.__editorExportJson()).interface.keys
        .filter(k => k.specifier.y === 0)
        .sort((a,b) => a.specifier.x - b.specifier.x)
        .map(k => ({ x: k.specifier.x, w: k.specifier.width }));

      // Add keys from palette into freed y=0 slots (total 10 units free)
      const addPal = (cat, setupFn, w = 1, h = 1) => {
        const cs = document.getElementById("palette-category");
        cs.value = cat;
        cs.dispatchEvent(new Event("change"));
        document.getElementById("palette-w").value = String(w);
        document.getElementById("palette-h").value = String(h);
        if (setupFn) setupFn();
        document.getElementById("btn-palette-add").click();
      };

      // 1) char key (w=2 -> x=10..11)
      addPal("char", () => {
        const el = document.getElementById("pal-char-text");
        el.value = "あ";
        el.dispatchEvent(new Event("input"));
      }, 2, 1);

      // 2) symbol pair key (w=2 -> x=12..13)
      addPal("symbol", () => {
        const el = document.getElementById("pal-symbol-select");
        el.value = "pair_jp_kagi";
        el.dispatchEvent(new Event("change"));
      }, 2, 1);

      // 3) system key: flick_kogaki (w=2 -> x=14..15)
      addPal("system", () => {
        const el = document.getElementById("pal-system-select");
        el.value = "flick_kogaki";
        el.dispatchEvent(new Event("change"));
      }, 2, 1);

      // 4) custom action key: flick_delete (w=2 -> x=16..17)
      addPal("custom_action", () => {
        const el = document.getElementById("pal-custom-select");
        el.value = "flick_delete";
        el.dispatchEvent(new Event("change"));
      }, 2, 1);

      // 5) move_tab custom: flick_qwerty_en_sym1 (w=1 -> x=18)
      addPal("move_tab", () => {
        const tt = document.getElementById("pal-tab-type");
        tt.value = "custom";
        tt.dispatchEvent(new Event("change"));
        const ct = document.getElementById("pal-custom-tab-select");
        ct.value = "flick_qwerty_en_sym1";
        ct.dispatchEvent(new Event("change"));
        const lbl = document.getElementById("pal-tab-label");
        lbl.value = "EN記号";
        lbl.dispatchEvent(new Event("input"));
      }, 1, 1);

      // Check inspector shows key_type & action summary for the newly added move_tab key
      const inspSummary = document.getElementById("insp-action-summary").textContent;

      // Test ArrowRight key move (moves x=18 -> x=19)
      document.activeElement?.blur?.();
      document.dispatchEvent(new KeyboardEvent("keydown", { key: "ArrowRight", bubbles: true }));
      const xAfterArrow = parseInt(document.getElementById("insp-x").value, 10);

      // Test Duplicate (places clone in remaining free spot x=18)
      document.getElementById("btn-dup-key").click();
      const countAfterDup = document.querySelectorAll("#board .ed-key").length;

      // Test Undo removes the duplicate
      document.getElementById("btn-undo").click();
      const countAfterUndo = document.querySelectorAll("#board .ed-key").length;

      // Test Redo restores the duplicate
      document.getElementById("btn-redo").click();
      const countAfterRedo = document.querySelectorAll("#board .ed-key").length;

      // Test overlap warning & export blocking: move x=18 key right by +1 onto x=19
      document.getElementById("btn-move-right").click();
      const bannerOpenOnOverlap = document.getElementById("overlap-banner").classList.contains("open");
      document.getElementById("btn-export").click();
      const statusOnOverlap = document.getElementById("status").textContent;
      const statusIsError = document.getElementById("status").classList.contains("error");

      // Undo the overlapping move
      document.getElementById("btn-undo").click();
      const bannerOpenAfterUndo = document.getElementById("overlap-banner").classList.contains("open");

      // Test Row Swap (swap y=0 with y=1, then swap back)
      document.getElementById("btn-row-down").click();
      const yAfterRowDown = parseInt(document.getElementById("insp-y").value, 10);
      document.getElementById("btn-row-up").click();
      const yAfterRowUp = parseInt(document.getElementById("insp-y").value, 10);

      // Test Neighbor Swap (x=18 swaps with x=19, then back)
      document.getElementById("btn-swap-right").click();
      const xAfterSwapR = parseInt(document.getElementById("insp-x").value, 10);
      document.getElementById("btn-swap-left").click();
      const xAfterSwapL = parseInt(document.getElementById("insp-x").value, 10);

      // Test Shift+Click multi-select on 2 keys + bulk height set (on expanded row)
      const kEls = document.querySelectorAll("#board .ed-key");
      kEls[0].dispatchEvent(new PointerEvent("pointerdown", { bubbles: true, cancelable: true, clientX: 10, clientY: 10, pointerId: 1 }));
      document.getElementById("board").dispatchEvent(new PointerEvent("pointerup", { bubbles: true, pointerId: 1 }));
      kEls[1].dispatchEvent(new PointerEvent("pointerdown", { bubbles: true, cancelable: true, shiftKey: true, clientX: 20, clientY: 10, pointerId: 2 }));
      const selAfterShift = document.getElementById("sel-badge").textContent;
      document.getElementById("bulk-w-val").value = "1";
      document.getElementById("btn-bulk-w-set").click();

      // Final click export
      document.getElementById("btn-export").click();
      const exported = window.__lastExportedJson;

      return {
        selAfterRow,
        row0After,
        inspSummary,
        xAfterArrow,
        countAfterDup,
        countAfterUndo,
        countAfterRedo,
        bannerOpenOnOverlap,
        statusOnOverlap,
        statusIsError,
        bannerOpenAfterUndo,
        yAfterRowDown,
        yAfterRowUp,
        xAfterSwapR,
        xAfterSwapL,
        selAfterShift,
        exported,
      };
    `);

    assert("row_select_y0", workflow.selAfterRow.includes("10"), workflow.selAfterRow);
    assert("bulk_width_dec_and_pack_left",
      workflow.row0After.length === 10 && workflow.row0After.every((k, i) => k.x === i && k.w === 1),
      `row0=${JSON.stringify(workflow.row0After)}`);
    assert("inspector_action_summary",
      workflow.inspSummary.includes("custom") && workflow.inspSummary.includes("move_tab(custom:flick_qwerty_en_sym1)"),
      workflow.inspSummary);
    assert("arrow_key_move", workflow.xAfterArrow === 19, `x=${workflow.xAfterArrow}`);
    assert("duplicate_and_undo_redo",
      workflow.countAfterDup === 53 && workflow.countAfterUndo === 52 && workflow.countAfterRedo === 53,
      `dup=${workflow.countAfterDup} undo=${workflow.countAfterUndo} redo=${workflow.countAfterRedo}`);
    assert("overlap_blocks_export",
      workflow.bannerOpenOnOverlap && workflow.statusIsError && workflow.statusOnOverlap.includes("重なり") && !workflow.bannerOpenAfterUndo,
      workflow.statusOnOverlap);
    assert("row_swap_down_and_up",
      workflow.yAfterRowDown === 1 && workflow.yAfterRowUp === 0,
      `down=${workflow.yAfterRowDown} up=${workflow.yAfterRowUp}`);
    assert("neighbor_swap_right_and_left",
      workflow.xAfterSwapR === 19 && workflow.xAfterSwapL === 18,
      `swapR=${workflow.xAfterSwapR} swapL=${workflow.xAfterSwapL}`);
    assert("shift_click_multiselect", workflow.selAfterShift.includes("2"), workflow.selAfterShift);

    const mainVal = validateWithCustardKit(workflow.exported, "e2e_flick_qwerty_edited", tmpDir);
    assert("custard_validate_main_export", mainVal.out.includes("SUMMARY: ALL PASS"), mainVal.out.trim().split("\n")[0]);

    // 5. Test japanese_flick_phone edit (expand grid + add system & custom keys + export -> custard-validate)
    const jfExport = await cdp.eval(`
      const sel = document.getElementById("sample-select");
      sel.value = "japanese_flick:0";
      sel.dispatchEvent(new Event("change"));
      // Increase row_count 5 -> 6 to create free column
      const rc = document.getElementById("meta-row-count");
      rc.value = "6";
      rc.dispatchEvent(new Event("change"));
      // Add move_tab system emoji_tab
      const cs = document.getElementById("palette-category");
      cs.value = "move_tab";
      cs.dispatchEvent(new Event("change"));
      document.getElementById("pal-tab-type").value = "system";
      document.getElementById("pal-tab-type").dispatchEvent(new Event("change"));
      document.getElementById("pal-sys-tab-select").value = "emoji_tab";
      document.getElementById("pal-sys-tab-select").dispatchEvent(new Event("change"));
      document.getElementById("palette-w").value = "1";
      document.getElementById("palette-h").value = "1";
      document.getElementById("btn-palette-add").click();
      document.getElementById("btn-export").click();
      return window.__lastExportedJson;
    `);
    const jfVal = validateWithCustardKit(jfExport, "e2e_japanese_flick_edited", tmpDir);
    assert("custard_validate_japanese_flick_export", jfVal.out.includes("SUMMARY: ALL PASS"), jfVal.out.trim().split("\n")[0]);

    // 6. Strict enum guard tests + Exhaustive decode test of EVERY palette item via CustardKit!
    const exhaustive = await cdp.eval(`
      const CD = window.CustardDoc;
      const guards = [];
      for (const [name, fn] of [
        ["reject_qwerty_shift", () => CD.buildSystemKey("qwerty_shift")],
        ["reject_fake_system", () => CD.buildSystemKey("delete")],
        ["reject_fake_sys_tab", () => CD.buildMoveTabKey("system", "fake_tab_xyz")],
        ["reject_fake_preset", () => CD.buildCustomPresetKey("invented_action")],
        ["reject_fake_color", () => CD.buildCharKey("a", "neon_pink")],
      ]) {
        let threw = false;
        try { fn(); } catch (e) { threw = true; }
        guards.push({ name, threw });
      }

      // Build one custard containing ALL 9 system keys, ALL 12 system move_tabs, ALL 19 custom presets,
      // plus custom move_tab, pair bracket, symbol, char
      const items = [];
      for (const s of CD.SYSTEM_KEYS) items.push(CD.buildSystemKey(s.type));
      for (const t of CD.SYSTEM_TABS) items.push(CD.buildMoveTabKey("system", t.id));
      items.push(CD.buildMoveTabKey("custom", "flick_qwerty_jp_sym1", "?123", "special"));
      for (const p of CD.CUSTOM_ACTION_PRESETS) items.push(CD.buildCustomPresetKey(p.id, { extraText: "X" }));
      items.push(CD.buildCharKey("あ", "normal"));
      items.push(CD.buildSymbolKey("pair_jp_kagi", "selected"));
      items.push(CD.buildSymbolKey("sym_¥", "unimportant"));

      const cols = 10;
      const rows = Math.ceil(items.length / cols);
      const keys = items.map((it, idx) => ({
        id: "ex" + idx,
        x: idx % cols,
        y: Math.floor(idx / cols),
        width: 1,
        height: 1,
        keyType: it.keyType,
        keyObj: it.keyObj,
      }));
      const doc = CD.serialize({
        doc: {},
        identifier: "e2e_all_palette_items",
        language: "ja_JP",
        inputStyle: "direct",
        displayName: "E2E All Palette Items",
        custardVersion: "1.0",
        keyStyle: "tenkey_style",
        rowCount: cols,
        colCount: rows,
        keys,
      });
      return { guards, count: items.length, json: JSON.stringify(doc, null, 2) };
    `);

    for (const g of exhaustive.guards) {
      assert(`guard_${g.name}`, g.threw === true);
    }
    const exVal = validateWithCustardKit(exhaustive.json, "e2e_all_palette_items", tmpDir);
    assert("custard_validate_all_palette_items",
      exVal.out.includes("SUMMARY: ALL PASS"),
      `${exhaustive.count} distinct palette keys decoded by CustardKit`);

    assert("no_console_errors", consoleErrors.length === 0, consoleErrors.join("; "));
    assert("no_page_errors", pageErrors.length === 0, pageErrors.join("; "));
  } finally {
    cdp.close();
    chrome.close();
    server.close();
    try { fs.rmSync(tmpDir, { recursive: true, force: true }); } catch {}
  }

  console.log(`\nE2E SUMMARY: ${passed} PASS, ${failed} FAIL`);
  if (failed > 0) process.exit(1);
}

run().catch(err => {
  console.error("E2E FATAL:", err);
  process.exit(1);
});
