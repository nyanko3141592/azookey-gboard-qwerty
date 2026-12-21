# Custard エディタ（editor）— Azuki Custard Factory

azooKey のカスタムタブ（Custard JSON）をブラウザで編集する静的ページ。サイト「Azuki Custard Factory」の別ページで、親指タップ計測（`tap-measure/`）と同じ GitHub Pages サイト内に公開される。外部 CDN・フレームワーク不使用。

## 使い方

- **サンプル読込**: 同梱の既存キーボード 6 パック全 24 タブ（`flick_qwerty` JP/EN＋記号面、`japanese_flick` スマホ/iPad、`flick_qwerty_ipad` JP/EN＋記号面、`flick_qwerty_ipad_arc` JP/EN、`gboard_copy` JP/EN＋記号面、`ofuzake` JP/EN）から選択して読み込める。`samples.js` は `tools/build_editor_samples.py` がリポジトリの正本 JSON から自動生成する（二重管理しない）
- **ファイル／貼付読込**: 単体 Custard JSON に加え、combined 配列 JSON（複数タブ）も読み込み可能。combined 読み込み時は上部タブバーで編集対象タブを切り替えられる。計測ページの「Custardエディタで開く」（`localStorage` 経由）にも対応
- **複数選択・一括編集**:
  - Shift/Cmd/Ctrl+クリックで追加・解除、空白エリアドラッグで範囲選択（マーキー）、左ガターの `y=0..` ボタンや「同行(y)選択」で行単位一括選択
  - 選択全員の幅・高さを `−1` / `+1` / 数値設定で一括変更
  - 選択キーを `←1` / `→1` / `↑1` / `↓1`（またはキーボード矢印キー）で 1 グリッド移動、隣接キー入替（左/右）、行丸ごと入替（上/下）、左詰め・左揃え整列
- **キーパレット（実在 Custard 型のみ生成）**:
  - 文字（任意文字入力）、数字・記号（主要記号＋iPad ペア括弧）、`system` キー（CustardKit 実在 9 種すべて）、`custom` 機能キー（`delete` / `flickDelete` / `smart_delete_default` / `move_cursor` / `toggle_cursor_bar` / `replace_default` / `toggle_caps_lock_state` 等）、`move_tab`（`system` タブ 12 種・`custom` タブ一覧）
  - 未定義 type 名の自由入力を禁止し、`tools/CustardKit`（pin `7bddc14`）・`SPEC.md`・`validate.py`・既存 JSON 群に実在する enum / action 型のみ生成する設計
  - 追加時は `firstFreeSpot` で空き場所へ自動配置（空きが無ければ警告）
- **使い勝手・安全装置**:
  - 複製（`Ctrl/Cmd+D`）、Undo/Redo（`Ctrl/Cmd+Z` / `Ctrl/Cmd+Shift+Z`）、選択キーの `key_type`・`press_actions`・`longpress_actions`・`variations` 概要表示
  - 重なり（overlap）・枠外キーをリアルタイム警告し、解消されるまで書き出しをエラーでブロック

## ビルド・同期・テスト

```bash
# 既存 JSON から editor/samples.js を再生成し docs/editor/ へ同期
python3 tools/build_editor_samples.py

# 同期ずれチェック
python3 tools/build_editor_samples.py --check

# ヘッドレス Chrome E2E テスト（サンプル読込・一括幅・パレット追加・書き出し → custard-validate 実デコード）
node tools/test_editor_e2e.mjs
```

## ファイルと公開

- 正本: `editor/index.html`、`editor/samples.js`（自動生成）
- GitHub Pages 配信先: `docs/editor/index.html`、`docs/editor/samples.js`
- 公開 URL: https://nyanko3141592.github.io/azookey-gboard-qwerty/editor/
