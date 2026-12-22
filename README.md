# azooKey Gboard風QWERTYカスタムタブ

[azooKey](https://github.com/azooKey/azooKey) 用の Gboard 風 QWERTY カスタムタブ（Custard JSON）です。Gboard のようなフリック入力（最上段フリックで数字、英字キーのフリックで記号）が azooKey で使えるようになります。

Gboard-style QWERTY custom tabs (Custard JSON) for the azooKey Japanese keyboard: flick the top row for digits, flick letter keys for symbols, with dedicated Gboard-style symbol pages.

## 7つの版

- **flick_qwerty（オリジナル版）** `flick-qwerty/flick-qwerty.json` — 数字専用行（最上段）＋全英字キーに記号フリックを統合した独自版。JPは土台をGboard日本語QWERTYに合わせ、「ー」専用キーをA段末尾に、「、。?!」フリック句読点キーを下段に配置し、カーソルキー（◀▶）も備えます。さらに ?123 キーとGboard式記号面（専用タブ、言語別2面）も備え、フリックと記号面の二経路で記号が打てます。
- **完全コピー版** `gboard-copy/gboard-copy.json` — Gboardデフォルト状態の忠実コピーを目指した版。数字行なし（数字は最上段のフリック／長押し）、記号は数字行なし状態の長押しマップ、?123 切替あり。記号面も専用タブ（言語別2面）で再現しています。JPは実機スクリーンショットで確認した日本語QWERTYの並び（2段目末尾の「ー」キー、下段の句読点・カーソルキー配置）に合わせています。
- flick_qwerty／完全コピー版はどちらもメイン2タブ（JP／EN）＋記号4タブの計6タブ入り。identifier が違うので両方読み込んで使い比べできます。
- **iPad版** `ipad/flick-qwerty-ipad.json` — iPad（分割キーボード想定）向けの flick_qwerty 派生。グリッド30単位×5段、英字キーを左右のクラスタに寄せて中央三分の一には内側列の複製キーと記号だけを置く。メイン2タブ（JP／EN）＋記号4タブの計6タブ入り。詳細は下記「iPad版」節。
- **iPad版 弧バリアント（Arc）** `ipad/flick-qwerty-ipad-arc.json` — 本人の指の到達範囲（弧）の実測に合わせて英字クラスタを再配置した iPad版の独立バリアント。数字行と下段は iPad版と同一で、複製列は実測範囲外の中央に本人の判断で残してある。メイン2タブ（JP／EN）のみで、記号面は iPad版の記号面を流用。詳細は下記「弧バリアント」節。
- **おふざけキーボード** `ofuzake/ofuzake.json` — ホーム段（A〜L）のキーだけを実キーにした、2段だけの超低背キーボード。上段（Q〜P）は上フリック、下段（Z〜M）は下フリックで出す。メイン2タブ（JP／EN）のみで、記号面は flick_qwerty の記号面を流用します（併せて読み込む前提）。詳細は下記「おふざけキーボード」節。
- **日本語フリック** `japanese-flick/japanese-flick.json` — 普通の日本語フリック入力（かなテンキー）。電話版は azooKey 組み込みの日本語フリックタブの Custard 移植で、iPad版は左右それぞれの親指の到達範囲内に完全なテンキー1式ずつを置き、どちらの手でも全かなが打てる版。計2タブ（電話／iPad）。詳細は下記「日本語フリック」節。
- **Agent Control** `agent-control/agent-control.json` — AIコーディングエージェント操作専用の定型文／コマンドキーボード。クイック／コマンド／プロンプト（下書き）の3タブで、フリックにバリエーションを束ねたコンパクト設計（各タブ4行）。詳細は下記「Agent Control」節と `agent-control/README.md`。

## プレビュー

※ 画像は実機のスクリーンショットではなく、JSONの幾何情報から生成したレイアウト図です（生成: `tools/render_preview.py`）。小さい文字はフリック割り当て（置かれた位置＝フリック方向）と長押し割り当てを示します。

### flick_qwerty（オリジナル版）

![Flick QWERTY JP](flick-qwerty/flick_qwerty_jp.png)

![Flick QWERTY EN](flick-qwerty/flick_qwerty_en.png)

記号面（左: 1面目 ?123面 / 右: 2面目 =\<面）

JP:

<img src="flick-qwerty/flick_qwerty_jp_sym1.png" width="49%"> <img src="flick-qwerty/flick_qwerty_jp_sym2.png" width="49%">

EN:

<img src="flick-qwerty/flick_qwerty_en_sym1.png" width="49%"> <img src="flick-qwerty/flick_qwerty_en_sym2.png" width="49%">

### 完全コピー版

![Gboard Copy JP](gboard-copy/gboard_copy_jp.png)

![Gboard Copy EN](gboard-copy/gboard_copy_en.png)

記号面（左: 1面目 ?123面 / 右: 2面目 =\<面）

JP:

<img src="gboard-copy/gboard_copy_jp_sym1.png" width="49%"> <img src="gboard-copy/gboard_copy_jp_sym2.png" width="49%">

EN:

<img src="gboard-copy/gboard_copy_en_sym1.png" width="49%"> <img src="gboard-copy/gboard_copy_en_sym2.png" width="49%">

### iPad版

![Flick QWERTY iPad JP](ipad/flick_qwerty_ipad_jp.png)

![Flick QWERTY iPad EN](ipad/flick_qwerty_ipad_en.png)

記号面（左: 1面目 ?123面 / 右: 2面目 =\<面）

JP:

<img src=ipad/flick_qwerty_ipad_jp_sym1.png width=49%> <img src=ipad/flick_qwerty_ipad_jp_sym2.png width=49%>

EN:

<img src=ipad/flick_qwerty_ipad_en_sym1.png width=49%> <img src=ipad/flick_qwerty_ipad_en_sym2.png width=49%>

### iPad版 弧バリアント（Arc）

![Flick QWERTY iPad Arc JP](ipad/flick_qwerty_ipad_arc_jp.png)

![Flick QWERTY iPad Arc EN](ipad/flick_qwerty_ipad_arc_en.png)

### おふざけキーボード

![おふざけキーボード JP](ofuzake/ofuzake_jp.png)

![おふざけキーボード EN](ofuzake/ofuzake_en.png)

### 日本語フリック

![日本語フリック](japanese-flick/japanese_flick_phone.png)

![日本語フリック iPad](japanese-flick/japanese_flick_ipad.png)

### Agent Control

![Agent Control クイック](agent-control/agent_control_quick.png)

![Agent Control コマンド](agent-control/agent_control_command.png)

![Agent Control プロンプト（下書き）](agent-control/agent_control_prompt_draft.png)

## iPad版（flick-qwerty-ipad.json）

iPad mini を両手で持って分割キーボード的に使う想定の、flick_qwerty の派生セットです。メイン2タブ（JP／EN）＋記号4タブの計6タブで、グリッドは30単位×5段です（通常キー＝幅2＝1キー分）。

### 設計条件（2026-12-18 本人確定）

- **中央三分の一にアルファベットを入れない**: iPad mini を右手・左手で持つと、真ん中の三分の一（グリッドで x=10〜20）はほとんど手が届きません。QWERTY のアルファベットキーはこの範囲に1つも入れず、英字は左クラスタ（x=0〜10）と右クラスタ（x=20〜30）の中に完全に収めます。中央に入れてよいのは記号などの低頻度キーだけです。**例外（本人の追加指示、2026-12-18 21:39）**: 冗長性のため、最内列の複製キーだけは中央に置きます（下記「中央ゾーン」参照）。これは「届かない中央に必須キーを置く」のではなく、両手どちらからでも打てる予備キーを置くための明示指示による例外です。
- **親指は左右4キー幅まで**: 親指が届くのは左右それぞれ端から4キー幅まで（グリッドで左 x=0〜8／右 x=22〜30）。高頻度の句読点・スペース・改行はこの範囲に置きます（下段左側だけは本人の並び順の指示を優先し、?123 と言語切替が左ゾーンを占めます。下記「下段」参照）。

### 設計根拠

- **英字クラスタ**: 左クラスタ＝Q段 W／E／R／T（EN は Q／W／E／R／T）、A段 A／S／D／F／G、Z段 shift＋Z／X／C／V。右クラスタ＝Q段 Y／U／I／O／P、A段 H／J／K／L＋ー（EN は '）、Z段 B／N／M＋削除。英字キーは W（JP、Q統合のため幅4）を除き全て幅2に統一し、以前の幅広キー（1.5キー分）は中央三分の一にはみ出すため廃止しました。
- **中央ゾーン（複製列＋記号キー2列）**: 各英字段の中央10単位（x=10〜20）は、右手の最内列の複製（幅2、x=10）／記号キー（幅3、x=12）／記号キー（幅3、x=15）／左手の最内列の複製（幅2、x=18）、という並びで間隔なく埋めます。行全体では「元の T列 → Y列の複製 → 記号キー → 記号キー → T列の複製 → 元の Y列」の順になり、記号キーは複製2列の間に入り、元の Y の左隣は T列の複製になります（並び順は 2026-12-18 21:46 に本人の訂正で確定）。複製されるのは Q段＝Y・T、A段＝H・G、Z段＝B・V で、いずれも元キーと割り当て（タップ・記号フリック・長押し）が完全に同一です。複製の原則は「各クラスタの境界文字を向かい側に複製する」ことです（境界は Q段＝T／Y、A段＝G／H、Z段＝V／B。Z段の左端は shift なので左の境界は V です。当初 Z段は N・B を複製していましたが、B の複製が元の B の真隣にあり冗長性が成立していなかったため、2026-12-18 22:33 の本人承認で B／V に訂正しました）。狙いは**冗長性**で、反対側の手の担当文字（右手側の Y／H／B、左手側の T／G／V）も中央の複製キーで一応打てるようにしています。記号キーは各段2個。当初、中身は低頻度記号のみでした（JP: Q段 〜・、A段 ＝・※、Z段 ＋・％／EN: Q段 ~・`、A段 |・^、Z段 <・>）が、使用頻度が低いという本人の指摘（2026-12-18 22:21）で、タップ記号を実用頻度の高いものに差し替えました: JP は Q段 ！・？、A段 ：・、Z段 〜・＆。EN は Q段 !・?、A段 :・;、Z段 &・*。各キーのフリックはタップ記号と関連する記号で組み直しています（いずれも上下左右フリック＋長押し付き）。当初は記号キー1個（幅4）＋両脇に間隔1単位でしたが、中央が空いて見えるため、本人の指示（2026-12-18 22:06）で記号キーを2列（各幅3）にして間隔なく埋める形に変更しました。句読点は英字段の中央には置かず、下段に一本化しています（、。とも下段右側の単独キー。2026-12-19 00:56 の改訂で、「、」は下段中央記号キーの左フリックから単独キーに戻しました）。
- **数字行**: 1〜5を左クラスタ、6〜0を右クラスタに置き、中央は左右対称に「ペアキー（幅3）／記号キー（幅4）／ペアキー（幅3）」とします（JP: 「」／〜／（）、EN: []／~／()、2026-12-18 22:24／22:25 の本人指示で JP／EN を同じ構造に統一）。ペアキーをタップすると両方のカッコが入り、カーソルが1つ戻ってカッコの内側に来ます。
- **下段**: ?123（幅4、x=0）／言語切替（幅4、x=4、JP／EN 両面で同じ x）／スペース左（幅7、x=8〜15）／スペース右（幅7、x=15〜22）／読点（幅2、x=22）／句点（幅2、x=24）／改行（幅4、x=26）。左下は ?123、その右に言語切替、その右にスペースという並びは本人の明示指示（2026-12-19 00:41／00:43／00:46）によるものです。右端の並びは本人の指示（2026-12-19 00:56「最下段右端、右から Enter 句点 読点 スペース」）で、右から見て 改行／句点／読点／スペース の順にしました。**スペースの分割位置は x=15 で、これは英字段中央の記号キー2個の境目（記号キー1＝x=12〜15、記号キー2＝x=15〜18）と同じ位置**です（本人の指示 2026-12-19 01:07「スペース区切りは記号の2段とかと一緒」）。スペース左右は同幅7ずつになり、分割点が記号キーの境目と縦に揃います。（00:56 版では旧下段中央記号キーの左端 x=16 に合わせていましたが、01:07 の指示で x=15 に差し替えました。）下段の中央記号キー自体は廃止し、「、」は単独キー（タップのみ）として句点の隣に戻しました（00:46 で付けた中央記号キーの左フリックは重複のため削除）。右側は読点・句点・改行が右親指ゾーン（x≥22）に完全に収まります。
- **Q統合（JPのみ）**: ローマ字入力で使わない Q を廃止し、W に統合（W は幅4）。EN は Q を残すため、英字位置の JP／EN の差は Q／W 周辺のみで、他の英字と数字の位置は完全一致です。
- **記号フリック統合**: 全英字キーに flick_qwerty と同じ記号フリック割り当てを載せ、記号面へ遷移しなくても記号が打てます（これが記号面を後回しにできた根拠です）。記号面は2026-12-19に追加しました（下記「記号面」参照）。
- **記号面（2026-12-19追加）**: メインと同じ分割骨格の記号タブ4面（JP 記号1／記号2、EN Sym1／Sym2）。記号セットとフリック／長押し割り当てはスマホ版 flick_qwerty の記号面が正で、それを iPad の3記号段（左右クラスタ＋境界複製列＋中央記号キー2個）に割り付けています。数字行はメインと同形（1〜5／6〜0＋ペアキー）で、中央の記号キーの位置にはページ切替キー（1面目は「=\<」→2面目、2面目は「?123」→1面目）が入ります。下段はメインと同形で、左端は文字面へ戻るキー（JP「あa1」／EN「ABC」）、その右は言語切替（遷移先はメインと同じ）です。遷移は **メイン ?123 → 記号1 ⇄ 記号2（数字行中央のページ切替）、記号面の左下キー → 自分のメイン面** と閉じています。
- **カッコペアキー**: 数字行中央のカッコはペアキー化。タップ＝両方のカッコを入力、左フリック＝開きだけ、右フリック＝閉じだけ。
- **スペース**: 左右2分割で、両方ともカスタムキーに統一（タップ＝半角スペース、**左右どちらの半分でも左フリック＝カーソル−1／右フリック＝カーソル+1**、どちらも長押し＝カーソルバー切替）。フリックを両方向にしたのは、どちらの手（親指）でもカーソルを両方向へ動かせるようにするためで、英字段の複製列（境界文字を向かい側にも置く）と同じ冗長性の原則です（2026-12-19 本人承認。それまでは各半分に外向きフリックだけでした）。分割位置は x=15（英字段中央の記号キー2個の境目と同じ位置。詳細は「下段」参照）。当初は左半分を system の次候補キーにする混在案でしたが、本人が「次候補は不要」と明言したため（2026-12-19）、混在案は廃止しました。これで、変換中に右スペースを押すと次候補でなく空白になる非対称性も解消しています。
- **端キー**: 画面端に接するキーには外向きフリックを付けていません（端では外方向へのフリックがしづらいため）。外した記号は長押し側に残しています。

### iPad版の制約

- カッコペアキーをタップすると、両方のカッコが入力されたあとカーソルが1つ戻り、カッコの内側にカーソルが来ます（press_actions に input と move_cursor −1 を並べた複合アクションで実装。CustardKit の press_actions は CodableActionData の配列であり、複合指定が可能です。実機での動作は 2026-12-20 に本人が実機（iPhone／iPad + azooKey）で動作を確認済み）。左フリック＝開きカッコのみ、右フリック＝閉じカッコのみです。
- スペースは次候補キーとしては使えません（混在案の廃止時に本人が不要と明言したもの）。候補の選択は候補バーのタップ等で行います。
- 実機（iPad + azooKey）でのフリック発火・スペースの実挙動は、2026-12-20 に本人が実機（iPhone／iPad + azooKey）で動作を確認済みです。

### 記号面（2026-12-19 制作済み）

- iPad 用記号面（`flick_qwerty_ipad_jp_sym1` / `flick_qwerty_ipad_jp_sym2` / `flick_qwerty_ipad_en_sym1` / `flick_qwerty_ipad_en_sym2`）は、当初は保留項目でしたが2026-12-19の本人の指示で制作し、セットに含めました。?123 の遷移先は azooKey 組み込みの記号面から、この自作記号面（sym1）に切り替わっています。
- 遷移図: メイン（JP／EN）の ?123 → 自言語の記号1、記号1 の数字行中央「=\<」→ 記号2、記号2 の数字行中央「?123」→ 記号1、記号面の下段左端（JP「あa1」／EN「ABC」）→ 自言語のメイン面。記号面の言語切替はメイン面と同じ遷移先（相手言語のメイン面）です。

### 弧バリアント（iPad Arc、2026-12-20 追加）

本人が iPad のメモ帳に描いた親指の到達範囲（弧）のスクショを実測し、英字クラスタをその範囲に合わせて再配置した独立バリアントです。現行 iPad 版とは identifier が違うので、両方読み込んで使い比べできます。

- 数字行と下段は現行 iPad 版と同一構成です。**数字は全て実キー（タップキー）**で、ドラフトで試した「数字 4–7 のフリック格下げ」は本人の判断で撤回しました。4・5・6・7 が実測の安全範囲の外に出る点は、数字は実キー優先という本人の明示判断によるものです。
- 英字段の中央の記号キーは置きません（x=12〜18 は空き）。Q段は JP／EN とも Q・W・E・R・T（各幅2、x=0／2／4／6／8）の並びです（2026-12-20 12:11 の本人指示で JP の Q を独立キーに復活。かつて JP は Q を W に統合した圧縮形でした）。
- **複製列（冗長化）は戻してあります**: Q段＝Y複製（x=10）／T複製（x=18）、A段＝H複製／G複製、Z段＝B複製／V複製で、いずれも元キーと完全同一です。Y複製は元の T（x=8、幅2）の右に隙間なく隣接し、左クラスタが …R・T・Y複製 と連続します（2026-12-20 12:11 の本人指示）。複製は実測の到達範囲の外（中央の死帯）に置くことになりますが、これは本人の明示判断です（ドラフトの「複製全廃」は却下されました）。
- ?123 は現行 iPad 版の記号面（sym1）へ遷移します（記号面の戻り先は現行 iPad 版のメイン面です）。EN の !／? は現行版と同じく記号面にあります（N／M フリックの ¡／¿ は差し替えていません）。
- 実機（iPad + azooKey）でのフリック発火・実挙動は、2026-12-20 に本人が実機（iPhone／iPad + azooKey）で動作を確認済みです。

## おふざけキーボード（ofuzake.json）

2026-12-19 の本人の指示で追加した、背の低さに全振りした版です。土台は flick_qwerty（通常QWERTY）で、段数は通常の5段→**2段**になります。

- 1段目（文字段）: A S D F G H J K L（各幅2）＋ delete（幅2）。実キーはホーム段だけです。
  - **上フリック＝上段の文字**: A→Q、S→W、D→E、F→R、G→T、H→Y、J→U、K→I、L→O
  - **下フリック＝下段の文字**: A→Z、S→X、D→C、F→V、G→B、H→N、J→M。K／L の下は句読点（K→「、」／「,」、L→「。」／「.」）
  - **長押し＝記号**: A=@、S=#、D=$（JPは ¥）、F=%、G=&（JPは 〜）、H=-（JPは ・）、J=+、K=(（JPは （）
  - **P は L の長押し**（ホーム段に P の席がないため）。JP は追加で L の右フリック＝「ー」。EN の L に右フリックはありません。L の長押しが P になった分、L の記号（)／））は割り当てていません。
  - 端のキー（A と delete）には外向きフリックを付けない原則は従来どおりです。
- 2段目（機能段）: shift（幅3）／ ?123（幅3）／言語切替（幅3、JP⇄EN）／スペース（幅7）／ enter（幅4）。スペースは custom キーで、タップ＝半角スペース、左フリック＝カーソル−1、右フリック＝カーソル+1、長押し＝カーソルバー切替（次候補キーではありません）。
- **記号面は flick_qwerty の記号面を流用します**: ?123 は `flick_qwerty_jp_sym1`／`flick_qwerty_en_sym1` へ遷移するので、**ofuzake.json と flick-qwerty.json を併せて読み込む前提**です。なお記号面の下段左端（「あa1」／「ABC」）の戻り先は flick_qwerty 本体であり、おふざけキーボードには戻りません。
- 実機（iPhone + azooKey）でのフリック動作は、2026-12-20 に本人が実機（iPhone／iPad + azooKey）で動作を確認済みです。

## 日本語フリック（japanese-flick.json）

2026-12-20 の本人の指示で追加した、普通の日本語フリック入力（かなテンキー）です。QWERTY ではなく、かなを直接入力して変換候補を出す方式（language `ja_JP`／input_style `direct`）で、2タブ入りです。

- **電話版** `japanese_flick_phone`（表示名「日本語フリック」、グリッド5×4、19キー）: azooKey 組み込みの日本語フリックタブ（AzooKeyCore の `FlickJapaneseCustard.swift`）を Custard 1.0 で移植したもの。かなキーのフリック割当（タップ＝あ段、左＝i段、上＝u段、右＝e段、下＝o段。や行は左「・右」、わ行は左を・上ん・右ー）も組み込みそのままで、左端のタブ列（☆123／abc／あいう／🌐）、小ﾞﾟ・、。？！のシステムキー、削除／スペース／Enter の並びも組み込みに合わせています。組み込みとの差は2点だけです: (1) かなキーとスペースキーのラベルを本プロジェクトの流儀で `main_and_directions` にし、フリック割り当てをキー面に表示する（組み込みは text ラベル）。(2) custard_version は本プロジェクトの流儀で 1.0（組み込みは 1.2）。
  - 削除キーは組み込みの flickDelete の複製（タップ＝1文字削除、長押し＝連続削除、左フリック＝文頭まで削除）で、キー面は SF Symbol（delete.left）です。スペースキーは組み込みの flickSpace の複製（タップ＝半角スペース、左フリック＝カーソル−1（長押しで連続）、上フリック＝全角スペース、下フリック＝タブ、長押し＝カーソルバー）です。
  - 濁点・半濁点・小書きは「゛」「゜」を入力する方式ではなく、azooKey 標準の小ﾞﾟキー（システムキー `flick_kogaki`）が担います。カスタムキーで作る場合は専用アクション `replace_default`（`replace_type`: `default`／`dakuten`／`handakuten`／`kogaki`）が使えます（CustardKit の ReplaceBehavior。`default` は あ→ぁ→あ、は→ば→ぱ→は、つ→っ→づ→つ のサイクル）。
  - ☆123／abc の遷移先は azooKey 組み込みのフリック用数字記号タブ／英語タブです（このファイル専用の記号面は作っていません）。組み込み面の「あいう」からは組み込みの日本語フリックタブへ戻るので、本タブへはタブバーから戻ってください。
- **iPad版** `japanese_flick_ipad`（表示名「日本語フリック iPad」、グリッド30×5、41キー）: 左右それぞれに完全なテンキー1式を置いた版です（2026-12-20 14:22 の本人訂正で、初版の「1つのテンキーを左右に分割」から作り直し）。各ブロックは電話版と同じ並び（列＝あ・た・ま／か・な・や／さ・は・ら＋小ﾞﾟ・わ・、。？！、各キー幅3）で、右ブロックも鏡像にせず同じ並びにしてあります。各ブロックの下段に自前のスペース（幅6）と削除（幅3）があり、どちらの手でも全かな＋濁点・句読点・削除・スペースが完結します（カーソル移動はスペースのフリックで、電話版と同じ）。中央（x=9〜20）は低頻度の記号キー（（）【】・〜…々、タップのみ）とタブ切替（☆123／abc／あいう／🌐）、最下段中央の共有 Enter（幅6）です。クラスタ側キーの中心は実測の到達範囲内で、例外は最上段の中央寄り列の左「さ」・右「あ」の2キー（実測範囲内だがマージン込み範囲の外にある境界キーとして残置）です。
  - 到達範囲: クラスタ内キーの中心は、2026-12-20 実測の親指到達範囲（30単位換算、安全マージン1.5単位込み）に収めています。例外は最上段の さ（中心7.5）とは（中心22.5）で、マージンなしの実測範囲（左7.6／右21.3）には入るがマージン込み範囲（左6.1／右22.8）の外にある「境界キー」です（弧バリアントの EN T と同じ扱い）。検証は validate.py の `jf_ipad_reach` で機械チェックしています。
- MCP の `generate_keyboard` でも両タブとも生成できます（宣言的レイアウトで電話版タブを再生成し、同梱タブと一致することを smoke test で確認済み）。このためにスキーマを拡張しました: アクションのショートハンド `{"replace_default": ...}`、フリック先キーへの raw ラベル（`system_image` 等）の指定、フリック先の `longpress_repeat`。
- 実機（iPhone／iPad + azooKey）でのフリック発火・実挙動は、2026-12-20 に本人が実機（iPhone／iPad + azooKey）で動作を確認済みです。

## Agent Control（agent-control.json）

2026-12-22 の本人の指示で追加した、AIコーディングエージェント（Codex 等）をスマホから操作するための定型文／コマンド専用キーボードです。発想の参考元は BananaNL Keyboard ですが、文面・構成・名称はすべて独自に作成しています（詳細は `agent-control/README.md` の「Originality」節）。

- 3タブ（クイック／コマンド／プロンプト）とも 12×4 グリッドの4行構成（タブ切替行＋本文2行＋フッター行）。意味の近いアクションをフリックに束ねています。方向ルールは全タブ統一で、タップ＝一番使うもの、上フリック＝強い／長い／拡張版、下フリック＝逆、左右フリック＝同格のバリエーションです。
- クイックは定型文20本を5キーに集約（タップ5＋フリック15）。コマンドは `/plan`・`/review`・`/fast`・`/compact` をタップ、`$` は /plan の上フリック、`/fork` は /compact の左フリックに格納。プロンプトは短い依頼文（タップ）と詳細版（上フリック）の2段構えで11本を5キーに集約しています。
- **プロンプトタブは下書き（本人確認待ち）** で、identifier は `agent_control_prompt_draft`、表示名にも「下書き」と入っています。
- 元アプリの「戻す」（直前入力を8秒間だけ取り消し）は Custard のアクション仕様に履歴・タイマーがなく再現できないため、代替として削除キーの左フリックに `replace_last_characters`（そのタブで入力できる全テキストを空文字へ置換するテーブル）を割り当てています。挿入した文がカーソル直前に残っている間だけ、その文を消せます（8秒制限はなし。挿入後に他の文字を打つと効きません）。「Codex 切替」「先頭で入力」等のアプリ固有機能も再現できないため置いていません（`agent-control/README.md` の「再現できないもの」節）。
- フッターのスペースは既存キーボードと同じ実証済みの形（タップ＝半角スペース、左右フリック＝カーソル移動、長押し＝カーソルバー切替）です。
- 実機（iPhone + azooKey）でのフリック発火・「戻す」の実挙動は未検証です（CustardKit 実デコードは通過済み）。

## ファイル

- `flick-qwerty/flick-qwerty.json`（6タブ combined）/ `flick-qwerty/flick-qwerty-jp.json` / `flick-qwerty/flick-qwerty-en.json` / `flick-qwerty/flick-qwerty-jp-sym1.json` / `flick-qwerty/flick-qwerty-jp-sym2.json` / `flick-qwerty/flick-qwerty-en-sym1.json` / `flick-qwerty/flick-qwerty-en-sym2.json` — flick_qwerty（combined／個別。sym1＝?123面、sym2＝=\<面）
- `gboard-copy/gboard-copy.json`（6タブ combined）/ `gboard-copy/gboard-copy-jp.json` / `gboard-copy/gboard-copy-en.json` / `gboard-copy/gboard-copy-jp-sym1.json` / `gboard-copy/gboard-copy-jp-sym2.json` / `gboard-copy/gboard-copy-en-sym1.json` / `gboard-copy/gboard-copy-en-sym2.json` — コピー版（combined／個別）
- `ipad/flick-qwerty-ipad.json`（6タブ combined）/ `ipad/flick-qwerty-ipad-jp.json` / `ipad/flick-qwerty-ipad-en.json` / `ipad/flick-qwerty-ipad-jp-sym1.json` / `ipad/flick-qwerty-ipad-jp-sym2.json` / `ipad/flick-qwerty-ipad-en-sym1.json` / `ipad/flick-qwerty-ipad-en-sym2.json` — iPad版（combined／個別）
- `ipad/flick-qwerty-ipad-arc.json`（2タブ combined）/ `ipad/flick-qwerty-ipad-arc-jp.json` / `ipad/flick-qwerty-ipad-arc-en.json` — iPad版 弧バリアント（combined／個別。記号面は iPad版側を流用）
- `ofuzake/ofuzake.json`（2タブ combined）/ `ofuzake/ofuzake-jp.json` / `ofuzake/ofuzake-en.json` — おふざけキーボード（combined／個別。記号面は flick_qwerty 側を流用）
- `japanese-flick/japanese-flick.json`（2タブ combined）/ `japanese-flick/japanese-flick-phone.json` / `japanese-flick/japanese-flick-ipad.json` — 日本語フリック（combined／個別）
- `agent-control/agent-control.json`（3タブ combined）/ `agent-control/agent-control-quick.json` / `agent-control/agent-control-command.json` / `agent-control/agent-control-prompt-draft.json` — Agent Control（combined／個別。プロンプトは下書き）
- `SPEC.md` — 仕様・調査出典・記号マップ・シフト挙動の調査記録
- `validate.py` / `check.sh` — JSONの整合性チェック（下記）
- プレビュー画像（`flick_qwerty_jp.png` 等）— 全24タブのレイアウトプレビュー。各キーボードのフォルダ内にJSONと並べて配置（生成は下記「レンダリング」節）
- `tools/CustardValidator/` — CustardKit の Codable 型でJSONをデコード検証する小さなSwift製CLI（依存は GitHub 上の [azooKey/CustardKit](https://github.com/azooKey/CustardKit) を参照）

## 読み込み手順

1. 使いたい combined JSON（`flick-qwerty/flick-qwerty.json`、`gboard-copy/gboard-copy.json`、`ipad/flick-qwerty-ipad.json`、`ofuzake/ofuzake.json` または `japanese-flick/japanese-flick.json`）を iPhone で開ける場所へ置く（iCloud Drive 等）。
2. azooKey アプリ →「拡張」→「カスタムタブの管理」→「読み込む」→ ファイルを選ぶ。
3. 読み込まれたら「保存」。
4. キーボードで変換候補欄を長押ししてタブバーを表示し、「Flick QWERTY JP」「Gboard Copy JP」等を選ぶ。

改名に伴い identifier が変わったため、旧版を読み込んだことがある場合は上書きされず、新しいタブとして追加されます。旧『Gboard JP v2』『Gboard EN v2』タブ（記号面を含む）は、azooKey のカスタムタブ管理から削除してください。

## 使い方メモ

- flick_qwerty: 数字は最上段の専用行。記号は各英字キーを上／下フリック（長押しでも可）、または下段の ?123 から記号面（1面目）→ =\< で2面目、?123／ABC で戻る。JPの句読点は下段の「、。」キー（フリックで 。？！…）。JP記号面は $ の位置が ¥（$ は ¥ のフリック／長押し）。
- コピー版: Gboard通り、最上段 Q〜P のフリック／長押しで数字、英字キーのフリック／長押しで記号、記号面は ?123 から専用タブ（1面目）→ =\< で2面目、?123／ABC で戻る。JP記号面は $ の位置が ¥（$ は ¥ のフリック／長押し）。JPメインの下段は実物の順序（?123／「、」キー（長押しで絵文字）／EN切替／スペース／「。」／◀／▶／改行）で、「ー」は2段目末尾の専用キーです。
- シフトキー: タップで大文字／小文字を切り替え（持続）、上フリックで Caps Lock ON。Gboard式の「1回押し＝次の1文字だけ、ダブルタップ＝Caps固定」は Custard の仕様上再現できません（調査結果は SPEC.md の「シフトキーの挙動」節）。
- iPad版: 記号は英字キーのフリックが主経路で、?123 からは自作の記号面（1面目）→ 数字行中央の「=\<」で2面目へ移れます（戻りは記号面左下の「あa1」／「ABC」）。スペースは左右2分割で、両方ともカスタムキーです（タップ＝半角スペース、左右どちらの半分でも左フリック／右フリックでカーソル移動、長押し＝カーソルバー切替）。次候補キーとしては使えません。数字行中央のカッコキーはペア入力（タップ＝両方、左フリック＝開きのみ、右フリック＝閉じのみ）です。
- 日本語フリック: かなキーのフリックは azooKey 組み込みと同じ割当（タップ＝あ段、左＝i段、上＝u段、右＝e段、下＝o段）です。濁点・半濁点・小書きは小ﾞﾟキーで切り替えます。☆123／abc は組み込みのフリック用数字記号／英語タブへ移ります。iPad版は左右どちらのクラスタにも小ﾞﾟ・削除・、。？！・スペースがあるので、持ったまま両手で完結します。

## フリックラベル（キー面表示）

- フリック割り当てのある全キーに、Custard のラベル形式 `main_and_directions` を使って、キー面の上下左右にフリック先の文字を表示しています（CustardKit 公式ドキュメント `json/howToMake.md` のラベル仕様に基づきます。バリエーション側のラベルはフリック中のポップアップ表示用で、キー面に常時表示されるのはメインキー側のラベルです）。
- 変換は `tools/apply_direction_labels.py` が全 JSON に一括適用します（冪等）。再生成時は生成スクリプトの後にこのスクリプトを実行してから `./check.sh` を通してください。validate.py が全キーで directions とバリエーションラベルの一致を検査します。
- トレードオフ: `main_and_directions` には sub（長押し記号のヒント）の枠がありません。フリック記号と長押し記号が同一のキー（flick_qwerty／iPad版の英字キー等）では、記号は上下両方に表示されます。おふざけキーボードでは長押し記号（@ # 等）がキー面に出なくなります（長押しの割り当て自体は不変。本人の指示で上下フリックのラベルを優先しました）。
- 実機の azooKey での `main_and_directions` の描画は、2026-12-20 に本人が実機（iPhone／iPad + azooKey）で動作を確認済みです（CustardKit のデコード検証も通過しています）。

## 既知の制約

- Custard の pc_style ではフリックが無視されるため、両版とも tenkey_style を流用しています。キー間隔が通常QWERTYより詰まって見える場合があります。
- tenkey_style では長押しバリエーション（候補から選ぶ方式）が使えません。長押しは単一文字の入力で代替しています。
- 実機（iPhone + azooKey）でのフリック動作は、2026-12-20 に本人が実機（iPhone／iPad + azooKey）で動作を確認済みです。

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

## レンダリング（プレビュー再生成）

全24タブのプレビュー画像は、combined JSON から一括で再生成できます。

```bash
tools/render_all.sh
```

`tools/render_preview.py` が6つの combined JSON（`flick-qwerty/flick-qwerty.json`、`gboard-copy/gboard-copy.json`、`ipad/flick-qwerty-ipad.json`、`ipad/flick-qwerty-ipad-arc.json`、`ofuzake/ofuzake.json`、`japanese-flick/japanese-flick.json`）を読み、各タブの PNG をその JSON と同じフォルダへ `<identifier>.png` として書き出します。個別に描きたい場合は `python3 tools/render_preview.py <combined JSON> [--out <出力先>]` の形で指定できます。

## 検証方法（check.sh）

- 実行: このフォルダで `./check.sh`（exit 0 = 全PASS）。Stage 2 の初回実行時は SwiftPM が CustardKit を取得して検証ツールをビルドします（ネットワークと Swift が必要）。
- Stage 1: `validate.py` — flick_qwerty／コピー版／iPad版／おふざけキーボード／日本語フリックの JSON構文・タブ項目・キー重なり・数字行・フリック記号マップ・ー／句読点キー・custard_version・フリックラベル（main_and_directions とバリエーションラベルの一致）を機械チェック
- Stage 2: CustardKit の Swift Codable 型（Custard／[Custard]）で30ファイルをデコード検証（`tools/CustardValidator` の `custard-validate`。CustardKit 公式の単体検証CLIは存在しないため、CI の swift build/test が使う型そのものを利用しています）
- Stage 3: MCP サーバー同梱コピー（`mcp-server/azookey_custard_mcp/keyboards/`）と正本 JSON の同期チェック（`tools/sync_bundled_keyboards.py --check`）

## MCPサーバー（エージェントから生成・検証・描画）

`mcp-server/` に MCP（Model Context Protocol）サーバーを同梱しています。Muse や Muse 等の MCP 対応エージェントから、azooKey カスタムキーボード（Custard JSON）の**生成・検証・プレビュー描画**をツールとして呼び出せます。

- ツール: `custard_spec`（仕様要点）／`generate_keyboard`（宣言的レイアウト→Custard JSON）／`validate_custard`（Stage 1 構造検証＋Stage 2 CustardKit デコード）／`render_preview`（レイアウト図PNG）／`list_keyboards`・`get_keyboard`（同梱キーボードを実例として取得）
- 起動: `cd mcp-server && uv run azookey-custard-mcp`（uv 前提）。クライアント設定例・環境変数・宣言的レイアウト形式の詳細は [mcp-server/README.md](mcp-server/README.md)
- 同梱キーボードはパッケージ内にもコピーを持つため、uvx 単体起動でも `list_keyboards`／`get_keyboard` がそのまま動く（`AZOOKEY_CUSTARD_REPO` で clone を指した場合はそちらの正本を優先。Stage 2 検証だけは従来どおり clone＋Swift が必要）。コピーの同期は `python3 tools/sync_bundled_keyboards.py` で行い、`./check.sh` が同期ずれを検出する

## ライセンス

MIT License（LICENSE ファイル参照）。azooKey／CustardKit 本体はそれぞれのプロジェクトのライセンスに従います。
