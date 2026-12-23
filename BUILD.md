# ビルドと運用

## ソースと生成物

`docs/` はソースだけ、`build/` は生成物だけ（git 除外）。`scripts/generate_site.py` が `docs/` を `build/` へコピーし、トップ一覧、サイドバー、教材ページ、スライド、サイトマップを生成する。生成物は編集もコミットもしない。

```
docs/catalog.yml              カテゴリ（id・title・order）
docs/books/{id}/README.md     本文。タイトルは先頭の `# ` 見出し
docs/books/{id}/catalog.yml   教材情報
docs/books/{id}/script/       台本形式の正本（下記）
docs/books/{id}/outline.md    骨格。校正台が読む
docs/books/{id}/figs/         図版の原本
docs/books/{id}/slide.md      要約スライド（任意）
```

- 公開パスは `/books/{id}`。ID の重複や、教材情報を別の場所に置いた場合はビルドエラー。
- PNG 図版は、長辺1600px以下・200KiB以下の WebP に変換して公開する。原本は残す。

## 教材情報（catalog.yml）

```yaml
documents:
- id: statistics-2
  category: math-information
  created: '2026-07-29T00:12:20+09:00'
  follows: statistics      # 任意
  draft: true              # 任意
  question: この教材が答える問い
  plot: あらすじ（本文にある場面だけを書く）
  ratings: {knowledge: 4.75, appeal: 5.0, structure: 5.0, overall: 4.92}   # 任意
