#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""ごみの教材（waste-sociology）の図版を決定的に生成する。

配色：青＝外へ出ていくもの（煙突の気体、しみ出した水）、橙＝見落としやすいもの
（空気から足される酸素、水を通さない幕）、灰色＝灰。
帯の太さは重さに比例させ、本文の数値と assert で突き合わせる。
"""
import filecmp
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from svgkit import (SVG, INK, SUB, MAIN, FOCUS, MUTED, TINT_MAIN, TINT_FOCUS,  # noqa: E402
                    TINT_MUTED)

OUT_DIR = Path(__file__).resolve().parents[2] / "docs/books/waste-sociology/figs"
ROOT = Path(__file__).resolve().parents[2]


def fig_mass(out):
    """760x500。帯は1kg=2px。左の端 x=200、右の端 x=500。
    左は上から酸素（y=60）、炭素・水・ほかの燃える分・灰（y=250から隙間なし）。
    右は上から二酸化炭素（y=60）、水蒸気、ほかの気体、灰。"""
    water, burn, ash = 40, 52, 8
    carbon = burn / 2
    rest = burn - carbon
    oxygen = carbon * 32 / 12
    co2 = carbon + oxygen
    assert water + burn + ash == 100 and carbon == 26 and round(co2) == 95
    text = (ROOT / "docs/books/waste-sociology/script/04.txt").read_text(encoding="utf-8")
    assert "水が40kg、燃える分が52kg、燃えない分が8kg" in text and "approx95" in text
    s = SVG(760, 500, "ごみ100kgに空気の酸素が足され、煙突から出る気体は100kgを超える")
    k, xl, xr = 2, 200, 500
    s.text(20, 34, "炉に入る", size=20, weight="700")
    s.text(xr, 34, "炉から出る", size=20, weight="700")

    def band(y1, y2, kg, fill, edge):
        h, m = kg * k, (xl + xr) / 2
        a, b, c, d = (round(v, 1) for v in (y1, y2, y2 + h, y1 + h))
        s.path(f"M{xl} {a} C{m} {a} {m} {b} {xr} {b} L{xr} {c} C{m} {c} {m} {d} {xl} {d} Z",
               stroke=edge, sw=1.4, fill=fill)

    y_o, y_g = 60, 250
    r_co2, r_w, r_r, r_a = 60, 280, 385, 458
    band(y_o, r_co2, oxygen, TINT_FOCUS, FOCUS)
    band(y_g, r_co2 + oxygen * k, carbon, TINT_MAIN, MAIN)
    y_w = y_g + carbon * k
    band(y_w, r_w, water, TINT_MAIN, MAIN)
    y_r = y_w + water * k
    band(y_r, r_r, rest, TINT_MAIN, MAIN)
    y_a = y_r + rest * k
    band(y_a, r_a, ash, MUTED, MUTED)
    mid = lambda y, kg: round(y + kg * k / 2 + 6)
    s.text(xl - 12, mid(y_o, oxygen) - 12, "空気の酸素", size=18, fill=FOCUS, anchor="end", weight="700")
    s.text(xl - 12, mid(y_o, oxygen) + 12, f"約{oxygen:.0f}kg", size=18, fill=FOCUS, anchor="end")
    s.text(20, 336, "ごみ", size=20, weight="700")
    s.text(20, 362, "100kg", size=20, weight="700")
    s.path(f"M92 {y_g} L82 {y_g} L82 {y_g + 200} L92 {y_g + 200}", stroke=INK, sw=1.6)
    for y, kg, name in ((y_g, carbon, "炭素 26kg"), (y_w, water, "水 40kg"),
                        (y_r, rest, "ほか 26kg"), (y_a, ash, "灰 8kg")):
        s.text(xl - 12, mid(y, kg), name, size=17, anchor="end")
    s.text(xr + 14, mid(r_co2, co2), "二酸化炭素 約95kg", size=20, fill=MAIN, weight="700")
    s.text(xr + 14, mid(r_w, water), "水蒸気 40kg", size=18, fill=MAIN)
    s.text(xr + 14, mid(r_r, rest), "ほかの気体 26kg以上", size=18, fill=MAIN)
    s.text(xr + 14, mid(r_a, ash), "灰 8kg", size=18, fill=SUB, weight="700")
    s.path("M728 60 L738 60 L738 437 L728 437", stroke=MAIN, sw=1.6)
    s.text(730, 34, "煙突から", size=17, fill=MAIN, anchor="end")
    s.save(out)


def fig_landfill(out):
    """760x420。埋立地の断面。左の地面 y=130、くぼみの底 (120,320)-(440,336)、
    右は土手（上端 x=495..530）、その先の低い地面 y=346 に水処理の建物。"""
    s = SVG(760, 420, "埋立地の底には水を通さない幕があり、しみた雨水は管で集めて処理してから流す")
    soil = "#eee7dc"
    s.path("M0 130 L60 130 L120 320 L440 336 L495 130 L530 130 L585 346 L760 346 L760 420 L0 420 Z",
           stroke=SUB, sw=1.6, fill=soil)
    s.path("M76 180 L120 320 L440 336 L481 180 Z", stroke=MUTED, sw=1, fill="#d6d6d6")
    s.path("M67 152 L76 180 L481 180 L489 152 Z", stroke=SUB, sw=1, fill=soil)
    s.text(278, 173, "上にかぶせた土", size=17, anchor="middle")
    s.text(278, 240, "灰と、燃えなかった物", size=20, anchor="middle", weight="700")
    s.path("M60 130 L120 320 L440 336 L495 130", stroke=FOCUS, sw=6)
    s.text(278, 366, "水を通さない幕", size=19, fill=FOCUS, anchor="middle", weight="700")
    s.text(278, 44, "雨", size=20, fill=MAIN, anchor="middle", weight="700")
    for x in (130, 204, 352, 426):
        s.arrow(x, 56, x, 136, stroke=MAIN, sw=3)
    for x in (150, 400):
        s.arrow(x, 196, x, 292, stroke=MAIN, sw=3, dash="7 6")
    s.line(136, 310, 428, 325, stroke=MAIN, sw=6)
    s.arrow(428, 325, 606, 325, stroke=MAIN, sw=6)
    s.rect(612, 282, 78, 64, fill="#ffffff", stroke=INK, sw=2)
    s.text(651, 321, "水処理", size=18, anchor="middle", weight="700")
    s.arrow(692, 325, 748, 325, stroke=MAIN, sw=4)
    s.text(748, 266, "きれいにして流す", size=18, fill=MAIN, anchor="end", weight="700")
    s.save(out)


FIGURES = {
    "fig1-mass-balance.svg": fig_mass,
    "fig2-landfill.svg": fig_landfill,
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
