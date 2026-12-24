#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""解析学教材（real-analysis）の図版を決定的に生成する。

配色：青＝近づいていく関数、橙＝注目する山と範囲、灰＝行き先と軸。
曲線は本文の式から計算し、本文に出る数値と assert で突き合わせる。
"""
import filecmp
import math
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from svgkit import SVG, INK, SUB, MAIN, FOCUS, MUTED, TINT_MAIN  # noqa: E402

OUT_DIR = Path(__file__).resolve().parents[2] / "docs/books/real-analysis/figs"
PI = math.pi


def poly(points):
    return "M" + " L".join(f"{x:.1f} {y:.1f}" for x, y in points)


def square_sum(n, x):
    return 4 / PI * sum(math.sin((2 * k + 1) * x) / (2 * k + 1) for k in range(n))


def fig_square(out):
    """760x510。3段（5・50・400本）、各段の描画域は x=90..590（0..π）、高さ120。
    行き先は灰、高さ1.18の破線は全段共通、山の頂点は橙の丸。"""
    s = SVG(760, 510, "波を増やしても、段の横の山は同じ高さのまま段へ寄る")
    x0, width, unit = 90, 500, 90
    for row, (n, peak) in enumerate(((5, 1.182), (50, 1.179), (400, 1.179))):
        base = 150 + row * 155
        px = PI / (2 * n)
        assert abs(square_sum(n, px) - peak) < 6e-4
        X = lambda x: x0 + width * x / PI
        Y = lambda y: base - unit * y
        s.line(x0 - 20, base, x0 + width + 20, base, stroke=MUTED, sw=1)
        s.path(poly([(X(0), Y(0)), (X(0), Y(1)), (X(PI), Y(1)), (X(PI), Y(0))]),
               stroke=MUTED, sw=3)
        s.line(x0 - 20, Y(1.179), x0 + width + 20, Y(1.179), stroke=FOCUS, sw=1, dash="5 4")
        xs = {PI * i / 1000 for i in range(1001)}
        # 段の近くは曲線が細かいので、山の幅に合わせて標本を足す
        xs |= {px * i / 8 for i in range(161)} | {PI - px * i / 8 for i in range(161)}
        s.path(poly([(X(x), Y(square_sum(n, x))) for x in sorted(xs) if 0 <= x <= PI]),
               stroke=MAIN, sw=1.6)
        s.circle(X(px), Y(square_sum(n, px)), 4.5, fill=FOCUS, stroke="#ffffff", sw=1)
        s.text(x0 + width + 30, Y(1.179) + 5, "高さ1.18", size=15, fill=FOCUS, weight="700")
        s.text(x0 + width + 30, Y(0.62), f"{n}本", size=20, fill=MAIN, weight="700")
        s.text(x0 - 28, Y(1) + 5, "1", size=15, fill=SUB, anchor="end")
        s.text(x0 - 28, Y(0) + 5, "0", size=15, fill=SUB, anchor="end")
    s.text(x0, 28, "灰色の線：行き先の四角い波", size=15, fill=SUB)
    s.text(x0 + 260, 28, "橙の丸：一番高い所", size=15, fill=FOCUS)
    s.save(out)


def fig_triangle(out):
    """760x430。原点(80,380)、x は1あたり300、y は1あたり40。
    底辺 0..2/n、高さ n の三角形を n=1,2,4,8 で重ねる。"""
    s = SVG(760, 430, "三角の山は、細くなるぶん高くなり、面積は1のまま")
    X = lambda x: 80 + 300 * x
    Y = lambda y: 380 - 40 * y
    for n in (1, 2, 4, 8):
        pts = [(X(0), Y(0)), (X(1 / n), Y(n)), (X(2 / n), Y(0))]
        assert 0.5 * (2 / n) * n == 1
        s.path(poly(pts) + " Z", stroke=MAIN, sw=2.2, fill=TINT_MAIN, op=0.75)
        s.text(X(1 / n) + 14, Y(n) + (6 if n > 1 else -8), f"n={n}", size=17, fill=MAIN, weight="700")
    s.line(X(0), Y(0), X(2.1), Y(0), stroke=MUTED, sw=1.4)
    s.line(X(0), Y(0), X(0), Y(8.6), stroke=MUTED, sw=1.4)
    for v in (0, 1, 2):
        s.text(X(v), Y(0) + 24, str(v), size=15, fill=SUB, anchor="middle")
    for v in (2, 4, 6, 8):
        s.text(X(0) - 12, Y(v) + 5, str(v), size=15, fill=SUB, anchor="end")
    # x=0.5 では、n=4 から先がちょうど0になる
    height = lambda n, x: max(0, n * (1 - abs(n * x - 1)))
    assert height(2, 0.5) == 2 and height(4, 0.5) == 0 and height(8, 0.5) == 0
    s.line(X(0.5), Y(0), X(0.5), Y(5.3), stroke=FOCUS, sw=1.6, dash="5 4")
    s.circle(X(0.5), Y(0), 5, fill=FOCUS, stroke="#ffffff", sw=1)
    s.text(X(0.5) + 12, Y(5.1) + 5, "ここでは、n=4から先はずっと0", size=16, fill=FOCUS, weight="700")
    s.text(X(0.95), Y(7.4), "面積は、どれも1", size=22, fill=INK, weight="700")
    s.save(out)


def weier(x, terms=9):
    return sum(0.5 ** k * math.cos(13 ** k * PI * x) for k in range(terms))


def fig_weierstrass(out):
    """760x560。左列 x=50..370 は全体、右列 x=420..740 は橙の枠の拡大。
    上段 y=60..270 は cos πx、下段 y=315..525 は W。横13倍・縦2倍は上下で同じ。"""
    for m, slope in ((1, -26), (2, -171), (3, -1113), (4, -7217)):
        assert round((weier(13 ** -m, 12) - weier(0, 12)) * 13 ** m) == slope
    s = SVG(760, 560, "ふつうの曲線は拡大するとまっすぐになるが、ワイエルシュトラスの関数はぎざぎざのまま")
    w, h, full = 320, 210, 4.4
    a, b = 5 / 13, 6 / 13
    s.text(50, 38, "全体（横は0から1）", size=16, fill=SUB)
    s.text(420, 38, "枠の中を、横13倍・縦2倍", size=16, fill=FOCUS, weight="700")
    for top, name, f, dense in ((60, "ふつうの曲線", lambda x: math.cos(PI * x), 1),
                                (315, "ワイエルシュトラスの関数", weier, 60)):
        def column(lo, hi, i):
            """横1px分の最小値と最大値（1pxより細かい振動を帯として描く）"""
            v = [f(lo + (hi - lo) * (i + j / dense) / w) for j in range(dense)]
            return min(v), max(v)
        zoom = [column(a, b, i) for i in range(w + 1)]
        mid = (min(v[0] for v in zoom) + max(v[1] for v in zoom)) / 2
        assert max(v[1] for v in zoom) - min(v[0] for v in zoom) < full / 2
        for left, cols, c, span in ((50, [column(0, 1, i) for i in range(w + 1)], 0, full),
                                    (420, zoom, mid, full / 2)):
            Y = lambda y: top + h / 2 - (y - c) / span * h
            assert all(top <= Y(v) <= top + h for q in cols for v in q)
            s.rect(left, top, w, h, stroke=FOCUS if left == 420 else MUTED,
                   sw=2 if left == 420 else 1)
            pts = [(left + i, Y(v)) for i, q in enumerate(cols)
                   for v in (q if dense > 1 else q[:1])]
            s.path(poly(pts), stroke=MAIN, sw=1.2 if dense > 1 else 2.4)
        s.rect(round(50 + w * a, 1), round(top + h / 2 - (mid + full / 4) / full * h, 1),
               round(w / 13, 1), h / 2, stroke=FOCUS, sw=2)
        s.text(50, top + h + 22, name, size=17, fill=MAIN, weight="700")
    s.save(out)


FIGURES = {
    "fig1-square-wave.svg": fig_square,
    "fig2-moving-triangle.svg": fig_triangle,
    "fig3-weierstrass.svg": fig_weierstrass,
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
