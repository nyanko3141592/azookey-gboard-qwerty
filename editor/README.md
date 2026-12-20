# Custard エディタ（editor）— Azuki Custard Factory

azooKey のカスタムタブ（Custard JSON）をブラウザで編集する単一HTMLページ。サイト「Azuki Custard Factory」の別ページで、親指タップ計測（`tap-measure/`）と同じ GitHub Pages サイト内に公開される。

## 使い方

- 読み込み：ファイル選択／JSON 貼り付け／サンプル（標準QWERTY）。計測ページの「Custardエディタで開く」からも、生成した JSON を受け取ってそのまま開ける（localStorage 経由）
- 編集：キーをクリックで選択。本体ドラッグ＝移動、右端ドラッグ＝幅、下端ドラッグ＝高さ、右下＝両方。下のインスペクタでラベル・x・y・幅・高さを数値でも編集できる。キーの追加（空き場所へ幅2で追加）と削除も可能
- ドキュメント設定：identifier・表示名・language・input_style・横ユニット数（row_count）・行数（column_count）を変更できる
- 書き出し：読み込んだドキュメントの各キーのアクション等を保ったまま、キー配置だけを差し替えて JSON をダウンロードする。新しく追加したキーはラベル文字をそのまま入力する最小キーになる

## 仕様メモ

- Custard の grid_fit の位置指定（x／y／width／height）は **Int 型のみ**（CustardKit の `GridFitPositionSpecifier`）。そのためドラッグも数値編集も整数単位にスナップする
- 書き出しは CustardKit の実デコード（プロジェクトの `tools/CustardValidator` の custard-validate）で検証済みの形式
- grid_scroll 形式のキーは初版では扱わない（grid_fit 前提）

## ファイルと公開

- 正本はこのフォルダの `index.html`。Pages 配信ファイルは `docs/editor/index.html`（更新手順は `tap-measure/README.md` の「GitHub Pages 公開」参照）
- 公開 URL: https://nyanko3141592.github.io/azookey-gboard-qwerty/editor/
