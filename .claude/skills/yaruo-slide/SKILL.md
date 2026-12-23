---
name: yaruo-slide
description: やる夫式教材から物語を除き、学習内容だけの Marp スライド slide.md を作成・更新する。要約スライドや発表資料の依頼で使う。
---

# 教材をスライドにする

`docs/books/{ID}/README.md` 1本から、同じディレクトリに `slide.md` を1つ作る。シリーズも巻ごとに作り、内容を混ぜない。ビルドが `slide.html` に変換し、教材ページに「要約」リンクを出す。

## 内容

- **落とす**：登場人物欄、話者名、相づち、感情、情景、物語の事件。
- **残す**：定義、前提、例外、数式と導出、理解に要る数値例（匿名の事例にする）、表、手順、判断基準、誤解しやすい点と正しい結論。
- 会話を引用せず、説明文と箇条書きに書き換える。学習の順序は保つ。

## 分量と書式

- 1節につき1枚、本文6〜10行が目安。短い節はまとめる。導出は途中式を省かず、枚数を使ってよい。幕の切り替わりに幕題だけの1枚を置く。
- スライドは `---` で区切り、先頭は `## 見出し`。表紙だけ `# 教材タイトル`。
- 箇条書きは1階層。外部の画像・フォントを参照しない。ルビは使わない。
- 先頭は次で固定する。`style` が無いと表示領域で引き伸ばされる。

```markdown
---
marp: true
theme: default
paginate: true
size: 4:3
math: katex
style: |
  svg[data-marpit-svg] {
    height: auto;
    width: 100%;
    aspect-ratio: 960 / 720;
    display: block;
    margin-bottom: 12px;
  }
  section {
    font-size: 22px;
  }
---
```

## 確認

全スライドを画像にして1枚ずつ見る。下端からはみ出していれば分割し、生の TeX が残っていないか確かめる。最後にサイトをビルドする。

```bash
npx --yes @marp-team/marp-cli@4 docs/books/{ID}/slide.md -o /tmp/slide-check.png --images png --allow-local-files </dev/null
python3 scripts/generate_site.py </dev/null
```
