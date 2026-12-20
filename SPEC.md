# SPEC — azooKey Gboard風QWERTYカスタムタブ（flick_qwerty＋完全コピー版）

## 版の構成
- **flick_qwerty（オリジナル版）**: `flick-qwerty.json`（JP `flick_qwerty_jp` / EN `flick_qwerty_en`、display_name「Flick QWERTY JP」「Flick QWERTY EN」）。数字専用行＋記号フリック統合。記号面の専用タブ（`flick_qwerty_jp_sym1/sym2`、`flick_qwerty_en_sym1/sym2`）も含む計6タブ構成。
- **完全コピー版**: `gboard-copy.json`（JP `gboard_copy_jp` / EN `gboard_copy_en`、display_name「Gboard Copy JP」「Gboard Copy EN」）。Gboardデフォルト状態の忠実再現。
- 初期版（4行・最上段フリック数字のみ）から旧称 gboard-qwerty へ改訂した際は identifier は不変だった。2026-12-18 に flick_qwerty へ改名し、identifier も変更した（旧タブとは別タブとして追加される）。

## 調査結果（出典付き、2026-12-18確認）
### ローマ字入力の原則
- 長音「ー」はローマ字入力ではハイフンキー `-` の入力（ko-hi- → コーヒー）。句読点は `,` キー→「、」／`.` キー→「。」に割り当てられるのがローマ字入力の標準。
  - 出典: rikee.jp「How to Type in Japanese」(https://rikee.jp/en/blog/japanese-input-method/)、naraio.app Japanese keyboard online、nihongo-picks.pages.dev（いずれも2026-12-18検索で確認）
### Gboard 12キーの句読点キー（フリック配置の参考）
- 右下の句読点キー：タップ＝「、」、左フリック＝「。」、上＝「？」、右＝「！」。長音は「わ」右フリック（12キー）。
  - 出典: パソニュー（Gboard実機画面解説、https://pasonyu.com/smartphone-keyboard-settings/）、Android公式ガイド（android.com/intl/ja_jp/articles/129）
### azooKey組み込み qwertyJapanese（最重要の一次情報）
- 出典: azooKey/azooKey `AzooKeyCore/Sources/KeyboardViews/Custard/QwertyCustards.swift`（main, commit b86ae27d7ef5414857f40f1f6bb6511f063903f6、GitHub APIで全文取得）
- JP: **2段目（A段）の末尾キー（10列グリッドの x=9）に「ー」キー**を置き、その長押しバリエーションが [ー, 。, 、, ！, ？, ・]。つまりJP QWERTYでは ー と句読点がこの1キーに集約されている。
- EN（shift bottom 配置時）: 2段目末尾は「.」キーでバリエーション [., ,, !, ?, ', \"]。
- 下段（10列換算）: 言語切替 1.4 / 動的切替 1.4 / スペース 4.4 / enter 2.8。3段目: 言語切替キー x=0 幅1.4、Z〜M は x=1.5 開始、delete x=8.6 幅1.4。
- 組み込みは pc_style＋custard_version 1.2。本プロジェクトはフリックを効かせるため tenkey_style＋version 1.0 を維持する（意図的な差分）。
### Gboard長押し記号マップ（数字行あり／なし）
- dCode「Android Keyboard Long Press」(https://www.dcode.fr/keyboard-android-long-press): 掲載表は**数字行あり**状態のマップで、同ページが「数字行がない場合は数字が最上段キーの長押しに移る」と明記。flick_qwertyのマップはこの表を採用（W の x 表記は乗算記号 × として採用）。
- 数字行なし状態の先頭記号マップはGoogle公式の一覧表が公開されていないため、Gboard解説記事群（techiseasy: "holding M gives ?" 等）と実機のヒント表示等の実例から復元した古典マップをコピー版に採用（下表）。

### Gboard日本語QWERTY実レイアウト（2026-12-18 追加調査、JP合わせ改修の基準）
- 一次資料として実機スクリーンショットを確認した：パソニュー「スマホのキーボード設定と打ち方」（Galaxy S24 FE／Android 15／Gboard、https://pasonyu.com/smartphone-keyboard-settings/ ）の冒頭画像が日本語QWERTY面そのもので、以下の並びを目視確認した。
  - y=0（1段目）: Q〜P、各キー右上に数字ヒント 1〜0（長押し数字）
  - y=1（2段目）: A〜L の右端に**横棒の専用キー**がある（ラベルは棒線表示。ローマ字入力ではこのキーが長音「ー」になる。ローマ字入力の原則として「ー＝ハイフンキー」とする出典とも一致：NameFerry「日本語キーボードの使い方」、学習サイト learningbird.ai 等）。**つまり「2段目末尾のーキー」は azooKey組み込みの流儀ではなく、Gboard日本語QWERTY実物にも存在する配置**だった（従来の本SPECの「組み込み踏襲」という位置づけを訂正する）。
  - y=2（3段目）: shift（幅広）／ Z〜M ／ delete（幅広）
  - y=3（下段）: **あa1（三状態キー）／ ☺＋、の複合キー ／ 🌐（言語切替）／ スペース（「日本語」ラベル）／ 。キー ／ ◀ ／ ▶（カーソル移動）／ enter（幅広）**。この順序と構成がJP下段の最大の特徴で、ENの下段（?123／,／space／.／絵文字／enter）とは異なる。
    - あa1 は「三状態キー」有効時の表示で、タップごとに 日本語→英字→数字・記号 と切り替わる（出典：solodc2017「Gboardの設定画面詳説」https://solodc2017.com/g-pixel/a16-gboard-settings/ ）。無効時は ?123 系の切替キーになる。
    - ☺＋、の複合キーは、絵文字キー表示設定が有効なとき 、キーが絵文字と複合になる形。タップ＝「、」が本実装の解釈（資料でタップ／長押しの割当を明記したものは確認できず、**差異あり**として記録する）。
    - カーソルキー ◀▶ は下段に常設される（JP面の特徴）。
- Android版／iOS版の差：本改修は上記 Android版（実画面で確認できた方）を基準に採用した。iOS版Gboardの日本語QWERTYは下段の構成が異なり（カーソルキー ◀▶ は無く、モード切替は ?123 系、🌐はiOS側のキー列に分離される等）とされるが、段構成を明記した確度の高い資料を確認できなかったため、iOS版の詳細は**資料により差異あり**として断定しない。2段目末尾の横棒キーの存在は両版共通とみられる（ローマ字入力の原則からの裏付け）。
- 記号面（JP版）：JP固有の差として確度高く確認できたのは (1) 1面目2段目の通貨が ¥（$ の位置）、(2) 下段の句読点が 、／。 の2点で、どちらも実装済みだった。！？の全角化や「」等の日本語記号の段内配置については、段構成を明記した資料を確認できず**差異あり**として、現行の共通レイアウト（ENと同一の段構成＋上記2点）を維持する。
- この調査に基づく改修（2026-12-18）：
  - コピー版JP：ー キーのフリック句読点（、。！？）を廃止し単機能寄りに変更（フリック／長押し＝「-」。Gboardの単機能キーに対するCustard側の最接近代替で、ローマ字変換中は「-」も「ー」になる）。下段を実物の順序に再構成：?123幅3 ／ ☺・、複合キー幅2（タップ=、、長押し=絵文字タブへ move_tab）／ EN切替幅2（🌐の位置）／ スペース幅4 ／ 。幅2 ／ ◀幅2（move_cursor -1）／ ▶幅2（move_cursor +1）／ enter幅3。キー数は 36→37。
    - 代替である旨：あa1 の三状態サイクル（JP→EN→記号）は Custard の1キーでは再現できないため、?123（記号）と EN（言語）を実物の左→右順に分離した。スペースの「日本語」ラベルは system キー（next_candidate）のため変更不可。
  - flick_qwerty JP：土台を実物に合わせた（A段を x=0 開始にし、ー キーをZ段からA段末尾 x=18 へ移動。Z段は shift／delete を幅3にしGboardの比率へ。下段を ?123／句読点フリックキー／タブ切替／スペース／◀／▶／絵文字／enter の順に再構成しカーソルキーを追加、キー数 45→47）。flick_qwertyの指定済み要素（数字行・英字フリック記号・ー専用キー・下段の句読点フリックキー）は維持した。衝突・残差分は本節末尾と「flick_qwerty レイアウト」節に明記する。

## flick_qwerty レイアウト（grid_fit 20×5、tenkey_style、custard_version 1.0）
- y=0 数字行: 1〜0 各幅2、タップのみ（フリック／長押しなし）
- y=1: Q〜P 各幅2（記号フリック）
- y=2 JP: A〜L 各幅2、x=0開始 ＋ **「ー」キー幅2（x=18、A段末尾＝Gboard JP実物の位置）**
  - 「ー」キー: タップ＝ー、フリック 左=、 上=。 右=！ 下=？（azooKey組み込みの長押しバリエーション [。 、 ！ ？ ・] をフリックに読み替え。・は H のフリックに配置済み）。flick_qwertyの指定要素として維持（コピー版の単機能寄せとは異なる）
- y=2 EN: A〜L 各幅2、x=1開始（中央寄せ、従来通り）
- y=3 JP: shift(upper_lower)幅3 / Z〜M 各幅2（x=3開始）/ delete幅3（Gboard JP実物の比率に合わせた）
- y=3 EN: shift幅3 / Z〜M 各幅2（x=3開始）/ delete幅3（従来通り）
- y=4 JP: **?123幅2（move_tab custom → `flick_qwerty_jp_sym1`）** / **句読点キー幅3（タップ=、、左=。 上=？ 右=！ 下=…、Gboard 12キーの「、。?!」キー方式を QWERTY 下段に移植）** / 相手タブ切替幅3 / next_candidate幅4 / カーソル◀幅1（move_cursor -1）/ カーソル▶幅1（move_cursor +1）/ 絵文字幅2 / enter幅4（Gboard JP下段の左→右順に再構成。カーソルキーは実物より細い幅1＝グリッド整数幅の制約）
- y=4 EN: 相手タブ切替幅3 / ?123幅2（move_tab custom → `flick_qwerty_en_sym1`）/ 「,」幅2 / next_candidate幅5 / 「.」幅2 / 絵文字幅3 / enter幅3
- ?123 キーは当初 flick_qwerty で廃止したが、後に**記号面専用タブとセットで復活**した（下記「flick_qwerty 記号面」節）。記号入力はフリック統合と記号面の二経路併存が flick_qwerty の形。メインのキー数は JP 47キー／EN 45キー。
- flick_qwerty JP で指定済み要素と衝突して残した差分（Gboard JP実物との差）：(1) 数字行（y=0）は実物デフォルトに無いが flick_qwerty の指定要素として維持。(2) 英字キーの記号フリックは実物の長押し記号の代替として維持（実物はフリック入力自体が無い）。(3) ー キーの句読点フリック（、。！？）は実物では単機能キーだが、flick_qwerty の指定要素として維持。(4) 下段の句読点フリックキーは実物の「☺＋、複合キー」とは別設計（タップ＝、＋4方向フリック）として維持し、絵文字は独立キーのまま（実物は複合キー）。(5) 下段のキー順は実物に寄せたが、タブ切替（🌐相当）は句読点キーの後ろに置いた（実物は ☺＋、 の後ろ＝句読点の後ろで実質同順）。

### flick_qwerty 記号マップ（フリック上・下同一＋長押し start にも併記、ラベルは main_and_directions で上下に表示）
EN（dCode表そのまま）: A=@ B=; C=\" D=$ E=÷ F=% G=^ H=& I=> J=* K=( L=) M=¿ N=¡ O=[ P=] Q=+ R== S=# T=/ U=< V=: W=× X=' Y=_ Z=-
JP差し替え（10キーのみ。英字段の位置関係を大きく崩さない範囲で日本語頻用記号へ）:
| キー | EN | JP | 理由 |
|---|---|---|---|
| D | $ | ¥ | 日本では通貨記号は¥が主 |
| G | ^ | 〜 | 波ダッシュは日本語頻用 |
| H | & | ・ | 中黒は日本語頻用 |
| K | ( | （ | 全角括弧 |
| L | ) | ） | 全角括弧 |
| C | \" | 「 | 鉤括弧（開始） |
| V | : | 」 | 鉤括弧（終了）。Cと対で括弧の並びを維持 |
| B | ; | ； | 全角セミコロン |
| N | ¡ | ！ | 逆さ→通常の感嘆符（全角） |
| M | ¿ | ？ | 逆さ→通常の疑問符（全角） |

## 完全コピー版レイアウト（grid_fit 20×4、数字行なし）
- y=0: Q〜P。フリック上・下＋長押し start = 数字 1〜0（v1方式）、ラベルは main_and_directions で上下に数字を表示
- y=1 JP: A〜L を x=0 開始で並べ、**末尾 x=18 に「ー」キー**（Gboard日本語QWERTY実物にも2段目末尾に横棒の専用キーがあることを実機スクリーンショットで確認。上記「Gboard日本語QWERTY実レイアウト」節。タップ=ー、フリック 上・下＝「-」、長押し＝「-」＝単機能キーへの最接近代替）
- y=1 EN: A〜L を x=1 開始（中央寄せ、末尾キーなし）
- y=2: shift幅3 / Z〜M 各幅2 / delete幅3
- y=3 EN（Gboard式下段）: 相手タブ切替幅3 / ?123幅2（move_tab custom → 自言語の記号面 sym1）/ 「,」幅2 / next_candidate幅6 / 「.」幅2 / 絵文字幅2 / enter幅3
- y=3 JP（Gboard日本語QWERTY実物の下段順）: ?123幅3（move_tab custom → `gboard_copy_jp_sym1`。実物のあa1三状態キーの記号側の代替）/ ☺・、複合キー幅2（タップ=、、長押し=絵文字タブ。ラベル main=☺ sub=、）/ EN切替幅2（実物の🌐の位置）/ next_candidate幅4 / 「。」幅2 / ◀幅2（move_cursor -1）/ ▶幅2（move_cursor +1）/ enter幅3。JPメインは計37キー
- 記号マップ（数字行なし状態）: A=@ S=# D=$ F=% G=& H=- J=+ K=( L=) Z=* X=\" C=' V=: B=; N=! M=?（フリック上・下＋長押し start に割当、ラベルは main_and_directions で上下に表示）。JP/EN共通（Gboard JP QWERTYのヒント記号も同系のため）

## 共通仕様・制約
- key_style は両版とも tenkey_style（pc_style では flick_variation が無視されるため。CustardKit公式コードの警告に基づく）
- tenkey_style では longpress_variation が使えない。長押しは longpress_actions.start の単一アクションで代替
- 検証: validate.py（構造・配置・フリックマップ・追加キー）＋ CustardKit Codable デコード（tools/CustardValidator）。`./check.sh` で一括実行できる

## コピー版 記号面（専用タブ化、2026-12-18追加）
再現度を上げるため、コピー版の ?123 遷移先を azooKey標準 `flick_numbersymbols` から自作の記号タブへ差し替えた。

### 調査（出典）
- Gboard記号面は2ページ構成：?123 で1ページ目（数字＋日常記号）、=\< で2ページ目（通貨・数学・括弧・©®™・°等）。出典: SymbolHub「How to Type Symbols on Android (Gboard & Samsung)」(https://symbolhub.getinfotoyou.com/guides/how-to-type-symbols-on-android.html)、howtotypethis.com「Special Characters on Android」、altcodeunicode.com。Google公式の一覧表は非公開で、段ごとの完全な並びを明記した一次資料はない。
- 2ページ目の記号列は SymbolHub の一覧を採用：`~ ` | • √ π ÷ × ¶ ∆ £ ¢ € ¥ ^ ° = { } \ % © ® ™ ✓ [ ] < >`（∆ は U+2206 INCREMENT と同ページが注記）。
- 1ページ目は AOSP 系キーボード以来の標準並び（数字段／@ # $ % & - + ( )／=\<＋* " ' : ; ! ?＋delete）を採用。`_` は1ページ目にあるとする資料（ぱんだツールズ）と2ページ目にあるとする資料があり**資料により差異あり**。本実装は1ページ目2段目の末尾に `_` を配置した。
- `/` と `<` `>` の段内位置も資料で割れるため、記号自体は落とさず補完配置した：`/` は1ページ目 `?` キーのフリック、`<` は2ページ目 `[` のフリック、`>` は `]` のフリック。いずれも「Gboard実レイアウトの確定情報」ではなく補完であることを明記する。
- JP／EN差：Gboard JP の記号面では通貨が ¥ 中心になる。本実装では JP sym1 の2段目で `$` の位置を `¥` に置換し、`$` は ¥ キーのフリック／長押しに残した。その他の段は JP／EN共通（Gboardでも大半が共通）。全角句読点は下段の 、／。 で対応。
- JP記号面の再確認（2026-12-18、JP合わせ改修時）：段構成を明記したJP固有の資料は追加で確認できなかったため、記号面のJP差は上記の ¥ 置換と下段 、／。 のみとし、段内の記号列は変更しない（！？の全角化等は未確認＝差異ありとして保留）。
- 長押しバリエーション（- の長押しで – —、$ の長押しで他通貨、数字の長押しで分数・上付き等）は tenkey_style では再現できないため未実装。3ページ目以降（矢印・ギリシャ文字等があるとする資料あり）も未実装。

### 記号タブのレイアウト（grid_fit 20×4、tenkey_style、custard_version 1.0、各35キー）
| 段 | sym1（?123面） | sym2（=\<面） |
|---|---|---|
| y=0 | 1 2 3 4 5 6 7 8 9 0（各幅2） | ~ ` \| • √ π ÷ × ¶ ∆（各幅2） |
| y=1 | @ # $ % & - + ( ) _（各幅2。JPは $→¥） | £ ¢ € ¥ ^ ° = { } \（各幅2） |
| y=2 | =\<（幅3、自言語sym2へ）／ * " ' : ; ! ?（各幅2）／ delete（幅3） | ?123（幅3、自言語sym1へ戻る）／ % © ® ™ ✓ [ ]（各幅2）／ delete（幅3） |
| y=3 | ABC（幅3、自言語メインへ）／ 、or ,（幅2）／ next_candidate（幅8）／ 。or .（幅2）／ 絵文字（幅2）／ enter（幅3） | 同左 |

- identifier: `gboard_copy_jp_sym1` / `gboard_copy_jp_sym2` / `gboard_copy_en_sym1` / `gboard_copy_en_sym2`。display_name: 「Gboard Copy JP 記号1」「Gboard Copy JP 記号2」「Gboard Copy EN Sym1」「Gboard Copy EN Sym2」。
- language／input_style の判断：記号タブは全て `language: "none"`、`input_style: "direct"`。根拠：azooKey組み込みの数字・記号タブは Tab.language が nil（言語なし）扱いで、変換対象にしない設計（azooKey/azooKey の Tab 定義）。Custard の "none" は「変換なし」に相当し、記号・数字が roman2kana 変換に巻き込まれずそのまま入る。JPメイン（roman2kana）から遷移しても記号が変換候補化しない点で、組み込み記号タブの挙動に最も近い。
- メイン側の変更：コピー版メイン2タブの ?123 キーを `move_tab custom → 自言語の sym1` に差し替え（system flick_numbersymbols は廃止）。ABC キーは `move_tab custom → 自言語メイン`。
- ファイル：combined `gboard-copy.json` は計6タブ（メイン2＋記号4）。個別版は従来2つ＋記号4つ（gboard-copy-jp-sym1.json 等）。


## flick_qwerty 記号面（専用タブ追加、2026-12-18）

コピー版に続き、flick_qwerty にも ?123 キーと記号面専用タブを追加した。

- 記号タブはコピー版の記号面（上記「コピー版 記号面」節）と**同一レイアウト・同一の記号並び・同一のJP/EN差**（grid_fit 20×4、tenkey_style、custard_version 1.0、各35キー、language "none"／input_style "direct"、JP sym1 の $→¥ 置換を含む）。コピー版の個別ファイルを土台に identifier／display_name／move_tab 遷移先を flick_qwerty セットへ読み替えて作成した。
- identifier: `flick_qwerty_jp_sym1` / `flick_qwerty_jp_sym2` / `flick_qwerty_en_sym1` / `flick_qwerty_en_sym2`。display_name: 「Flick QWERTY JP 記号1」「Flick QWERTY JP 記号2」「Flick QWERTY EN Sym1」「Flick QWERTY EN Sym2」。
- 遷移は flick_qwerty セット内で閉じる：メインの ?123 → 自言語 sym1、sym1 の =\< → 自言語 sym2、sym2 の ?123 → 自言語 sym1、両面の ABC → 自言語メイン（`flick_qwerty_jp` / `flick_qwerty_en`）。
- ファイル：combined `flick-qwerty.json` は計6タブ（メイン2＋記号4）。個別版は従来2つ＋記号4つ（flick-qwerty-jp-sym1.json 等）。コピー版は変更なし。
- フリック記号は従来どおり残してある。記号面はフリックで出しにくい記号（通貨・数学・括弧類）への到達経路として併存させる位置づけ。

## シフトキーの挙動（2026-12-18 調査、一次情報＝azooKey/azooKey の AzooKeyCore ソース）

目標とする挙動：1回押し＝次の1文字だけ大文字、2回押し（ダブルタップ）＝Caps Lock固定、もう1回で解除（Gboard／iOS標準式）。

### 現行JSONの定義
- flick_qwerty（flick_qwerty_jp／en）とコピー版メイン（gboard_copy_jp／en）の4タブとも、シフト位置のキーは system キー `upper_lower`（単体指定、variation なし）。

### upper_lower の実挙動（tenkey_style の場合）
- 根拠：AzooKeyCore `KeyboardViews/View/CustomKeyboard/CustomKeyboard.swift`。system `.upperLower` は key_style で分岐し、tenkey_style では `FlickAaKeyModel`、pc_style では `QwertyAaKeyModel` に割り当たる。本プロジェクトは全タブ tenkey_style なので FlickAaKeyModel が効く。
- FlickAaKeyModel（`KeyboardViews/View/UnifiedKey/KeyModels/Flick/FlickAaKeyModel.swift`）：
  - タップ：Caps Lock 中なら Caps 解除、それ以外は `changeCharacterType(.default)` ＝大文字／小文字の文字種トグル（1文字だけではなく、切り替えたまま持続するタイプ切替）。
  - 上フリック variation：Caps Lock ON（capslock アイコン）。
  - 長押し：なし。ダブルタップ：なし。
- つまり現行の挙動は Gboard 式ではない（ワンショットシフトなし、ダブルタップ Caps なし。Caps は上フリックで入る）。

### Gboard式そのもののモデルは本体に存在する
- `QwertyShiftKeyModel`（同 Qwerty フォルダ）：タップ＝ isShifted の ON／OFF（Caps 中なら Caps 解除）、ダブルタップ＝ Caps Lock ON、長押し＝ Caps Lock トグル。ラベルも shift／shift.fill／capslock.fill と状態連動。
- ワンショットの根拠：`Keyboard/Display/KeyboardActionManager.swift` の doAction(.input) が、isCapsLocked または isShifted かつ言語 en_US／el_GR のとき入力を大文字化し、入力のたびに `shiftStateOff` で isShifted を false に戻す。よって isShifted は「次の1文字だけ」が本体仕様。
- 組み込み QWERTY（`KeyboardViews/Custard/QwertyCustards.swift`、key_style は pc_style）は `.qwertyShift` を使用しており、組み込みでは Gboard 式が実現している。

### Custard JSON から qwerty_shift を使えない理由
1. 公開 CustardKit 仕様（azooKey/CustardKit、custard_version 1.0〜1.2）の `CustardInterfaceSystemKey` に `qwerty_shift` が存在しない（change_keyboard／enter／upper_lower／next_candidate／flick 系のみ）。実測：flick-qwerty-en.json の upper_lower を qwerty_shift に差し替えたテストファイルは custard-validate で DecodingError（invalid String value qwerty_shift）となり exit 1（現行ファイルは PASS）。
2. アプリ内蔵版 CustardKit（AzooKeyCore の CustardKit.swift）には `qwertyShift` があるが、`CustardInterface.validate()`（Codable の init から呼ばれる）が QWERTY 系システムキー（qwerty_shift 等）を `key_style == pc_style` かつ grid_fit の場合にのみ許可し、それ以外は `qwertySystemKeyRequiresPCStyleGridFit` を throw する。本プロジェクトのタブはフリック variation を使うため tenkey_style が前提で、条件を満たせない。

### 代替案の検討（いずれも実装せず）
- カスタムキーで press_actions に `toggle_caps_lock_state`（CodableActionData に実在。ActionUtils で isCapsLocked の toggle に変換される）を使う案：Caps の ON／OFF は作れるが、ワンショットシフト（isShifted を立てるアクション）は CodableActionData に存在しないため「1回押し＝次の1文字だけ」が作れず、Gboard 式にならない。
- メインタブを pc_style に変えて qwerty_shift を使う案：シフトは Gboard 式になるが、フリック variation は tenkey_style の機能という前提（プロジェクトの当初調査）と衝突し、本プロジェクトの核である数字・記号フリックが失われる／挙動が版依存になる恐れがある。トレードオフが大きいため実施しない。

### 結論
- 現行の tenkey_style のままでは、Custard JSON 側の手段でシフトを Gboard 式にはできない（コア実装＋仕様の制約）。JSON は変更しない。

## iPad版レイアウト（grid_fit 30×5、tenkey_style、custard_version 1.0、2026-12-18追加／同日グリッド30へ組み直し）

- 対象はメイン2タブ（`flick_qwerty_ipad_jp` / `flick_qwerty_ipad_en`、JP 60キー／EN 61キー）＋記号4タブ（各61キー、2026-12-19追加。下記「iPad版 記号面」参照）の計6タブ。結合 `flick-qwerty-ipad.json` ＋個別6ファイル。生成は tools/make_ipad.py。通常キー＝幅2＝1キー分。
- 設計条件（本人の明示、2026-12-18 21:30。これが正）: (1) iPad mini を右手・左手で持ち、スプリットキーボードとして使う。左手は左側、右手は右側を担当する。(2) **真ん中の三分の一（x=10〜20）はほとんど手が届かない。QWERTY のアルファベットキーを真ん中の三分の一に入れてはいけない**。中央に入れてよいのは記号などの低頻度キーだけ。(3) 親指が届くのは左右それぞれ端から4キー幅まで（左 x=0〜8／右 x=22〜30）。高頻度キー（句読点・スペース・改行）はこの範囲に置く。(4) 旧グリッド24版は幅広キー（T／Y／G／H／B／N、幅3）が中央三分の一にはみ出しており条件違反だったため、グリッド30で組み直した（記号列の中身だけの修正では不十分）。(5) 追加指示（2026-12-18 21:39／21:40）: 内側列の複製による冗長性を入れる。左クラスタ最内列（T列）と右クラスタ最内列（Y列）を中央ゾーン内に複製し、反対側の手の担当文字も中央で一応打てるようにする。これは条件(2)の例外として本人が明示したもの（届かない中央に必須キーを置くのではなく、両手どちらからでも打てる冗長キーのための配置）。複製列を追加する分は、キーの最小サイズの制約から、中央の記号キーを細くして吸収する。(6) 追加指示（2026-12-19 00:41／00:43／00:46）: 下段の左下は ?123 とし、その右に言語切替、さらにその右にスペースを並べる。あわせて次候補は不要とし、スペースは左右とも custom キーに統一する（混在案の廃止）。句読点の単独キーは下段から外し、「、」は下段中央記号キーの左フリックに寄せる。これらは条件(3)に対する例外で、本人の並び順の指示を優先した。(7) 追加指示（2026-12-19 00:56）: 最下段の右端は、右から Enter／句点／読点／スペースの順とする。スペースの分割は記号キーと同じ位置（旧下段中央記号キーの左端 x=16）で行い、スペース右はその記号キーの範囲（x=16〜22）を引き継ぐ。下段の中央記号キーは廃止し、「、」は単独キーとして句点の隣（x=22）に戻す（(6) で付けた中央記号キーの左フリックは重複のため削除）。(8) 追加指示（2026-12-19 01:07）: スペースの分割は記号キーと同じ位置、すなわち英字段中央の記号キー2個の境目 x=15 で行う。(7) の x=16 は差し替え。スペース左＝幅7（x=8〜15）、スペース右＝幅7（x=15〜22）で左右同幅とする。(9) 追加指示（2026-12-19 10:15、本人が検収提案を承認）: スペースのカーソル移動フリックは、左右どちらの半分にも両方向（左フリック＝−1／右フリック＝+1）を付ける。それまでは各半分に外向きフリックだけだったため、逆方向へ動かすには反対側の半分まで届かせる必要があった。どちらの手でもカーソルを両方向へ動かせるようにするもので、複製列（境界文字を向かい側に複製する）と同じ冗長性の原則による。配置・幅・タップ・長押しは不変。
- y=0 数字行: 1〜5（各幅2、左クラスタ）＋中央＋6〜0（各幅2、右クラスタ）。中央は左右対称（2026-12-18 22:24／22:25 の本人指示で JP／EN を同じ構造に統一）: ペアキー幅3（x=10）＋記号キー幅4（x=13）＋ペアキー幅3（x=17）。JP＝「」／記号キー「〜」（フリック＝左「・上…・右」・下～）／（）、EN＝[]／記号キー「~」（フリック＝左`・上^・右|・下\）／()。ペアキー: タップ＝両カッコ入力＋move_cursor −1（カーソルはカッコの内側に来る）、左フリック＝開きのみ、右フリック＝閉じのみ。複合アクションの可否は CustardKit のソースで確認済み: press_actions は [CodableActionData] の配列で、公式テスト（swift/tests/CustardKitTests/CustardInterfaceVariationKeyTest.swift）には press_actions に3つのアクションを持つキーの例があり、move_cursor（count 指定）も CodableActionData のケースとして存在する（swift/Sources/CustardActions.swift）。よって「入力＋カーソル移動」は仕様の範囲内で実装可能と判断した（実機での動作は 2026-12-20 に本人が実機（iPhone／iPad + azooKey）で動作を確認済み）。
- y=1 Q段: 左クラスタ＝JP は Q を W に統合（W 幅4）／E・R・T 幅2、EN は Q・W・E・R・T 幅2。右クラスタ＝Y・U・I・O・P 幅2（x=20〜28）。英字位置の JP／EN 差は Q／W 周辺のみ、数字位置は完全一致。
- y=2 A段: 左＝A・S・D・F・G 幅2、右＝H・J・K・L 幅2／末尾（x=28）は JP=「ー」・EN=「'」幅2。
- y=3 Z段: 左＝shift（upper_lower）幅2／Z・X・C・V 幅2、右＝B・N・M 幅2／delete 幅4（x=26）。
- 中央ゾーン（複製列＋記号キー2列）: 各英字段の中央10単位（x=10〜20）は、Y列の複製（幅2、x=10）／記号キー（幅3、x=12）／記号キー（幅3、x=15）／T列の複製（幅2、x=18）の並びで、間隔は置かない。行全体では「元の T列 → Y列の複製 → 記号キー → 記号キー → T列の複製 → 元の Y列」の順になる（並び順は 2026-12-18 21:46 の本人の訂正で確定。当初は「Y列の複製／T列の複製／記号キー」の順で実装したが、記号キーが T列の複製と元の Y の間に入り元の Y の左隣が T列の複製になっていなかったため訂正。その後 22:06 の本人の指示で、記号キー1個（幅4、x=13）＋両脇の間隔という形から、記号キー2個（各幅3）を間隔なく並べる形に変更）。複製列は段ごとに Q段＝Y（複製）・T（複製）、A段＝H（複製）・G（複製）、Z段＝B（複製）・V（複製）で、いずれも元キーと割り当てが完全に同一（タップ文字・記号フリック・長押しを含むキーオブジェクト全体が一致することを validate.py で照合）。元の T の右隣に Y列の複製、元の Y の左隣に T列の複製が来る形で、反対側の手の担当文字（Y／H／B と T／G／V）を中央からでも打てる冗長性を確保する。複製の原則は「各クラスタの境界文字を向かい側に複製する」こと（境界は Q段＝T／Y、A段＝G／H、Z段＝V／B。Z段の左端は shift のため左の境界は V。当初 Z段は N・B を複製していたが、B の複製が元の B の真隣にあって冗長性が成立していなかったため、2026-12-18 22:33 の本人承認で B／V に訂正）。記号キーは各段2個。当初は複製列導入前に2キーあった組（低頻度記号）を復活させていたが、本人の指摘（2026-12-18 22:21「もっと使う記号にして」）で、タップ記号を実用頻度の高いものに差し替え、フリックもタップ記号と関連する記号で組み直した: JP は Q段 ！（左‼・上⁉・右？・下!）／？（左！・上⁇・右⁈・下?）、A段 ：（左；・上…・右‥・下:）／・（左／・上＼・右｜・下：）、Z段 〜（左～・上…・右‥・下ー）／＆（左＊・上＃・右＠・下&）。EN は Q段 !（左¡・上‼・右?・下⁉）／?（左!・上⁇・右¿・下⁈）、A段 :（左;・上…・右·・下‥）／;（左:・上·・右…・下,）、Z段 &（左@・上#・右*・下§）／*（左×・上†・右·・下°）。いずれも central_key 方式（タップ＝主文字、4方向フリック、長押し＝上フリックと同じ文字）。句読点（、。／,.）は下段に一本化し（、／, も 。／. も下段右側の単独キー。2026-12-19 00:56 改訂で「、」は中央記号キーの左フリックから単独キーに戻した）、「ー」は A段末尾の専用キーと下段句読点キーのフリックで打つ。
- 英字キーの記号フリックは flick_qwerty と同一マップ（上・下フリック＋長押し start、ラベルは main_and_directions で上下に表示）。英字キーは W（JP、幅4）を除き全て幅2で、幅広キー（1.5キー分）は廃止。端キー（x=0 または x=30 に接するキー）には外向きフリックを付けない（削除した記号は長押し側に残置。例: JP A段末尾の「ー」は右フリックなし）。
- y=4 下段（両面同形）: ?123 幅4（x=0、move_tab system → flick_numbersymbols）／言語切替 幅4（x=4、両面で x 一致、move_tab custom → 相手の iPad タブ）／スペース左 幅7（x=8〜15、custom）／スペース右 幅7（x=15〜22、custom）／読点 幅2（x=22、JP「、」／EN「,」、タップのみ）／句点 幅2（x=24、JP「。」／EN「.」、タップのみ）／enter 幅4（x=26）。左側の並び（左下＝?123、その右に言語切替、その右にスペース）は本人の明示指示（2026-12-19 00:41／00:43／00:46）による。右端の並びは本人の明示指示（2026-12-19 00:56「最下段右端、右から Enter 句点 読点 スペース」）によるもので、右から見て enter／句点／読点／スペース右の順。**スペースの分割位置は x=15 で、これは英字段中央の記号キー2個の境目（記号キー1＝x=12〜15、記号キー2＝x=15〜18）と同じ位置であり、スペース左右は同幅7ずつで、分割点が記号キーの境目と縦に揃う**（本人の指示 2026-12-19 01:07「スペース区切りは記号の2段とかと一緒」。00:56 版の x=16＝旧下段中央記号キーの左端は差し替え）。下段の中央記号キー自体は廃止し、「、」は単独キーとして句点の隣に戻した（00:46 で付けた中央記号キー左フリック＝「、」は重複するため削除し、中央記号キーはタップのみに戻す以前にキー自体が無くなった。なお英字段中央の記号キー（各段2個）は従来どおり central_key 方式のままで変更なし）。切替キー2つが左親指ゾーン（x≤8）を占め、スペース左は x=8 開始となる（設計条件(3)に対する例外で、本人の並び順の指示を優先した）。右側は読点・句点・enter が右親指ゾーン（x≥22）に完全収納。キー数は変更なし（JP 60／EN 61）。
- ?123: move_tab custom → 自言語の iPad 記号面 sym1（2026-12-19に記号面を追加したため、それまでの move_tab system → `flick_numbersymbols`（azooKey 組み込み記号面）から切り替え）。
- スペース（本人改訂、2026-12-19 00:46／00:56／01:07／10:15）: 左右とも custom キー（タップ＝半角スペース入力、**左右どちらの半分でも左フリック＝move_cursor −1／右フリック＝move_cursor +1**、長押し＝toggle_cursor_bar、それ以外のフリックは付けない）。両方向フリックは 10:15 の改訂で追加したもので、どちらの手でもカーソルを両方向へ動かせる（複製列と同じ冗長性の原則）。それまでは各半分に外向きフリック（左半分＝左のみ、右半分＝右のみ）だけだった。分割位置は x=15（2026-12-19 01:07 の本人指示で、英字段中央の記号キー2個の境目と同じ位置に統一。左＝幅7（x=8〜15）、右＝幅7（x=15〜22）。00:56 版の x=16 は差し替え）。2026-12-18 の混在案（左＝system キー `next_candidate`／右＝custom）は、本人が「次候補は不要」と明言したため廃止した。混在案の非対称性（変換中に右スペースを押すと次候補でなく空白になる）も解消している。
- 検証: validate.py に iPad 項目（幾何・数字位置・ペアキー・記号ゾーン・**中央三分の一（x=10〜20）の英字は Y列／T列の複製キーのみ許可するアサーション（ipad_no_alphabet_in_center_third）＋複製キーが元キーと同一割り当てであることの照合（ipad_center_duplicates_match）**・英字／数字位置の JP／EN 一致・親指ゾーン・端フリック・スペース（両方とも custom）の構成・?123 遷移先）を追加し、check.sh のデコード対象にも追加済み（全PASS、exit 0）。
- 実機確認済み（2026-12-20、本人）: iPad + azooKey でのフリック発火・スペースの実挙動。

## iPad版 記号面（2026-12-19追加、本人の指示 10:22「記号のキー面も作ってくれ」）

当初は保留項目だった iPad 用記号面を制作し、保留は解消した。

- タブ: `flick_qwerty_ipad_jp_sym1`（表示名「Flick QWERTY iPad JP 記号1」）/ `flick_qwerty_ipad_jp_sym2`（同 記号2）/ `flick_qwerty_ipad_en_sym1`（「Flick QWERTY iPad EN Sym1」）/ `flick_qwerty_ipad_en_sym2`（同 Sym2）。各61キー。language "none"／input_style "direct"（スマホ版記号面と同じ判断）。tenkey_style＋grid_fit（30×5）、custard_version 1.0。生成は tools/make_ipad.py の build_sym。
- 骨格はメイン面と同一の分割レイアウト: 数字行（1〜5／6〜0＋中央）／記号3段／下段。記号段は各段とも 左クラスタ5キー（幅2）／境界複製（幅2、x=10＝右クラスタ最内キーの複製）／中央記号キー2個（幅3、x=12・x=15、central_key 方式）／境界複製（幅2、x=18＝左クラスタ最内キーの複製）／右クラスタ（1・2段目は5キー、3段目は3キー＋delete 幅4）で、メイン面の設計原則（頻出は左右の親指圏・端寄り、低頻度は中央、端キーは外向きフリックなし、複製は元キーと完全同一）を記号面にも適用した。
- 記号セットとフリック／長押し割り当ては、スマホ版 flick_qwerty の記号面（`flick_qwerty_jp_sym1/sym2`、`flick_qwerty_en_sym1/sym2`）を正として再利用した（Gboard の2面構成＝1面目 ?123 系／2面目 =\< 系、JP sym1 の ¥（$ はフリック／長押しに残置）等の差分を含む）。スマホ版の段構成（数字段＋2段）を iPad の記号3段へ割り付け直し、余った枠には中央記号キーのグループ（メイン面の SYMZONE と同じ ！？／：・／〜＆ 等）や JP の 『』【】※・矢印等の低頻度記号を置いた。スマホ版でフリック補完だった /（? のフリック）と < >（[ ] のフリック）もそのまま維持した。
- 数字行: 1〜5（左）／6〜0（右）はメインと同一位置。中央はメインと同形（ペアキー幅3 x=10／ペアキー幅3 x=17、JP＝「」と（）、EN＝[] と ()）で、中央の記号キー（幅4、x=13）の位置には**ページ切替キー**を置く: sym1 はラベル「=\<」で sym2 へ、sym2 はラベル「?123」で sym1 へ（move_tab custom、JP／EN 同位置）。
- 下段はメインと同形（幅・位置・スペース仕様まで同一で、スペースのキーオブジェクトがメインと一致することを validate.py で照合）: x=0 は文字面へ戻るキー（幅4、JP＝ラベル「あa1」で自言語メインへ／EN＝ラベル「ABC」で自言語メインへ、move_tab custom）、x=4 は言語切替（幅4、メイン面と同じ遷移先＝相手言語のメイン面）、スペース左右（幅7ずつ、分割点 x=15、両方向カーソルフリック＋長押しカーソルバー）、読点（幅2、x=22）、句点（幅2、x=24）、enter（幅4、x=26）。
- 遷移図: メイン ?123 → 自言語 sym1 ⇄ 自言語 sym2（数字行中央のページ切替）、記号面の下段左端 → 自言語メイン。メイン面の ?123 の遷移先は azooKey 組み込み記号面（system flick_numbersymbols）から自作 sym1 へ変更した。
- 検証: validate.py に記号面のアサーション（ipad_sym_*：タブ項目・幾何・数字位置・数字行のペアキー＋ページ切替・記号段の外側タップ列／複製同一性／中央グループ・スマホ版フリック／長押し extras の維持・delete・下段（戻るキー／切替先／スペース同一性）・move_tab 遷移先の完全一致・端フリック）を追加。check.sh のデコード対象に個別4ファイルを追加（全PASS、exit 0、validate.py 193件 PASS）。
- 実機確認済み（2026-12-20、本人）: iPad + azooKey での記号面のフリック発火・遷移の実挙動。

## iPad版 弧バリアント（2026-12-20追加、本人の本番化決定 11:52／複製列の指示 11:53）

本人が iPad のメモ帳スクショに描いた親指の到達範囲（弧）を実測し、英字クラスタをその範囲に合わせて再配置した独立バリアント。現行 iPad 版は置き換えない。

- タブ: `flick_qwerty_ipad_arc_jp`（表示名「Flick QWERTY iPad Arc JP」、55キー）/ `flick_qwerty_ipad_arc_en`（同 EN、55キー）。grid_fit 30×5、tenkey_style、custard_version 1.0。結合 `ipad/flick-qwerty-ipad-arc.json` ＋個別2ファイル。生成は tools/make_ipad_arc.py（現行本番タブのキーオブジェクトを複製・再配置する。ドラフト生成系 draft-ipad/arc/make_ipad_arc_draft.py が土台）。
- 実測（2026-12-20、メモ方眼24列×38行で弧の境界を段ごとに数値化。詳細はプロジェクト／VM の finger-range.md）: 届く範囲は下部のみで、上の段ほど端寄りしか届かず、下の段ほど中央まで届く。キー中心の安全範囲（30単位、マージン1.5単位）: 数字行 左≤6.1／右≥22.8、Q段 左≤8.1／右≥20.4、A段 左≤9.3／右≥19.3、Z段 左≤9.4／右≥19.1、下段 左≤8.2／右≥19.1（参考値）。
- ドラフト（draft-ipad/arc/）からの差し替え＝本人の明示判断2点: (1) **複製列を戻す**。ドラフトの「中央は死帯なので複製は全廃」という結論は本人が却下した（2026-12-20 11:53「y列とt列の冗長化」）。複製は実測の到達範囲の外（中央）に置くことになるが、それは本人の明示判断として扱う。配置は確立済みの境界複製スキーム: Q段＝Y複製（幅2、x=10）／T複製（幅2、x=18）、A段＝H複製／G複製、Z段＝B複製／V複製。複製は元キーと完全同一（validate.py の ipad_arc_duplicates_match でキーオブジェクト全体を照合）。複製の間（x=12〜18）は空きのままで、ドラフトで廃止した中央記号キーは戻さない。(2) **数字はフリックにしない**（2026-12-20 11:53 の追加訂正）。数字行は現行 iPad 版と完全同一: 1〜5（各幅2、x=0〜10）／中央はペアキー・記号キー・ペアキーの対称配置（JP: 「」幅3／〜幅4／（）幅3、EN: []幅3／~幅4／()幅3）／6〜0（各幅2、x=20〜30）。ペアキーのタップ＝両カッコ入力＋move_cursor −1 も現行版と同じ。ドラフトで新設した数字フリック（R 右フリック＝4、T 右フリック＝5、Y 左フリック＝6、U 左フリック＝7）は付けず、該当キーのフリックは現行 iPad 版の割り当てに戻した。数字 4・5・6・7 が実測の安全範囲の外に出る点は、複製列と同じく「数字は実キー優先」という本人の明示判断である。
- 英字段の配置: 両面の A段・Z段は、左右クラスタとも現行版と同位置。Q段は当初 JP が W を幅4→3に圧縮した形だったが、下記の 12:11 指示で差し替えた。下段は現行版と同一（言語切替の遷移先だけ弧版のペアに変更）。?123 は現行 iPad 版の記号面 sym1 へ遷移する（記号面の下段左端の戻り先は現行版メイン面であり、弧版には戻らない）。
- EN の !／? は記号面のまま（2026-12-20 11:52 の本人決定。N／M フリックの ¡／¿ は差し替えない）。
- Q段の更新（本人の追加指示、2026-12-20 12:11）: (1) **複製YをTにくっつける**。Q段の Y複製（x=10）を、元の T キー（x=8、幅2で 8〜10 を占有）の右に隙間なく隣接させ、左クラスタが …R・T・Y複製 と連続する形にした（QWERTY の T→Y の並びを左手側で再現する意図）。T複製（x=18）の位置と A段・Z段の複製は変更なし。EN はもともとこの配置で、検証で隣接を確認した。(2) **Qを復活させる（JP）**。JP の Q段は W に Q を統合した圧縮形（W幅3、E x=3／R x=5／T x=7）だったが、Q を独立キーに戻し、EN と同じ Q（x=0）・W（x=2）・E（x=4）・R（x=6）・T（x=8）（各幅2）の並びにした。JP 本番タブには Q キーが存在しないため、Q キーのボディは EN 本番タブの Q キーを流用した（電話版 flick_qwerty JP の Q キーとバイト単位で同一であることを確認済み）。W のボディも Q 統合前提を解いた幅2のものが電話版 JP の W キーと同一であることを確認済み。JP のキー数は 54→55。生成は tools/make_ipad_arc.py の JP_LAYOUT 差し替え＋ EN Q キーの注入（extra 引数）で対応。検証は validate.py に ipad_arc_qrow_shape（両面の Q段形状）／ipad_arc_ydup_adjacent_t（Y複製の T 隣接）／ipad_arc_jp_qw_match_phone（JP の Q／W ボディが電話版 JP と同一）を追加し、全PASS。
- 検証: validate.py に ipad_arc_* アサーション（タブ項目・幾何・数字行が現行版と完全同一・数字フリックなし・複製の同一性・中央記号キーの不在・段ごとの x プロファイル・下段が現行版と切替先以外同一・move_tab 遷移先）を追加。check.sh のデコード対象に弧版3ファイルを追加し、tools/render_all.sh（render_preview.py の既定対象）にも弧版を加えた（プレビュー22タブ）。全PASS（exit 0）。
- 実機確認済み（2026-12-20、本人）: iPad + azooKey でのフリック発火・実挙動。

## おふざけキーボード（2026-12-19追加、本人の指示 11:23。名称は 11:25 の本人の訂正で確定した正式名）

本人の仕様: 「中段 asdfghjkl のキーだけにして、上のキーはフリックで出す。めっちゃ背を低くできるキーボード。通常 qwerty base」。ホーム段だけを実キーにし、上段は上フリック・下段は下フリックで出す2段構成の超低背キーボード。土台はスマホ版 flick_qwerty。

- タブ: `ofuzake_jp`（表示名「おふざけキーボード JP」、ja_JP／roman2kana）/ `ofuzake_en`（同 EN、en_US／direct）。各15キー。tenkey_style＋grid_fit（20×2）、custard_version 1.0。生成は tools/make_ofuzake.py。
- y=0（文字段）: A〜L（各幅2、x=0,2,…,16）＋ delete（幅2、x=18、タップのみ・フリックなし）。
  - タップ＝ホーム段の文字（小文字入力、シフトは system upper_lower が担うのは土台と同じ）。
  - 上フリック＝上段: A→Q、S→W、D→E、F→R、G→T、H→Y、J→U、K→I、L→O（入力は小文字、フリックのラベルは大文字）。
  - 下フリック＝下段: A→Z、S→X、D→C、F→V、G→B、H→N、J→M。K／L の真下には下段の文字がないため句読点に割り当て: K→「、」／「,」、L→「。」／「.」。
  - 長押し＝記号（Gboard 数字行なしマップのホーム段）: A=@、S=#、D=$（JP ¥）、F=%、G=&（JP 〜）、H=-（JP ・）、J=+、K=(（JP （）。ラベルは main_and_directions（main=大文字、directions の上=上段の文字・下=下段の文字／句読点。長押し記号はキー面に表示されない。割り当ては不変）。
  - P の置き場: L の長押し＝P（2026-12-19 のラベル変更後はキー面に出ない。L のラベルは main_and_directions で上=O・下=句読点、JP は右=ー）。JP は追加で「ー」が要るため L の右フリック＝「ー」（L は右端キーではないので外向きフリック禁止原則には触れない）。EN の L は右フリックなし。L の長押しを P に充てたため、L の記号（)／））は未割り当て。
  - 左端の A と右端の delete には外向きフリックを付けない（従来原則どおり）。文字キーに左右フリックは付けない（JP の L 右フリックのみ例外）。
- y=1（機能段）: shift（幅3、system upper_lower）／ ?123（幅3、move_tab custom → 自言語の flick_qwerty 記号面 sym1）／言語切替（幅3、move_tab custom → 相手の ofuzake タブ。JP面のラベル「EN」／EN面のラベル「JP」）／スペース（幅7、custom: タップ＝半角スペース、左フリック＝move_cursor −1、右フリック＝move_cursor +1、長押し＝toggle_cursor_bar。iPad版スペースと同仕様で、次候補キーではない）／ enter（幅4、system）。
- 背の低さ: 土台の flick_qwerty は5段（数字行＋3段＋機能段）。おふざけは文字段＋機能段の2段で、アルファベット26文字＋句読点は全て2段内に収まる。
- 記号面の依存: 専用記号面は作らず、?123 は flick_qwerty の記号面（`flick_qwerty_jp_sym1`／`flick_qwerty_en_sym1`）へ遷移する。したがって ofuzake.json は flick-qwerty.json と併せて読み込む前提。記号面側の戻りキー（JP「あa1」相当の「ABC」キー等）は flick_qwerty 本体（`flick_qwerty_jp`／`flick_qwerty_en`）へ戻る仕様で、おふざけには戻らない（記号面は flick_qwerty 側の資産のため変更していない）。
- 検証: validate.py に ofuzake 項目（ofuzake_*：タブ項目・幾何（20×2 内・重なりなし）・ホーム段のタップ／上・下フリック／長押し／ラベル照合・実キーに Q段／Z段の文字や数字が存在しないこと・delete・機能段の並びと遷移先・スペース仕様）を追加。check.sh のデコード対象に ofuzake.json／ofuzake-jp.json／ofuzake-en.json を追加（全PASS、exit 0）。
- 実機確認済み（2026-12-20、本人）: iPhone + azooKey でのフリック発火・実挙動。

## 日本語フリック（かなテンキー、2026-12-20追加、本人の指示 13:39「普通の日本語フリックも作れるようにして」＋iPad は左右それぞれにフルテンキーで実測範囲内）

QWERTY とは別の入力方式として、かなテンキーのフリックキーボードを追加した。タブは2つ: 電話版 `japanese_flick_phone`（表示名「日本語フリック」）と iPad 左右フルテンキー版 `japanese_flick_ipad`（同「日本語フリック iPad」）。結合 `japanese-flick/japanese-flick.json` ＋個別2ファイル。生成は tools/make_japanese_flick.py。両タブとも ja_JP／direct／tenkey_style／custard_version 1.0。

### 仕様確認（一次情報、2026-12-20確認）
- 出典: azooKey/azooKey `AzooKeyCore/Sources/KeyboardViews/Custard/FlickJapaneseCustard.swift`（組み込み日本語フリックタブの定義そのもの、GitHub raw で全文取得）と、CustardKit の `json/howToMake.md`／`swift/sources/CustardActions.swift`（ローカル clone、pin 7bddc14）。
- 組み込みタブの構成: identifier `japanese_flick`、ja_JP／direct、custard_version 1.2、grid_fit 5×4（row_count=5＝横5セル、column_count=4＝縦4セル）、tenkey_style。かなは direct 入力で変換候補が出る（roman2kana ではない）。
- かなフリック割当（組み込みの flickSimpleInputs）: タップ＝あ段、左＝i段、上＝u段、右＝e段、下＝o段（例: た＝タップ、ち＝左、つ＝上、て＝右、と＝下）。や行は左＝「／右＝」（ゐゑは使わない）、わ行は左＝を／上＝ん／右＝ー（下フリックなし）。これは本人の指示文の Gboard 式割当（あ＝タップ、左い／上う／右え／下お）とも一致する。
- **濁点・半濁点・小書きの扱い（最重要）**: 「゛」「゜」の文字を入力して変換エンジンに処理させる方式ではない。Custard には専用アクション `replace_default` があり、`replace_type` に `default`／`dakuten`／`handakuten`／`kogaki`、`fallbacks` に後続候補を指定する（CustardKit `ReplaceBehavior`）。`default` のサイクルは定義コメントどおり あ→ぁ→あ、は→ば→ぱ→は、つ→っ→づ→つ、a→A→a。これが azooKey 標準の「小ﾞﾟ」キーの挙動そのものである。加えてシステムキー `flick_kogaki`（ユーザがカスタム可能な標準の小ﾞﾟキー。howToMake.md は grid_fit＋tenkey_style での利用を推奨と明記）があり、組み込みタブはこちらを使っている。本実装も組み込みに倣い `flick_kogaki` を採用した（`replace_default` はカスタムキーで同等品を作る場合の代替手段として MCP スキーマ側で対応済み。下記「MCP対応」参照）。
- 句読点キーもシステムキー `flick_kutoten` が標準（組み込みが使用）。タブ切替の `flick_star123_tab`／`flick_abc_tab`／`flick_hira_tab` も同様にフリック専用システムキーで、組み込みタブの左端列はこの3つ＋`change_keyboard`。
- 削除／スペースは組み込みでは custom キー（ヘルパー flickDelete()／flickSpace()、定義は AzooKeyCore の CustardKit.swift）: 削除＝ラベル system_image `delete.left`、color special、タップ delete(1)、長押し repeat delete(1)、左フリック＝smart_delete_default（ラベル system_image `xmark`）。スペース＝ラベル text「空白」、color special、タップ input 半角スペース、長押し start toggle_cursor_bar、左フリック move_cursor −1（長押し repeat あり）、上フリック input 全角スペース、下フリック input タブ文字。
- system_image ラベルは pin 済み CustardKit（7bddc14）の CustardKeyLabelStyle に存在し、デコード検証も通過した。

### 電話版レイアウト（grid_fit 5×4、19キー）
組み込みタブの忠実移植。列構成: x=0＝タブ列（☆123／abc／あいう／🌐 のシステムキー、組み込みの順）、x=1＝あ・た・ま＋小ﾞﾟ（system flick_kogaki）、x=2＝か・な・や・わ、x=3＝さ・は・ら＋、。？！（system flick_kutoten）、x=4＝削除（custom、flickDelete 複製）／スペース（custom、flickSpace 複製）／enter（system、高さ2で y=2〜3）。
組み込みとの差分は2点のみ: (1) かなキーとスペースキーのラベルを本プロジェクトの流儀（2026-12-19 の本人指示）で main_and_directions にし、フリック割当をキー面に表示する（組み込みは text ラベル。削除キーの system_image は組み込みどおり維持）。(2) custard_version はプロジェクト流儀で 1.0（組み込みは 1.2）。キー数・位置・割当は validate.py の jf_phone_* で組み込み定義と照合している。
記号面／英語面は専用タブを作らず、☆123／abc（システムキー）の遷移先である azooKey 組み込みの flick_numbersymbols／flick_english に任せる（組み込みタブと同じ設計）。組み込み面の「あいう」からは組み込みの日本語フリックタブへ戻るため、本タブへの復帰はタブバー経由になる（制約として README に明記）。

### iPad左右フルテンキー版レイアウト（grid_fit 30×5、41キー）
本人の訂正（2026-12-20 14:22「分割されたテンキーではなく、左のテンキー・右のテンキーみたいな感じ」）で作り直した。初版は1つのテンキーを左右に分割（左＝あ か さ た な／右＝は ま や ら わ）していたが、それは誤りで、正しくは左右それぞれの親指の届く範囲に完全なテンキー1式ずつを置く形（QWERTY 版の複製＝冗長化と同じ考え方）。識別子 `japanese_flick_ipad` は引き継ぎ、旧分割レイアウトは置き換えた。電話版は変更なし。
- テンキーブロック×2: 左ブロック x=0,3,6／右ブロック x=21,24,27（各キー幅3）。並びは電話版のブロックそのまま（列＝あ・た・ま／か・な・や／さ・は・ら、y=3＝小ﾞﾟ（system flick_kogaki）／わ／、。？！（system flick_kutoten））。右ブロックは鏡像にせず左と同一の並びにした（覚える配置を1つだけにするため）。フリック割当は電話版と同一で、かな10行が各ブロックに1つずつ（タブ内に2つずつ）あることを validate.py の jf_kana_flicks（count=2）が照合する。
- 各ブロックの機能キー: 下段 y=4 にスペース（flickSpace 複製、幅6、外側）と削除（flickDelete 複製、幅3、中央側）。どちらの手でも「かな入力→濁点→句読点→削除→スペース」が自側で完結する。カーソル移動は専用キーを置かず、電話版と同じくスペースのフリック（左フリック＝カーソル−1、長押し＝カーソルバー）で兼用する（初版にあったカーソル専用キーは廃止した）。
- 中央（x=9〜20）: 低頻度キーのみ。y=1＝（ ） 【 】、y=2＝・ 〜 … 々（いずれも幅3・タップのみ・フリックなし）。y=3＝タブ切替（☆123／abc／あいう／🌐、各幅3。電話版のタブ列を横並びにしたもの）。y=4＝Enter（system、幅6、x=12）を共有で1個。
- 到達範囲の判定（実測は finger-range.md。段ごとのキー中心の安全範囲＝弧バリアント節の表、マージン1.5単位）: クラスタ側キー（x+w≤9 または x≥21）の中心は全てマージンなし実測範囲内。マージン込み範囲に対する例外は最上段の中央寄り列の2キーだけ: 左ブロック「さ」（中心7.5、安全範囲 左≤6.1）と右ブロック「あ」（中心22.5、安全範囲 右≥22.8）。どちらも実測範囲（左7.6／右21.3）内にある「境界キー」として残置した（弧バリアントの EN T と同じ扱い。本人の判断待ちで、実機で押しにくければ再配置が要る）。右ブロックを鏡像にしていないため、境界キーは左右で異なる（左＝さ列／右＝あ列）点に注意。判定は validate.py の jf_ipad_reach が機械チェックする（範囲外が増えたら FAIL になる）。
- 判断点: (1) Enter は各ブロックへ複製せず中央共有にした（最下段中央＝左右どちらの親指からも等距離で、入力の確定は両手の合流点で押すのが自然なため）。(2) タブ切替は、最下段中央を Enter が使う都合で y=3 の中央行に置いた。(3) スペースは初版の「クラスタ直下 y=3・幅9」から「下段 y=4・幅6」に変更した（y=3 は電話版ブロックの わ行（小ﾞﾟ／わ／、。？！）に充てるため。ブロック構造の忠実さを優先した）。
### MCP対応（generate_keyboard のスキーマ拡張、後方互換）
従来スキーマで表現できなかった3点を mcp-server/azookey_custard_mcp/custard.py に追加した（いずれも追加のみで既存の入力形式は不変）:
1. アクションのショートハンド `{"replace_default": "default"}`（文字列＝replace_type）／`{"replace_default": {"replace_type": ..., "fallbacks": [...]}}`（オブジェクト）。従来は `{"type": "replace_default", ...}` の raw 形式でしか書けず、ショートハンド側は ACTION_FIELDS の汎用分岐で replace_type が落ちて検証エラーになっていた。
2. フリック先キーのラベルに raw ラベルオブジェクト（`{"type": "system_image", "system_image": "xmark"}` 等）を指定可能に（従来は text ラベルのみ）。あわせて検証側（Stage 1）も system_image ラベルを受け付けるよう拡張した（従来は unknown label type でエラー。CustardKit 本体は対応済み）。
3. フリック先キーの `longpress_repeat`（従来は longpress=start のみで、削除／カーソルの repeat が表現できなかった）。
表現力の検証: 電話版タブを宣言的レイアウトで generate_keyboard から再生成し、同梱タブと dict 単位で一致（キー／バリエーションの順序を正規化して比較）することを mcp-server/tests/smoke_test.py に組み込んだ（全PASS）。同梱キーボードへの追加は KEYBOARD_DIRS（custard.py／tools/sync_bundled_keyboards.py の両方）に japanese-flick を加え、同期スクリプトでコピー済み（list_keyboards は6種24タブになった）。

### 検証
- validate.py に jf_* アサーション（タブ項目・幾何・かなフリックマップ・電話版のシステムキー配置／削除・スペースの複製一致・iPad のクラスタ配置／中央かな不在／到達範囲）を追加。check.sh の Stage 2 デコード対象に3ファイルを追加し、全PASS（exit 0）。MCP の汎用 Stage 1 でも同梱30ファイル全てエラー・警告ゼロ。
- 実機確認済み（2026-12-20、本人）: iPhone／iPad + azooKey でのフリック発火・システムキー（flick_kogaki 等）の実挙動。
