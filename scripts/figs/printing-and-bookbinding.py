#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""印刷と製本の教材（printing-and-bookbinding）の図版を決定的に生成する。

配色：青＝紙とページ番号、橙＝注目するもの（紙切れ、紙を留める糸と糊）、灰＝折り目と補助。
ページの並びは本文の表と同じで、折って番号順になることを assert で確かめる。
"""
import filecmp
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from svgkit import SVG, INK, SUB, MAIN, FOCUS, MUTED, TINT_MAIN, TINT_FOCUS, FONT  # noqa: E402

OUT_DIR = Path(__file__).resolve().parents[2] / "docs/books/printing-and-bookbinding/figs"

FRONT = [[8, 9, 12, 5], [1, 16, 13, 4]]
BACK = [[6, 11, 10, 7], [3, 14, 15, 2]]


def fold_order():
    """表を下にして置いた紙（見えているのは裏）を、縦・横・縦の順に半分へ折った束の、
    端からのページ順。一枚の葉は (上の面, 下の面) で持つ。"""
    grid = [[[(BACK[r][c], FRONT[r][3 - c])] for c in range(4)] for r in range(2)]
    over = lambda cell: [(b, a) for a, b in reversed(cell)]
    # 右半分を手前から左へ、上半分を裏へ下へ、残りの右半分を裏へ左へ折る
    grid = [[over(row[3 - c]) + row[c] for c in range(2)] for row in grid]
    row = [grid[1][c] + over(grid[0][c]) for c in range(2)]
    pile = row[0] + over(row[1])
    return [p for leaf in pile for p in leaf]


def fig_imposition(out):
    """760x560。上：紙 x=60..700, y=50..350（1ページ160x150）。
    下：折り進む四つの形を左から右へ、中心線 y=465。"""
    pages = fold_order()
    assert pages == list(range(1, 17)), pages
    for r in range(2):
        assert BACK[r][0] + BACK[r][1] == BACK[r][2] + BACK[r][3] == 17
    s = SVG(760, 560, "6と11は、16ページを刷った大きな紙の上の段で隣り合う")
    x0, y0, cw, ch = 60, 50, 160, 150
    s.text(x0, 34, "刷ったまま広げた紙（6ページのある面）", size=16, fill=SUB)
    s.rect(x0, y0, cw * 4, ch * 2, fill=TINT_MAIN, stroke=MAIN, sw=2)
    # 紙切れ：6と11のページ番号を含む細長い帯
    s.rect(x0 + 14, y0 + 12, cw * 2 - 28, 44, fill=TINT_FOCUS, stroke=FOCUS, sw=2.4)
    s.text(x0 + cw / 2, y0 + 82, "背から出た紙切れ", size=17, fill=FOCUS, anchor="middle", weight="700")
    for i in (1, 2, 3):
        s.line(x0 + cw * i, y0, x0 + cw * i, y0 + ch * 2, stroke=MUTED, sw=1.6, dash="7 5")
    s.line(x0, y0 + ch, x0 + cw * 4, y0 + ch, stroke=MUTED, sw=1.6, dash="7 5")
    for r in range(2):
        for c in range(4):
            cx = x0 + cw * c + cw / 2
            cy = y0 + 34 if r == 0 else y0 + ch * 2 - 34
            turn = f' transform="rotate(180 {cx} {cy})"' if r == 0 else ""
            s.parts.append(
                f'<text x="{cx}" y="{cy + 10}" font-family="{FONT}" font-size="28" fill="{MAIN}" '
                f'text-anchor="middle" font-weight="700"{turn}>{BACK[r][c]}</text>')
    s.text(x0 + cw * 3.5, y0 + 82, "上の段は、上下が逆", size=15, fill=SUB, anchor="middle")
    # 折り進む形（1マス 40x38）。左端 x と、折った後の列数・行数
    u, v, mid = 40, 38, 455
    steps = ((60, 4, 2, "広げた紙"), (300, 2, 2, "1回"), (460, 2, 1, "2回"), (620, 1, 1, "3回で一束"))
    for i, (x, cols, rows, label) in enumerate(steps):
        w, h = cols * u, rows * v
        s.rect(x, mid - h / 2, w, h, fill=TINT_MAIN, stroke=MAIN, sw=1.6 + i * 0.9)
        s.text(x + w / 2, mid + 68, label, size=16, fill=INK, anchor="middle")
        if i < 3:
            nx = steps[i + 1][0]
            s.arrow(x + w + 14, mid, nx - 14, mid, stroke=MUTED, sw=2)
        if i in (0, 2):
            s.line(x + w / 2, mid - h / 2, x + w / 2, mid + h / 2, stroke=FOCUS, sw=2, dash="5 4")
        elif i == 1:
            s.line(x, mid, x + w, mid, stroke=FOCUS, sw=2, dash="5 4")
    s.text(60, 392, "橙の点線で、半分ずつ折る", size=15, fill=FOCUS)
    s.save(out)


def fig_spine(out):
    """760x400。左パネル x=40..360 は糸綴じ、右パネル x=420..740 は無線綴じ。
    どちらも本を上から見た断面で、背は左端、紙は右へ伸びる。"""
    s = SVG(760, 400, "糸綴じは折り目に糸が通り、無線綴じは一枚ずつの端を糊がつかむ")
    s.text(40, 36, "糸綴じ", size=22, fill=INK, weight="700")
    s.text(420, 36, "無線綴じ", size=22, fill=INK, weight="700")
    leaves = 0
    outer = 100
    for b in range(3):
        cy = 110 + b * 90
        for k in range(4):              # 折った紙4枚が入れ子になって、8葉＝16ページ
            r = 34 - k * 9
            x = outer + 34
            s.path(f"M350 {cy - r} L{x} {cy - r} A{r} {r} 0 0 0 {x} {cy + r} L350 {cy + r}",
                   stroke=MAIN, sw=2.4)
            leaves += 2
        s.line(outer - 10, cy, outer + 34, cy, stroke=FOCUS, sw=3.4)
        s.circle(outer + 36, cy, 4.5, fill=FOCUS, stroke=FOCUS)
    assert leaves == 24
    s.line(outer - 10, 110, outer - 10, 290, stroke=FOCUS, sw=3.4)
    s.text(40, 362, "糸が、折り目の内側から紙を抱える", size=16, fill=FOCUS, weight="700")
    s.rect(460, 74, 22, 252, fill=FOCUS, stroke=FOCUS, sw=1)
    for i in range(24):
        y = 82 + i * 10.2
        s.line(476, round(y, 1), 730, round(y, 1), stroke=MAIN, sw=2.4)
    s.text(420, 362, "糊が、一枚ずつの端をつかむ", size=16, fill=FOCUS, weight="700")
    s.text(40, 388, "左が背。本を上から見た断面", size=14, fill=SUB)
    s.save(out)


FIGURES = {
    "fig1-imposition.svg": fig_imposition,
    "fig2-spine.svg": fig_spine,
}


def main():
    if "--check" not in sys.argv[1:]:
        for name, draw in FIGURES.items():
            draw(OUT_DIR / name)
        return 0
    with tempfile.TemporaryDirectory() as tmp:
        bad = []
        for name, draw in FIGURES.items():
            draw(Path(tmp) / name)
            if not (OUT_DIR / name).exists() or not filecmp.cmp(Path(tmp) / name, OUT_DIR / name, False):
                bad.append(name)
    print("差分あり: " + ", ".join(bad) if bad else "OK: 生成物と一致")
    return 1 if bad else 0


if __name__ == "__main__":
    raise SystemExit(main())