```

- **created**：旧 `docs/books/{id}.md` を含む Git 履歴上の初出コミット日時。カテゴリ内はこの昇順、同時刻は `id` 順。
- **draft**：一覧・サイドバー・サイトマップから外し、`noindex` を付けて同じ経路でデプロイする。`?draft=1` で開くと一覧に出て、`?draft=0` で戻る。URL を知っていれば誰でも読めるので、認証ではない。公開するときはこの1行を消す。
- **ratings**：知識の充実、面白さ、物語の構成（各1.0〜5.0）。`overall` は3つの平均（小数第2位）で、ずれるとビルドエラー。順位は自動計算。
- **follows**：前の巻の直後に並べる。変えるのは並び順だけ。先は同じカテゴリの実在する ID で、循環は不可。巻の ID は `-2`・`-3` を付け、タイトルに巻番号を入れ、冒頭と末尾に巻間のリンクを置く。1教材に `README.2.md` のような分冊を置くとビルドエラー。
- 他の教材へのリンクは相対パス（`../statistics-2/README.md`）で書く。

## 台本形式（@形式）

全教材は、幕ごとの `script/NN.txt`（`00.txt` が前付け）が正本で、`README.md` はそこから生成する。両者がずれるとビルドが止まる。

```
@u7f3a やる夫
任せるお！ どれも二回分だから、…
@end
```

- `@<ID> <話者>[注記]` で開き、`@end` で閉じる。外側は素通しの Markdown。`@` で始まる本文行は `@@` と書く。
- ID は教材の中で一意で、書き直しても変えない。省いた `@ やる夫` は `render` / `fmt` が採番する。

```bash
python3 scripts/yaruo_script.py render docs/books/{id}     # script/ → README.md
python3 scripts/yaruo_script.py absorb docs/books/{id}     # README.md の手直し → script/
python3 scripts/yaruo_script.py check  docs/books/*        # 構文・ID・同期の検査
python3 scripts/yaruo_script.py convert docs/books/{id}    # README.md から script/ を作る
```

`books/{id}/static.html` に docsify を使わない版も生成する（`#u7f3a` で発言へ飛べる）。

### 校正台（アーティファクト）

`python3 scripts/build_proof_page.py` が `script/` を持つ全教材をまとめた校正台を `build/proof/all/` に作る（`index.html` は教材に依存しない `scripts/proof_template.html`、教材の一覧は `books.json`、本文・登場人物欄・アウトライン・規約・過去の指摘は教材ごとの `books/{id}.json`、図版は `books/{id}/figs/`）。`outline.md` が無い巻は `follows` をたどって前の巻の骨格を使う。Claude のアーティファクトとして全ファイルを公開する（capabilities は `sample`・`db`・`user`）。ヘッダーで教材を切り替える

- 常に指摘の工程の中にいる（モードの出入りは無い）。下に小さな帯が出ていて、本文をタップすればすぐ①に入る。①範囲を選ぶ: タップで文節、同じ所をもう一度で 文 → 発言（地の文なら段落）。指で選んでもよい。この段階では下に小さな帯が出るだけで、候補は裏で推測しておく。「範囲なしで指摘」で幕全体への指摘にもできる。②指摘を決める: 上に自由記述・範囲（ここだけ／この幕）・「回答開始」、下に候補。候補は複数選べ、自由記述と組み合わせられる。候補は選んだ範囲と過去の指摘（採否・直し方・案へのコメント）から推測する。③修正案を確かめる: 回答開始で処理中の表示に切り替わり、終わると差分を左右2ペイン（左=今の本文、右=修正案）で出す。空白だけの違いは差分にしない。案ごとに採否・手直し・コメント、全体へのコメントを付けられ、「コメントして作り直す」で作り直させられる。「適用」で今の幕に即時反映する
- ヘッダーに AI の処理状態（何をしていて何秒経ったか）と、料金の目安（今回／累計）を常に出す。料金は送受信した文字数から推定した API 換算（quick=Haiku 5.5、default=Sonnet 5.5 の単価、1ドル150円）で、思考に使った分は含まない。実際には閲覧者の Claude の利用枠から引かれる
- 他の幕へ広げるのは「履歴」から。修正案を作るとき Claude が、方針についての指摘（口調・台詞の長さ・比喩の使い方など）を「全体向き」と判定し、履歴の上に並べる。広げたい指摘にチェックを付け（複数可）、「他の幕へ広げる」を押すと、まだ当てていない幕（発言のある幕）の修正案を幕ごとの確認なしで順に作る。終わると見本3件の差分を出し（残りは開けば見られる）、「すべて承認して適用」するか、追加の指示を書いて同じ幕について作り直す。追加の指示は指摘のコメントとして残る。履歴の「規則にする」で、取り込み時に 執筆スキルの `rules.md` へ足す候補として印を付ける
- 修正は共有 DB の `edits`（ブロックごとの上書き。文書 ID は `{教材ID}__{ブロックID}`、作った時点の本文を `base` に持つ）、指摘は `feedback`（指摘文・出した候補・範囲・提案・最終形・採否・適用済みの幕）に残る。問い合わせは閲覧者自身の Claude の利用枠で行う
- ブロック ID は、発言は台本の ID、地の文は `r{幕}-{素通し部分の番号}-{段落番号}`

正本への取り込みは Claude Code が行う。

1. 共有 DB の `edits` と `feedback` を `<書き出し先>/edits/*.json`・`feedback/*.json` に書き出す
2. `python3 scripts/sync_proof.py <書き出し先>`。`base` と今の本文が一致するブロックだけを `script/` へ反映して README.md を作り直し、指摘を `editorial/feedback.jsonl` へ追記する。ずれていれば conflict として残す
3. 末尾の `DB_OPS` を DB へ書き戻し（反映した edits の削除、feedback の synced）、校正台を作り直して公開し直す

指摘は `editorial/feedback.jsonl` に溜まる。繰り返し効かせるものは、人の承認を経て執筆スキルの `references/rules.md` に足す。

## 読書記録の同期（Google Drive）

`docs/assets/drive-sync.js` が、読書の進捗を Google Drive のアプリ専用領域だけに保存する。サーバーは無い。

- **設定**：Google Cloud で Drive API を有効にし、Web 用の OAuth クライアント ID を作る。承認済みの生成元は `https://reki2000.github.io`（パスなし）。ID を `docs/assets/drive-sync-config.js` に書く。シークレットは置かない。
- **権限**：`drive.appdata` と `openid email` だけ。広げない。
- **トークン**：メモリだけに持ち、`localStorage`・Cookie・URL に書かない。再読み込みや期限切れの後は、利用者がボタンを押して再認可する。
- **統合**：端末ごとに JSON を1つ作り、到達率は最大値、再開位置は新しいほうを採る。ログアウトは権限を取り消すが、Drive のファイルは消さない。
- **注意**：`github.io` は別リポジトリのサイトとも同じオリジンになる。外部スクリプトはバージョンを固定する。

## 環境とビルド

```bash
python3 -m venv .venv && source .venv/bin/activate
python3 -m pip install -r requirements-dev.txt
python3 scripts/generate_site.py
npx docsify serve build        # ローカル確認
```

- `pip` や `venv` が無い Debian・Ubuntu では、先に `sudo apt-get install python3-pip python3-venv`。環境を汚したくなければ `uv run --with-requirements requirements-dev.txt python scripts/generate_site.py`。
- 依存を足すときは範囲で書き、`==` を使わない（OS の同名パッケージと衝突する）。
- PR では GitHub Actions がビルドだけを確かめ、main への push で `build/` を GitHub Pages へデプロイする（`.github/workflows/static.yml`）。
