# azooKey Gboard風QWERTYカスタムタブ

[azooKey](https://github.com/azooKey/azooKey) 用の Gboard 風 QWERTY カスタムタブ（Custard JSON）です。Gboard のようなフリック入力（最上段フリックで数字、英字キーのフリックで記号）が azooKey で使えるようになります。

Gboard-style QWERTY custom tabs (Custard JSON) for the azooKey Japanese keyboard: flick the top row for digits, flick letter keys for symbols, with dedicated Gboard-style symbol pages.

## 2つの版

- **flick_qwerty（オリジナル版）** `flick-qwerty.json` — 数字専用行（最上段）＋全英字キーに記号フリックを統合した独自版。JPは土台をGboard日本語QWERTYに合わせ、「ー」専用キーをA段末尾に、「、。?!」フリック句読点キーを下段に配置し、カーソルキー（◀▶）も備えます。さらに ?123 キーとGboard式記号面（専用タブ、言語別2面）も備え、フリックと記号面の二経路で記号が打てます。
- **完全コピー版** `gboard-copy.json` — Gboardデフォルト状態の忠実コピーを目指した版。数字行なし（数字は最上段のフリック／長押し）、記号は数字行なし状態の長押しマップ、?123 切替あり。記号面も専用タブ（言語別2面）で再現しています。JPは実機スクリーンショットで確認した日本語QWERTYの並び（2段目末尾の「ー」キー、下段の句読点・カーソルキー配置）に合わせています。
- どちらの版もメイン2タブ（JP／EN）＋記号4タブの計6タブ入り。identifier が違うので両方読み込んで使い比べできます。

## プレビュー

※ 画像は実機のスクリーンショットではなく、JSONの幾何情報から生成したレイアウト図です（生成: `tools/render_preview.py`）。小さい文字はフリック割り当て（置かれた位置＝フリック方向）と長押し割り当てを示します。

### flick_qwerty（オリジナル版）

![Flick QWERTY JP](previews/flick_qwerty_jp.png)

![Flick QWERTY EN](previews/flick_qwerty_en.png)

記号面（左: 1面目 ?123面 / 右: 2面目 =\<面）

JP:

<img src="previews/flick_qwerty_jp_sym1.png" width="49%"> <img src="previews/flick_qwerty_jp_sym2.png" width="49%">

EN:

<img src="previews/flick_qwerty_en_sym1.png" width="49%"> <img src="previews/flick_qwerty_en_sym2.png" width="49%">

### 完全コピー版

![Gboard Copy JP](previews/gboard_copy_jp.png)

![Gboard Copy EN](previews/gboard_copy_en.png)

記号面（左: 1面目 ?123面 / 右: 2面目 =\<面）

JP:

<img src="previews/gboard_copy_jp_sym1.png" width="49%"> <img src="previews/gboard_copy_jp_sym2.png" width="49%">

EN:

<img src="previews/gboard_copy_en_sym1.png" width="49%"> <img src="previews/gboard_copy_en_sym2.png" width="49%">

## ファイル

- `flick-qwerty.json`（6タブ combined）/ `flick-qwerty-jp.json` / `flick-qwerty-en.json` / `flick-qwerty-jp-sym1.json` / `flick-qwerty-jp-sym2.json` / `flick-qwerty-en-sym1.json` / `flick-qwerty-en-sym2.json` — flick_qwerty（combined／個別。sym1＝?123面、sym2＝=\<面）
- `gboard-copy.json`（6タブ combined）/ `gboard-copy-jp.json` / `gboard-copy-en.json` / `gboard-copy-jp-sym1.json` / `gboard-copy-jp-sym2.json` / `gboard-copy-en-sym1.json` / `gboard-copy-en-sym2.json` — コピー版（combined／個別）
- `SPEC.md` — 仕様・調査出典・記号マップ・シフト挙動の調査記録
- `validate.py` / `check.sh` — JSONの整合性チェック（下記）
- `previews/` — 全12タブのレイアウトプレビュー画像（`tools/render_preview.py` でJSONから生成）
- `tools/CustardValidator/` — CustardKit の Codable 型でJSONをデコード検証する小さなSwift製CLI（依存は GitHub 上の [azooKey/CustardKit](https://github.com/azooKey/CustardKit) を参照）

## 読み込み手順

1. 使いたい combined JSON（`flick-qwerty.json` または `gboard-copy.json`）を iPhone で開ける場所へ置く（iCloud Drive 等）。
2. azooKey アプリ →「拡張」→「カスタムタブの管理」→「読み込む」→ ファイルを選ぶ。
3. 読み込まれたら「保存」。
4. キーボードで変換候補欄を長押ししてタブバーを表示し、「Flick QWERTY JP」「Gboard Copy JP」等を選ぶ。

改名に伴い identifier が変わったため、旧版を読み込んだことがある場合は上書きされず、新しいタブとして追加されます。旧『Gboard JP v2』『Gboard EN v2』タブ（記号面を含む）は、azooKey のカスタムタブ管理から削除してください。

## 使い方メモ

- flick_qwerty: 数字は最上段の専用行。記号は各英字キーを上／下フリック（長押しでも可）、または下段の ?123 から記号面（1面目）→ =\< で2面目、?123／ABC で戻る。JPの句読点は下段の「、。」キー（フリックで 。？！…）。JP記号面は $ の位置が ¥（$ は ¥ のフリック／長押し）。
- コピー版: Gboard通り、最上段 Q〜P のフリック／長押しで数字、英字キーのフリック／長押しで記号、記号面は ?123 から専用タブ（1面目）→ =\< で2面目、?123／ABC で戻る。JP記号面は $ の位置が ¥（$ は ¥ のフリック／長押し）。JPメインの下段は実物の順序（?123／「、」キー（長押しで絵文字）／EN切替／スペース／「。」／◀／▶／改行）で、「ー」は2段目末尾の専用キーです。
- シフトキー: タップで大文字／小文字を切り替え（持続）、上フリックで Caps Lock ON。Gboard式の「1回押し＝次の1文字だけ、ダブルタップ＝Caps固定」は Custard の仕様上再現できません（調査結果は SPEC.md の「シフトキーの挙動」節）。

## 既知の制約

- Custard の pc_style ではフリックが無視されるため、両版とも tenkey_style を流用しています。キー間隔が通常QWERTYより詰まって見える場合があります。
- tenkey_style では長押しバリエーション（候補から選ぶ方式）が使えません。長押しは単一文字の入力で代替しています。
- 実機（iPhone + azooKey）でのフリック動作は未検証です。

## 再現できないもの（コピー版）

Gboard 本体の機能で、Custard JSON では再現できないもの（無理に作っていません）:

- 音声入力（マイクキー）
- クリップボード履歴・貼り付け候補
- 翻訳機能
- グライド入力（なぞり入力）
- 絵文字検索・GIF・ステッカー
- Gboard設定との連動（数字行ON/OFF、長押し時間、フリック感度などの設定値）
- 片手モード等のレイアウト変更、ツールバー（ショートカット列）
- 記号面は専用タブで Gboard の2面構成に寄せましたが、段内の細部は資料により差異があり、/ と < > はフリックへの補完配置です。記号面の長押しバリエーション（分数・通貨切替等）と3ページ目以降は未再現です
- JP下段の「あa1」キー（三状態サイクル）は Custard の1キーで再現できないため、?123 と言語切替キーに分離しています。JPレイアウトの基準は Android版Gboard（実機スクリーンショット）で、iOS版Gboardとは下段構成が異なる場合があります（詳細は SPEC.md）

## 検証方法（check.sh）

- 実行: このフォルダで `./check.sh`（exit 0 = 全PASS）。Stage 2 の初回実行時は SwiftPM が CustardKit を取得して検証ツールをビルドします（ネットワークと Swift が必要）。
- Stage 1: `validate.py` — flick_qwerty／コピー版両方の JSON構文・タブ項目・キー重なり・数字行・フリック記号マップ・ー／句読点キー・custard_version を機械チェック
- Stage 2: CustardKit の Swift Codable 型（Custard／[Custard]）で14ファイルをデコード検証（`tools/CustardValidator` の `custard-validate`。CustardKit 公式の単体検証CLIは存在しないため、CI の swift build/test が使う型そのものを利用しています）

## ライセンス

MIT License（LICENSE ファイル参照）。azooKey／CustardKit 本体はそれぞれのプロジェクトのライセンスに従います。
