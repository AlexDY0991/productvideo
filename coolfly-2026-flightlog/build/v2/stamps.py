"""Entry / exit stamps, drawn as vector and inked with an SVG turbulence filter.

Each stamp is its own design (shape, wording, ink) like real passport stamps.
python3 build/v2/stamps.py -> assets/v2/stamp_<id>.png
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import kit as K  # noqa: E402

OUT = K.ROOT / "assets" / "v2"
ORANGE = "#F2560A"
GRAPHITE = "#2E2E33"
VERMILION = "#D63A1E"

T = 'font-family="{f}" font-weight="{w}" font-size="{s}" letter-spacing="{ls}" fill="{c}" text-anchor="middle"'


def t(x, y, s, txt, c, w=600, f="Noto Sans", ls=0, extra=""):
    return f'<text x="{x}" y="{y}" {T.format(f=f, w=w, s=s, ls=ls, c=c)} {extra}>{K.E(txt)}</text>'


def arc_text(cx, cy, r, txt, c, s=20, top=True, ls=4, pid="a"):
    if top:
        d = f"M {cx - r} {cy} A {r} {r} 0 0 1 {cx + r} {cy}"
    else:
        d = f"M {cx - r} {cy} A {r} {r} 0 0 0 {cx + r} {cy}"
    return (f'<path id="{pid}" d="{d}" fill="none"/>'
            f'<text font-family="Noto Sans, Noto Sans CJK SC" font-weight="600" font-size="{s}" letter-spacing="{ls}" fill="{c}">'
            f'<textPath href="#{pid}" startOffset="50%" text-anchor="middle">{K.E(txt)}</textPath></text>')


def plane(x, y, s, c, rot=-35):
    # tiny generic aircraft glyph used on real stamps (not a CoolFly product drawing)
    return (f'<g transform="translate({x} {y}) rotate({rot}) scale({s})" fill="{c}">'
            '<path d="M0 -20 C3 -20 4 -14 4 -8 L22 2 L22 7 L4 2 L3 13 L9 18 L9 21 L0 19 L-9 21 L-9 18 L-3 13 L-4 2 L-22 7 L-22 2 L-4 -8 C-4 -14 -3 -20 0 -20Z"/></g>')


def stamp_departure():
    c = ORANGE
    w, h = 520, 330
    b = (f'<rect x="14" y="14" width="{w - 28}" height="{h - 28}" rx="26" fill="none" stroke="{c}" stroke-width="7"/>'
         f'<rect x="28" y="28" width="{w - 56}" height="{h - 56}" rx="16" fill="none" stroke="{c}" stroke-width="2.5"/>'
         + t(w / 2, 86, 30, "出境 · DEPARTURE", c, 700, ls=4)
         + f'<line x1="52" y1="108" x2="{w - 52}" y2="108" stroke="{c}" stroke-width="2.5"/>'
         + t(w / 2 - 34, 208, 104, "HGH", c, 700, "IBM Plex Mono", ls=6)
         + plane(w / 2 + 150, 170, 1.7, c, rot=40)
         + t(w / 2, 258, 30, "2026 · 01 · 01", c, 600, "IBM Plex Mono", ls=3)
         + t(w / 2, 294, 21, "生而向上 · BORN TO RISE", c, 600, ls=3))
    return w, h, b, -7


def stamp_seal_chunwan():
    """Square vermilion seal, white characters (阴文) - 春晚 / 飞行."""
    c = VERMILION
    w = h = 330
    chars = "春晚飞行"
    b = f'<rect x="18" y="18" width="{w - 36}" height="{h - 36}" rx="18" fill="{c}"/>'
    pos = [(w * 0.31, h * 0.43), (w * 0.69, h * 0.43), (w * 0.31, h * 0.83), (w * 0.69, h * 0.83)]  # rows: 春晚 / 飞行
    for ch, (x, y) in zip(chars, pos):
        b += t(x, y, 118, ch, "#F6F2EA", 700, "Noto Sans CJK SC", extra='style="paint-order:stroke"')
    b += f'<rect x="30" y="30" width="{w - 60}" height="{h - 60}" rx="10" fill="none" stroke="#F6F2EA" stroke-width="4"/>'
    return w, h, b, 4


def stamp_cold():
    """Small graphite oval: -30°C"""
    c = GRAPHITE
    w, h = 340, 210
    b = (f'<ellipse cx="{w / 2}" cy="{h / 2}" rx="{w / 2 - 12}" ry="{h / 2 - 12}" fill="none" stroke="{c}" stroke-width="5"/>'
         f'<ellipse cx="{w / 2}" cy="{h / 2}" rx="{w / 2 - 24}" ry="{h / 2 - 24}" fill="none" stroke="{c}" stroke-width="2"/>'
         + t(w / 2, h / 2 + 28, 66, "−30°C", c, 600, "IBM Plex Mono")
         + t(w / 2, h / 2 - 32, 18, "低温飞行 · COLD", c, 700, ls=3)
         + t(w / 2, h / 2 + 62, 15, "2026 · 02", c, 600, "IBM Plex Mono", ls=3))
    return w, h, b, -9


def stamp_delivery():
    c = ORANGE
    w, h = 470, 300
    notch = 30
    pts = (f"{notch},10 {w - notch},10 {w - 10},{notch} {w - 10},{h - notch} {w - notch},{h - 10} "
           f"{notch},{h - 10} 10,{h - notch} 10,{notch}")
    b = (f'<polygon points="{pts}" fill="none" stroke="{c}" stroke-width="7"/>'
         + t(w / 2, 74, 28, "交付 · DELIVERY", c, 700, ls=5)
         + t(w / 2, 166, 82, "CANADA", c, 700, "IBM Plex Mono", ls=4)
         + f'<line x1="50" y1="196" x2="{w - 50}" y2="196" stroke="{c}" stroke-width="2.5"/>'
         + t(w / 2, 240, 30, "2026 · Q3", c, 600, "IBM Plex Mono", ls=4)
         + t(w / 2, 274, 18, "首批交付北美 · NORTH AMERICA", c, 600, ls=2))
    return w, h, b, 6


STAMPS = {
    "S00": stamp_departure,
    "L02": stamp_seal_chunwan,
    "L02b": stamp_cold,
    "L07": stamp_delivery,
}


def render(keys=None):
    jobs = []
    for i, (k, fn) in enumerate(STAMPS.items()):
        if keys and k not in keys:
            continue
        w, h, body, rot = fn()
        pad = 40
        W, H = w + 2 * pad, h + 2 * pad
        art = K.svg(W, H, f'<g filter="url(#ink)" transform="rotate({rot} {W / 2} {H / 2}) translate({pad} {pad})">{body}</g>',
                    K.ink_defs(seed=5 + i * 7))
        jobs.append({"html": art, "width": W, "height": H, "out": str(OUT / f"stamp_{k}.png")})
    K.render(jobs)


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    render()
    print("stamps ok")
