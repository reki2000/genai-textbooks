# Repository instructions

仕様の正本は次のとおり。同じ内容をここに書き足さない。

| 内容 | 正本 |
|---|---|
| 執筆・改訂・書式・脚注 | `/yaruo-rediscovery` |
| 人物の話し方、確定した規則 | `.claude/skills/yaruo-rediscovery/references/rules.md` |
| 品質と事実の検査 | `/yaruo-review` |
| 図版 | `/zuhan` |
| 要約スライド | `/yaruo-slide` |
| `catalog.yml`、下書き、シリーズ、台本形式、校正台、ビルド | [`BUILD.md`](./BUILD.md) |

検索には `rg`、出力の圧縮には `rtk` を、使えるなら優先する。

## 教材を追加・改訂する

1. `/yaruo-rediscovery` で書く。正本は `docs/books/{ID}/script/NN.txt` で、`README.md` は `python3 scripts/yaruo_script.py render docs/books/{ID}` で作る。`README.md` を直接直したら `absorb` で戻す。
2. 外部（別モデル・別セッション）で書かれた教材は、登録の前に `/yaruo-review` で検査する。
3. `docs/books/{ID}/catalog.yml` に登録する。まだ読み返していなければ `draft: true` を付ける。
4. lint の error を解消し、`python3 scripts/generate_site.py` を通す。
5. `build/` を含めずにコミットする。

図は手書きしない。`scripts/figs/{ID}.py` で生成するか、画像生成なら手段・選定・検査を `scripts/figs/{ID}.md` に残す。

## ルビ

ルビは青空文庫式 `｜基底《よみ》` で書く（区切りは全角の `｜` `《` `》`、`｜` は省略しない）。表のセル区切り `|` やTeXの `{}` と衝突せず、変換されない場所でもそのまま読める。`scripts/generate_site.py` がビルド時に `<ruby>` HTML へ変換し、コードスパン・フェンス・`$…$` / `$$…$$` の中は素通しする。`｜《》` は Unicode の約物なので `**｜台詞《せりふ》**` のように隣接すると CommonMark の flanking 規則で太字が壊れるため、変換後の `<ruby>` はゼロ幅文字（U+200C）で挟む。marp スライドはこの変換を通らないので `slide.md` では使わない。

読みは注記であって散文ではないので、字数の集計では基底だけを数える（`yaruo_markdown.strip_ruby` を `yaruo_lint.py` の発言長と `count_textbooks.py` の文字数・読了時間が共有する）。バイト数だけはファイル実寸なのでルビを含む。

## 検査・整形スクリプト

書式・数値制約の検査は `scripts/yaruo_lint.py` が唯一の入口。`--check` / `--fix` / `--rules <id>` / `--verbose` / `--stats`、一覧は `--list-rules`。

```bash
python3 scripts/yaruo_lint.py docs/books/{ID}/README.md --check --verbose
```

- **error** は必ず解消する。**warning** は人が内容を見て判断する。**info は診断であって合否に使わない。**
- 話者行・非散文領域の判定は `scripts/yaruo_markdown.py` が正本。`yaruo_lint.py` と `count_textbooks.py` が共有する。
- ルールを変えたら `python3 scripts/tests/run_lint_tests.py` を実行する（fixture は `scripts/tests/fixtures/<ルールID>/`）。

## 文字数集計

概算：ファイルサイズ ÷ 3

正確な集計は `python3 scripts/count_textbooks.py docs/books/{ID}/README.md`（`--format json` 可）。話者行を除き、ルビは基底だけを数える。読了時間は数式10字/秒、それ以外40字/秒。
