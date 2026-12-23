# 配置・画像の依頼・検査

## 置き場所

```text
scripts/figs/<id>.py                    # 決定的に描く図の生成元
scripts/figs/<id>.md                    # 選定、生成手段、検査の記録
scripts/figs/<id>-prompt.txt            # 画像生成へ渡した全文（修正は -prompt-fix-<連番>.txt）
docs/books/<id>/figs/<name>.svg|png     # 本文が参照する生成物
```

外部引用画像はコピーせず、`figs/` に含めない。

## 決定的な描画

- 骨格は `scripts/figs/database-design.py` から写す。`--check` が差分ゼロで通ること。生成物もコミットし、手で編集しない。
- 1教材1ファイル。シリーズは先頭巻の `.py` 1本で全巻を描いてよい（例 `statistics.py`）。
- 座標・曲線・数値は本文の式から計算し、**本文の数値と `assert` で突き合わせる**。
- 幅は760前後。KaTeX は SVG 内で動かないので、長い数式は本文に残す。SVG2 限定の機能は使わない。

## 画像生成の依頼

複数図をまとめて頼むときは、次を全部書いた1つのプロンプトにして `.txt` に保存し、ユーザーへ渡す。

- 納品：1図1ファイルの PNG（寸法を指定）。統合・総覧は不可。`<id>-figures.zip` に `<id>/<ファイル名>.png` だけを入れる。
- 共通：白背景の精密な2D模式図。`conventions.md` の配色と各色の意味、向き、線、ラベルの規則。本文にない対象・数値・説明を足さない。人物・ロゴ・図番号・キャプションを入れない。360px幅でも結論が読める。
- 図ごと：問い、**該当本文の原文**、構図、必須要素、接続と方向、完全一致させるラベル、禁止事項。

不合格図は、共通仕様と完全な仕様に「見つかった誤り」「正しい状態」を加え、新規セッションだけで完結する修正プロンプトを作る。合格図は再納品させない。

## 受領

ZIP はリポジトリルートの `tmp/` へ置いてもらい、`docs/` へ直接展開しない。

```bash
python3 .claude/skills/zuhan/scripts/check_image_zip.py tmp/<id>-figures.zip \
  --id <id> --expect fig1-<内容>.png --expect fig2-<内容>.png \
  --width 1536 --height 1024 --extract-to /tmp/zuhan-<id>
```

ZIP の検査は内容の正しさを保証しない。全図を目視し、合格した画像だけを `figs/` へコピーして、判定を `.md` に残す。科学的な細部を創作した疑いがあれば採用しない。

## 本文への埋め込み

直前の発言の末尾に図を指す一文を足し、図は発言の外に単独行で置く。代替テキストには図が示す結論を書く。キャプションは `。` で閉じる。

```markdown
[![二段階の標本と短い残りを足してrankを求める図](figs/rank-two-level.svg)](figs/rank-two-level.svg)
図1：大区画、小区画、残りの実測を足すと rank になる。
```

## 検査

lint は図を足す前にも走らせ、warning が増えていないか比べる。

```bash
python3 scripts/figs/<id>.py && python3 scripts/figs/<id>.py --check
python3 .claude/skills/zuhan/scripts/check_figure.py "docs/books/<id>/figs/*.svg" --png-dir /tmp/figpng
python3 scripts/yaruo_lint.py docs/books/<id>/README.md --check --verbose
python3 scripts/generate_site.py
```

`check_figure.py` のラベル上限は22個（2文字以上、同一文字列は1個。`--labels` で一覧）。matplotlib の SVG は文字がパスになり、文字検査が効かない。

目視はデスクトップ幅と約360px幅で行う。360px では主経路と結論が分かればよい。`--png-dir`（cairosvg）の出力は、日本語フォントが無いと文字が豆腐になるが、図の欠陥ではない。文字は次で確かめる。

```bash
(mkdir -p /tmp/svgshot && cd /tmp/svgshot && npm install @resvg/resvg-js)
SVG_RENDER_WIDTH=360 node .claude/skills/zuhan/scripts/render_svg.js docs/books/<id>/figs /tmp/svgshot/out-360
```

フォントが無ければ `SVG_FONT_FILES=/path/to/font.ttf` で渡す。依存の入れ方は [`BUILD.md`](../../../../BUILD.md)。
