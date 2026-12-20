"""Distilled Custard specification notes (from this repo's SPEC.md and the
azooKey/CustardKit sources, commit 7bddc14). Returned by the custard_spec tool.
"""

SPEC_TEXT = """\
# azooKey Custard 仕様要点 (custard_version 1.0)

Custard は azooKey（iOS 日本語キーボード）のカスタムタブ定義 JSON。
アプリ内の 拡張 → カスタムタブの管理 → 読み込む で取り込む。

## 全体構造
{
  "identifier": "my_tab",            // 一意なID。再読込時は同じIDで上書きされる
  "language": "ja_JP",               // ja_JP / en_US / el_GR / none
  "input_style": "roman2kana",       // roman2kana（日本語）/ direct（英字・記号面）
  "metadata": {"custard_version": "1.0", "display_name": "表示名"},
  "interface": {
    "key_layout": {"type": "grid_fit", "row_count": 20, "column_count": 5},
    "key_style": "tenkey_style",
    "keys": [ ... ]
  }
}
配列で複数タブをまとめて1ファイルにできる（combined 形式）。

⚠ grid_fit の命名トラップ: row_count = 横方向のセル数、column_count = 縦方向の
セル数（直感と逆）。キーの specifier は
{"x": 横位置, "y": 縦位置, "width": 横幅, "height": 縦幅}（単位はセル）。

## 最重要制約: フリックは tenkey_style でしか効かない
CustardKit 公式コードの仕様で、key_style が pc_style の場合 flick_variation は
無視される。QWERTY 配列でフリックを使いたい場合は tenkey_style + grid_fit にする
（azooKey 組み込み QWERTY は pc_style + custard 1.2 で別方式。本プロジェクトの
流儀は tenkey_style 流用）。代償: キー間隔が詰まる、長押し候補ポップアップは出ない。

## キーの種類
- custom: design（label/color）+ press_actions + longpress_actions{start, repeat}
  + variations を持つ通常キー。
- system: {"type": ...} の単体指定のみ。使えるのは change_keyboard / enter /
  upper_lower / next_candidate / flick_kogaki / flick_kutoten / flick_hira_tab /
  flick_abc_tab / flick_star123_tab。
  ⚠ system キーにはフリックや長押しを付けられない（enum 単体指定のため）。
  ⚠ upper_lower（シフト）の実挙動は key_style 依存: tenkey_style では
  タップ=文字種トグル（持続）、上フリック=Caps Lock。Gboard 式のワンショット
  シフト（QwertyShiftKeyModel）は公開 CustardKit 仕様に存在せず使えない
  （qwerty_shift はデコードエラーになる。実測済み）。
  ⚠ next_candidate は「候補があれば次候補、なければスペース」のシステムキーで、
  ラベルは変更できない（Gboard の「日本語」スペースラベルは再現不可）。

## アクション（press_actions は配列＝複合アクション可）
{"type":"input","text":"a"}            文字入力
{"type":"direct_input","text":"a"}     変換に混ぜず直接入力
{"type":"delete","count":1}            削除（長押し repeat にも）
{"type":"move_cursor","count":-1}      カーソル移動（負=左）
{"type":"move_tab","tab_type":"custom","identifier":"相手タブID"}
{"type":"move_tab","tab_type":"system","identifier":"emoji_tab"}
    system タブの値: user_japanese / user_english / flick_japanese /
    flick_english / flick_numbersymbols / qwerty_japanese / qwerty_english /
    qwerty_numbers / qwerty_symbols / last_tab / clipboard_history_tab / emoji_tab
{"type":"toggle_cursor_bar"}          カーソルバー表示切替
{"type":"toggle_caps_lock_state"} / {"type":"toggle_tab_bar"}
{"type":"dismiss_keyboard"} / {"type":"enable_resizing_mode"}
{"type":"complete"} / {"type":"paste"} / {"type":"smart_delete_default"}
{"type":"select_candidate","selection":{"type":"first"}} 等
複合アクションの実例（カッコペアキー）:
  press_actions = [{"type":"input","text":"（）"}, {"type":"move_cursor","count":-1}]
  → 両カッコを入力してカーソルを内側に置く。press_actions は配列なので順に実行
  される（CustardKit 公式テストにも複合アクションの例がある）。

## バリエーション（フリック／長押し）
{"type":"flick_variation","direction":"top|bottom|left|right","key":{...キー定義...}}
{"type":"longpress_variation","key":{...}}
フリック先のキーにも press_actions / longpress_actions が持てる。
端のキー（グリッド外周に接するキー）に外向きフリックを付けると押しにくいので、
本プロジェクトでは付けない（割り当ては長押し側に逃がす）のが設計原則。

## ラベル形式
{"type":"text","text":"A"}                                  単一ラベル
{"type":"main_and_sub","main":"A","sub":"@"}                中央＋右上サブ
{"type":"main_and_directions","main":"A",
 "directions":{"top":"@","bottom":"@","left":"…","right":"…"}}
    中央＋4方向に小さく表示。フリック割り当てをキー面に常時表示したい場合はこれ。
    ⚠ main_and_directions には sub の枠がない（長押し記号はキー面に出なくなる）。
{"type":"system_image","system_image":"delete.left"}     SF Symbols の画像
    （例: delete.left, xmark）。
color は normal / special / selected / unimportant。

## 再現できないもの（Gboard との差）
- 音声入力、クリップボード履歴、翻訳、グライド入力、絵文字検索/GIF/ステッカー
- Gboard 式ワンショットシフト（上記）
- あa1 三状態サイクル（JP→EN→記号）のような1キーの状態サイクル
  → ?123 キーと切替キーに分離するのが定石
- 記号面の長押しバリエーション、3ページ目以降の記号ページの自動構成
  （記号面はタブを分けて move_tab でつなぐ）
- 変換エンジン自体（Custard はタブの見た目とキー動作だけを定義する）

## 日本語フリック（かなテンキー）
- 構成は language ja_JP + input_style direct + tenkey_style + grid_fit。
  かなを直接入力して変換候補を出す方式（roman2kana ではない）。
  azooKey 組み込みの日本語フリックタブ（japanese_flick）もこの構成。
- かなキーは custom キー + flick_variation。組み込みの割当は
  タップ=あ段、左=i段、上=u段、右=e段、下=o段（例: た/ち/つ/て/と）。
  や行は左=「・右=」、わ行は左=を・上=ん・右=ー（下なし）。
- 濁点・半濁点・小書きは「゛」「゜」の文字を入力する方式では**ない**。
  専用アクション {"type":"replace_default","replace_type":...} が担う。
  replace_type は default / dakuten / handakuten / kogaki で、fallbacks に
  後続候補を並べられる。default は あ→ぁ→あ、は→ば→ぱ→は、
  つ→っ→づ→つ、a→A→a のサイクル（azooKey 標準の「小ﾞﾟ」キーの挙動）。
  システムキー flick_kogaki も同じ役割の標準キー（ユーザがカスタム可能）。
- 句読点キーはシステムキー flick_kutoten、タブ切替は flick_star123_tab /
  flick_abc_tab / flick_hira_tab（いずれも grid_fit + tenkey_style での
  利用が推奨されるフリック専用システムキー）。
- 組み込みの削除/スペース（flickDelete / flickSpace）も JSON で複製できる:
  削除 = system_image ラベル "delete.left"、タップ delete 1、長押し repeat、
  左フリック smart_delete_default（ラベル system_image "xmark"）。
  スペース = タップ半角スペース、左フリック move_cursor -1（長押し repeat）、
  上フリック全角スペース、下フリック tab、長押し toggle_cursor_bar。

## 検証について
公式の単体検証 CLI は存在しない。本 MCP サーバーの validate_custard は
Stage 1（構造・幾何・参照整合性、純 Python）と Stage 2（CustardKit の Codable 型
Custard でのデコード。Swift ツールチェーンと検証バイナリがある環境でのみ）の
2段構え。Stage 2 が最も公式に近い合否判定。
"""
