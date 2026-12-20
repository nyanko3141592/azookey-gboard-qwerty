# 親指タップ計測プロトタイプ（tap-measure）

ブラウザで親指のタップ位置を実測し、その人専用の azooKey（Custard）キーボード配置を提案する単一HTMLページのプロトタイプ。

## 使い方

1. iPad を横持ち・両手持ちにする
2. ページを開くと説明画面が出るので「計測をはじめる」
3. 上部に英文（全26文字をカバーするパングラム3本）が全文表示されるので、タイピングゲームのようにハイライト位置から順に、空白の格子を「いつもの位置のつもり」でタップして打ち切る（合計117タップ）。計測画面の上部には参照用の QWERTY 配列図も常時出ていて（グリッドの位置とは対応しない）、現在打つべき文字がハイライトされる。タップした位置には文字ピンが残り、「1つ戻す」で最後のピンも消える。スペースは単語の間で自然に打ち、左右どちらの親指かはタップ位置（x<0.5＝左／x≥0.5＝右）で判定する
4. 分析画面で重心・ばらつき（1σ楕円）・左右の到達境界を確認
5. 「配置提案を見る」で30ユニットグリッドにスナップしたキー矩形が画面下半分に表示され、上半分の入力欄へそのまま試し打ちできる
6. 追加キーは提案画面のチェックボックスで選択する（既定は両方オン）：改行（Enter）＋Delete／カンマ（,）＋ピリオド（.）。試用モードでは Enter＝改行、Delete＝1文字削除として動作する
7. 書き出しは2種：計測データJSON／Custard JSON（tenkey_style＋grid_fit、タップのみの最小構成、フリックなし。Custard には選択中の追加キーを含める）

## 起動方法

このフォルダで静的サーバーを立てるだけ（ビルド不要）。

```sh
cd ~/work/azookey-gboard-qwerty/tap-measure
nohup python3 -m http.server 18765 --bind 0.0.0.0 > server.log 2>&1 &
```

- Tailscale 経由の URL: http://100.75.39.86:18765/
- 停止: `pkill -f "http.server 18765"`
- 再起動: 上のコマンドを再実行（ポート 18765 が使用中なら空いているポートに変え、この README も直す）

## ファイル

- `index.html` — 本体（バニラJS、単一ファイル）
- `server.log` — サーバーログ（実行時生成）

## 仕様メモ

- 座標はグリッド領域内の正規化値（0〜1）で記録。touch／mouse 両対応（pointer events）
- 分析画面はズームなし：正規化座標 0〜1 をキャンバス全域へそのまま表示する（タップ範囲への自動フィット・拡大はしない）。キャンバスの表示サイズはコンテナの CSS ピクセル寸法に固定し、Retina（DPR 2）でも拡大表示されない
- 計測方式：文章タイピング形式。各キーのサンプル数は文章中の出現頻度に依存する（パングラム3本で全26文字カバー、最小3サンプル）
- 到達境界：左手キーのタップの最大 x ／ 右手キーのタップの最小 x
- 配置提案：行ごとに重心を x 順に並べ、隣接キーとの中点を境界にして30ユニットへ丸める（最小幅：文字2、スペース6）
- 追加キーの配置：Delete は文字最下段の右端（幅4）、Enter は最下段の右端（幅4）。カンマは左右スペースの間（左スペースの右隣、幅3）、ピリオドは右スペースの右隣（Enter の左、幅3）。有効時はその分だけ文字キー／スペースを左へ詰め、重なりは作らない
- 試し打ち：提案画面の上半分が入力欄、下半分が提案キーボード。キーを押すとハイライトし、文字・スペース・カンマ・ピリオド・改行・削除が実際に入力される（タップのみ、フリックなし）
- Custard の追加キー：Enter は system キー（type: enter）、Delete は custom キー（press_actions／長押しリピートに delete アクション）、カンマ／ピリオドは通常の input キー
- Custard の grid_fit は row_count＝横幅（30）、column_count＝縦（4）。プロジェクト既存タブと同じ形式

## GitHub Pages 公開

- 公開 URL: https://nyanko3141592.github.io/azookey-gboard-qwerty/tap-measure/
- 正本はこのフォルダの `index.html`。Pages の配信元はリポジトリの `docs/`（branch: main）で、実ファイルは `docs/tap-measure/index.html`。
- 更新手順：`index.html` を編集したら、必ずコピーしてから commit + push する（二重管理にしない）。

```sh
cp tap-measure/index.html docs/tap-measure/index.html
git add tap-measure/index.html tap-measure/README.md docs/tap-measure/index.html
git commit -m "tap-measure: update" && git push
```

- ローカル確認用サーバー（Tailscale）と Pages は別物。計測はすべてブラウザ内で処理され、データが外部に送信されることはない。
