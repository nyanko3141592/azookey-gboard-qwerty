# azooKey Gboard風QWERTYカスタムタブ

[azooKey](https://github.com/azooKey/azooKey) 用の Gboard 風 QWERTY カスタムタブ（Custard JSON）です。Gboard のようなフリック入力（最上段フリックで数字、英字キーのフリックで記号）が azooKey で使えるようになります。

Gboard-style QWERTY custom tabs (Custard JSON) for the azooKey Japanese keyboard: flick the top row for digits, flick letter keys for symbols, with dedicated Gboard-style symbol pages.

## 3つの版

- **flick_qwerty（オリジナル版）** `flick-qwerty.json` — 数字専用行（最上段）＋全英字キーに記号フリックを統合した独自版。JPは土台をGboard日本語QWERTYに合わせ、「ー」専用キーをA段末尾に、「、。?!」フリック句読点キーを下段に配置し、カーソルキー（◀▶）も備えます。さらに ?123 キーとGboard式記号面（専用タブ、言語別2面）も備え、フリックと記号面の二経路で記号が打てます。
- **完全コピー版** `gboard-copy.json` — Gboardデフォルト状態の忠実コピーを目指した版。数字行なし（数字は最上段のフリック／長押し）、記号は数字行なし状態の長押しマップ、?123 切替あり。記号面も専用タブ（言語別2面）で再現しています。JPは実機スクリーンショットで確認した日本語QWERTYの並び（2段目末尾の「ー」キー、下段の句読点・カーソルキー配置）に合わせています。
- flick_qwerty／完全コピー版はどちらもメイン2タブ（JP／EN）＋記号4タブの計6タブ入り。identifier が違うので両方読み込んで使い比べできます。
- **iPad版** `flick-qwerty-ipad.json` — iPad（分割キーボード想定）向けの flick_qwerty 派生。グリッド30単位×5段、英字キーを左右のクラスタに寄せて中央三分の一には内側列の複製キーと記号だけを置いたメイン2タブ（JP／EN）のみ。詳細は下記「iPad版」節。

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

### iPad版

![Flick QWERTY iPad JP](previews/flick_qwerty_ipad_jp.png)

![Flick QWERTY iPad EN](previews/flick_qwerty_ipad_en.png)

## iPad版（flick-qwerty-ipad.json）

iPad mini を両手で持って分割キーボード的に使う想定の、flick_qwerty の派生セットです。メイン2タブ（JP／EN）のみで、グリッドは30単位×5段です（通常キー＝幅2＝1キー分）。

### 設計条件（2026-12-18 本人確定）

- **中央三分の一にアルファベットを入れない**: iPad mini を右手・左手で持つと、真ん中の三分の一（グリッドで x=10〜20）はほとんど手が届きません。QWERTY のアルファベットキーはこの範囲に1つも入れず、英字は左クラスタ（x=0〜10）と右クラスタ（x=20〜30）の中に完全に収めます。中央に入れてよいのは記号などの低頻度キーだけです。**例外（本人の追加指示、2026-12-18 21:39）**: 冗長性のため、最内列の複製キーだけは中央に置きます（下記「中央ゾーン」参照）。これは「届かない中央に必須キーを置く」のではなく、両手どちらからでも打てる予備キーを置くための明示指示による例外です。
- **親指は左右4キー幅まで**: 親指が届くのは左右それぞれ端から4キー幅まで（グリッドで左 x=0〜8／右 x=22〜30）。高頻度の句読点・スペース・改行はこの範囲に置きます（下段左側だけは本人の並び順の指示を優先し、?123 と言語切替が左ゾーンを占めます。下記「下段」参照）。

### 設計根拠

- **英字クラスタ**: 左クラスタ＝Q段 W／E／R／T（EN は Q／W／E／R／T）、A段 A／S／D／F／G、Z段 shift＋Z／X／C／V。右クラスタ＝Q段 Y／U／I／O／P、A段 H／J／K／L＋ー（EN は '）、Z段 B／N／M＋削除。英字キーは W（JP、Q統合のため幅4）を除き全て幅2に統一し、以前の幅広キー（1.5キー分）は中央三分の一にはみ出すため廃止しました。
- **中央ゾーン（複製列＋記号キー2列）**: 各英字段の中央10単位（x=10〜20）は、右手の最内列の複製（幅2、x=10）／記号キー（幅3、x=12）／記号キー（幅3、x=15）／左手の最内列の複製（幅2、x=18）、という並びで間隔なく埋めます。行全体では「元の T列 → Y列の複製 → 記号キー → 記号キー → T列の複製 → 元の Y列」の順になり、記号キーは複製2列の間に入り、元の Y の左隣は T列の複製になります（並び順は 2026-12-18 21:46 に本人の訂正で確定）。複製されるのは Q段＝Y・T、A段＝H・G、Z段＝B・V で、いずれも元キーと割り当て（タップ・記号フリック・長押し）が完全に同一です。複製の原則は「各クラスタの境界文字を向かい側に複製する」ことです（境界は Q段＝T／Y、A段＝G／H、Z段＝V／B。Z段の左端は shift なので左の境界は V です。当初 Z段は N・B を複製していましたが、B の複製が元の B の真隣にあり冗長性が成立していなかったため、2026-12-18 22:33 の本人承認で B／V に訂正しました）。狙いは**冗長性**で、反対側の手の担当文字（右手側の Y／H／B、左手側の T／G／V）も中央の複製キーで一応打てるようにしています。記号キーは各段2個。当初、中身は低頻度記号のみでした（JP: Q段 〜・、A段 ＝・※、Z段 ＋・％／EN: Q段 ~・`、A段 |・^、Z段 <・>）が、使用頻度が低いという本人の指摘（2026-12-18 22:21）で、タップ記号を実用頻度の高いものに差し替えました: JP は Q段 ！・？、A段 ：・、Z段 〜・＆。EN は Q段 !・?、A段 :・;、Z段 &・*。各キーのフリックはタップ記号と関連する記号で組み直しています（いずれも上下左右フリック＋長押し付き）。当初は記号キー1個（幅4）＋両脇に間隔1単位でしたが、中央が空いて見えるため、本人の指示（2026-12-18 22:06）で記号キーを2列（各幅3）にして間隔なく埋める形に変更しました。句読点は英字段の中央には置かず、下段に一本化しています（。は下段右側の単独キー、、は下段中央記号キーの左フリック）。
- **数字行**: 1〜5を左クラスタ、6〜0を右クラスタに置き、中央は左右対称に「ペアキー（幅3）／記号キー（幅4）／ペアキー（幅3）」とします（JP: 「」／〜／（）、EN: []／~／()、2026-12-18 22:24／22:25 の本人指示で JP／EN を同じ構造に統一）。ペアキーをタップすると両方のカッコが入り、カーソルが1つ戻ってカッコの内側に来ます。
- **下段**: ?123（幅4、x=0）／言語切替（幅4、x=4、JP／EN 両面で同じ x）／スペース左（幅8、x=8）／中央記号キー（幅6、x=16）／句点（幅2、x=22）／スペース右（幅3、x=24）／改行（幅3、x=27）。左下は ?123、その右に言語切替、その右にスペースという並びは本人の明示指示（2026-12-19 00:41／00:43／00:46）によるものです。句読点の単独キーは下段から外し、「、」は中央記号キー（JP「・」／EN「/」）の左フリックに寄せました（句点「。」は従来どおり単独キー）。右側は句点・スペース右・改行が右親指ゾーン（x≥22）に完全に収まります。中央記号キーは、句点の位置（x=22、右親指ゾーンの条件で固定）までの間を記号キーで埋めるため幅6にしています。
- **Q統合（JPのみ）**: ローマ字入力で使わない Q を廃止し、W に統合（W は幅4）。EN は Q を残すため、英字位置の JP／EN の差は Q／W 周辺のみで、他の英字と数字の位置は完全一致です。
- **記号フリック統合**: 全英字キーに flick_qwerty と同じ記号フリック割り当てを載せ、記号面へ遷移しなくても記号が打てます（これが記号面を後回しにできる根拠です）。
- **カッコペアキー**: 数字行中央のカッコはペアキー化。タップ＝両方のカッコを入力、左フリック＝開きだけ、右フリック＝閉じだけ。
- **スペース**: 左右2分割で、両方ともカスタムキーに統一（タップ＝半角スペース、左半分は左フリック＝カーソル−1、右半分は右フリック＝カーソル+1、どちらも長押し＝カーソルバー切替）。当初は左半分を system の次候補キーにする混在案でしたが、本人が「次候補は不要」と明言したため（2026-12-19）、混在案は廃止しました。これで、変換中に右スペースを押すと次候補でなく空白になる非対称性も解消しています。
- **端キー**: 画面端に接するキーには外向きフリックを付けていません（端では外方向へのフリックがしづらいため）。外した記号は長押し側に残しています。

### iPad版の制約

- カッコペアキーをタップすると、両方のカッコが入力されたあとカーソルが1つ戻り、カッコの内側にカーソルが来ます（press_actions に input と move_cursor −1 を並べた複合アクションで実装。CustardKit の press_actions は CodableActionData の配列であり、複合指定が可能です。実機での実行順・変換中の挙動は未検証）。左フリック＝開きカッコのみ、右フリック＝閉じカッコのみです。
- スペースは次候補キーとしては使えません（混在案の廃止時に本人が不要と明言したもの）。候補の選択は候補バーのタップ等で行います。
- 実機（iPad + azooKey）でのフリック発火・スペースの実挙動は未検証です。

### 保留項目

- iPad 用記号面（sym1／sym2）は**今後追加予定の保留項目**で、今回のセットには含めていません。?123 は azooKey 組み込みの記号面へ遷移します。

## ファイル

- `flick-qwerty.json`（6タブ combined）/ `flick-qwerty-jp.json` / `flick-qwerty-en.json` / `flick-qwerty-jp-sym1.json` / `flick-qwerty-jp-sym2.json` / `flick-qwerty-en-sym1.json` / `flick-qwerty-en-sym2.json` — flick_qwerty（combined／個別。sym1＝?123面、sym2＝=\<面）
- `gboard-copy.json`（6タブ combined）/ `gboard-copy-jp.json` / `gboard-copy-en.json` / `gboard-copy-jp-sym1.json` / `gboard-copy-jp-sym2.json` / `gboard-copy-en-sym1.json` / `gboard-copy-en-sym2.json` — コピー版（combined／個別）
- `flick-qwerty-ipad.json`（2タブ combined）/ `flick-qwerty-ipad-jp.json` / `flick-qwerty-ipad-en.json` — iPad版（combined／個別）
- `SPEC.md` — 仕様・調査出典・記号マップ・シフト挙動の調査記録
- `validate.py` / `check.sh` — JSONの整合性チェック（下記）
- `previews/` — 全14タブのレイアウトプレビュー画像（`tools/render_preview.py` でJSONから生成）
- `tools/CustardValidator/` — CustardKit の Codable 型でJSONをデコード検証する小さなSwift製CLI（依存は GitHub 上の [azooKey/CustardKit](https://github.com/azooKey/CustardKit) を参照）

## 読み込み手順

1. 使いたい combined JSON（`flick-qwerty.json`、`gboard-copy.json` または `flick-qwerty-ipad.json`）を iPhone で開ける場所へ置く（iCloud Drive 等）。
2. azooKey アプリ →「拡張」→「カスタムタブの管理」→「読み込む」→ ファイルを選ぶ。
3. 読み込まれたら「保存」。
4. キーボードで変換候補欄を長押ししてタブバーを表示し、「Flick QWERTY JP」「Gboard Copy JP」等を選ぶ。

改名に伴い identifier が変わったため、旧版を読み込んだことがある場合は上書きされず、新しいタブとして追加されます。旧『Gboard JP v2』『Gboard EN v2』タブ（記号面を含む）は、azooKey のカスタムタブ管理から削除してください。

## 使い方メモ

- flick_qwerty: 数字は最上段の専用行。記号は各英字キーを上／下フリック（長押しでも可）、または下段の ?123 から記号面（1面目）→ =\< で2面目、?123／ABC で戻る。JPの句読点は下段の「、。」キー（フリックで 。？！…）。JP記号面は $ の位置が ¥（$ は ¥ のフリック／長押し）。
- コピー版: Gboard通り、最上段 Q〜P のフリック／長押しで数字、英字キーのフリック／長押しで記号、記号面は ?123 から専用タブ（1面目）→ =\< で2面目、?123／ABC で戻る。JP記号面は $ の位置が ¥（$ は ¥ のフリック／長押し）。JPメインの下段は実物の順序（?123／「、」キー（長押しで絵文字）／EN切替／スペース／「。」／◀／▶／改行）で、「ー」は2段目末尾の専用キーです。
- シフトキー: タップで大文字／小文字を切り替え（持続）、上フリックで Caps Lock ON。Gboard式の「1回押し＝次の1文字だけ、ダブルタップ＝Caps固定」は Custard の仕様上再現できません（調査結果は SPEC.md の「シフトキーの挙動」節）。
- iPad版: 記号は英字キーのフリックが主経路です。?123 は azooKey 組み込みの記号面へ移動します（iPad用記号面は保留項目）。スペースは左右2分割で、両方ともカスタムキーです（タップ＝半角スペース、外向きフリック＝カーソル移動、長押し＝カーソルバー切替）。次候補キーとしては使えません。数字行中央のカッコキーはペア入力（タップ＝両方、左フリック＝開きのみ、右フリック＝閉じのみ）です。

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
- Stage 1: `validate.py` — flick_qwerty／コピー版／iPad版の JSON構文・タブ項目・キー重なり・数字行・フリック記号マップ・ー／句読点キー・custard_version を機械チェック
- Stage 2: CustardKit の Swift Codable 型（Custard／[Custard]）で17ファイルをデコード検証（`tools/CustardValidator` の `custard-validate`。CustardKit 公式の単体検証CLIは存在しないため、CI の swift build/test が使う型そのものを利用しています）

## ライセンス

MIT License（LICENSE ファイル参照）。azooKey／CustardKit 本体はそれぞれのプロジェクトのライセンスに従います。
