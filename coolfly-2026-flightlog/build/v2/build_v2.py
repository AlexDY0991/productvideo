"""v2 prototype article (passport flight log): cover with two taps, L02 and L07 visa pages.

python3 build/v2/cover.py && python3 build/v2/legs.py && python3 build/v2/build_v2.py
  -> dist/flightlog_v2.preview.html, dist/flightlog_v2.preview.standalone.html

Cover   tap 1: the graphite cover folds open on its spine -> holder page of Dream ST
        tap 2: the book drops, the aircraft lifts out of its ID photo and hovers; departure stamp; arrow
L02     tap:   the frosted page thaws from the centre out, the battery fills bar by bar, the photo
               drops in and the 春晚 seal lands across its corner
L07     tap:   the crate opens on the page, the dealers' test flights glide in over the lake,
               photo, DELIVERY stamp beside the title
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import svgkit as K  # noqa: E402
from wechat_out import write_outputs  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
V2 = ROOT / "assets" / "v2"
S00 = json.loads((V2 / "layout_s00.json").read_text())
LEGS = json.loads((V2 / "layout_legs.json").read_text())
COPY = json.loads((ROOT / "content" / "copy.json").read_text(encoding="utf-8"))

FOLD = "0.45 0 0.85 0.55"      # slow start, quick finish: the cosine of a page turning
LIFT = "0.4 0 0.2 1"
SLAM = "0.6 0 1 0.6"


def keys() -> list[str]:
    ks = set()
    for lay in [S00, *LEGS.values()]:
        for v in lay.values():
            if isinstance(v, dict) and "img" in v:
                ks.add(v["img"])
            elif isinstance(v, str) and v.endswith((".jpg", ".png")):
                ks.add(v)
    return sorted(ks)


def build(u) -> str:
    def im(d: dict, dx: float = 0, dy: float = 0) -> str:
        return K.image(u(d["img"]), d["x"] + dx, d["y"] + dy, d["w"], d["h"])

    def full(name: str, h: float) -> str:
        return K.image(u(name), 0, 0, 1080, h)

    def pulse(d: dict) -> str:
        return K.leaf(im(d), K.loop_opacity([1, 0.35, 1], 1.6))

    def hover(d: dict, begin: float = 0, amp: float = 14) -> str:
        return K.leaf(im(d), K.loop_translate([(0, 0), (0, -amp), (0, 0)], dur=3.2, begin=begin))

    def stamp_layers(d: dict, start: float, s0: float = 1.8) -> list[K.Layer]:
        cx, cy = d["x"] + d["w"] / 2, d["y"] + d["h"] / 2
        t, s = K.pop_at(cx, cy, s0, start, 0.24, SLAM)
        return [K.Layer("stamp pos", [], [K.appear(start, 0.06), t]),
                K.Layer("stamp", [im(d)], [s], rides=True)]

    def bar(b: dict) -> str:
        return (f'<rect x="{b["x"]}" y="{b["y"]}" width="{b["w"]}" height="{b["h"]}" rx="6" '
                f'fill="#FF5A00"/>')

    # ------------------------------------------------ cover
    L = S00
    H, D = L["h"], L["D"]
    a = L["air"]
    s0 = a["s0"]
    t0 = (a["x0"] - s0 * a["x"], a["y0"] - s0 * a["y"] + D)    # the book layer starts D higher
    take_off = K.chain([
        K.Layer("desk", [im(L["desk"])], [K.appear(0)]),
        K.Layer("book", [im(L["book"])], [K.appear(0), K.slide_in(0, -D, 0, 1.1, K.EASE)]),
        K.Layer("lift", [], [K.appear(0), K.ClickAnim("translate", 0, 1.5, t0, (0, 0), LIFT)], rides=True),
        K.Layer("grow", [hover(a, amp=16)], [K.ClickAnim("scale", 0, 1.5, (s0, s0), (1, 1), LIFT)], rides=True),
        *stamp_layers(L["stamp"], 1.6),
        K.Layer("arrow", [K.leaf(im(L["arrow"]), K.loop_translate([(0, 0), (0, 12), (0, 0)], dur=1.4))],
                [K.appear(2.1, 0.5)]),
    ], K.click_rect(0, 0, 1080, H))
    cv = L["cover"]
    shade = (f'<rect x="{cv["x"]}" y="{cv["y"]}" width="{cv["w"]}" height="{cv["h"]}" rx="30" fill="#000"/>')
    open_book = K.chain([
        # everything that must outlive the fold sits in the first layer's content: the fold layers are
        # transient (they end collapsed), so nothing may be nested inside them but the click rect
        K.Layer("open page", [im(L["open"]), pulse(L["hint2"]), take_off], [K.appear(0)]),
        K.Layer("fold hinge", [], [K.ClickAnim("translate", 0, 1.1, (0, 0), (cv["hinge"], 0), FOLD)], transient=True),
        K.Layer("fold", [im(cv)], [K.ClickAnim("scale", 0, 1.1, (1, 1), (0, 1), FOLD)], transient=True),
        K.Layer("fold shade", [shade], [K.ClickAnim("opacity", 0, 1.1, (0,), (0.6,), FOLD)], transient=True),
    ], K.click_rect(0, 0, 1080, H))
    cover = K.screen(H, im(L["closed"]) + pulse(L["hint1"]) + open_book)

    # ------------------------------------------------ L02: thaw
    l = LEGS["L02"]
    h = l["h"]
    thaw = K.chain([
        # the thaw spreads from the centre: nested crops of the clean page, each fading in a little later
        K.Layer("thaw core", [K.image_crop(u(l["after"]), 1080, h, 300, 420, 480, 860)], [K.appear(0, 0.45)]),
        K.Layer("thaw mid", [K.image_crop(u(l["after"]), 1080, h, 150, 240, 780, 1300)], [K.appear(0.2, 0.55)]),
        K.Layer("thaw all", [full(l["after"], h)], [K.appear(0.45, 0.8)]),
        *[K.Layer(f"bar {i}", [bar(b)], [K.appear(1.0 + i * 0.15, 0.1)]) for i, b in enumerate(l["bars"])],
        K.Layer("photo", [im(l["photo"])], [K.appear(1.55, 0.3), K.slide_in(0, -70, 1.55, 0.5)]),
        *stamp_layers(l["stamp"], 2.1),
    ], K.click_rect(0, 0, 1080, h))
    l02 = K.screen(h, full(l["static"], h) + pulse(l["hint"]) + thaw + hover(l["air"], begin=-1.1))

    # ------------------------------------------------ L07: unboxing
    l = LEGS["L07"]
    h = l["h"]
    hb = l["hint"]
    unbox = K.chain([
        K.Layer("open crate", [K.image_crop(u(l["static"]), 1080, h, hb["x"], hb["y"], hb["w"], hb["h"]), im(l["open"])],
                [K.appear(0, 0.35)]),
        K.Layer("test flights", [hover(l["air"], begin=-2.0)], [K.appear(0.5, 0.4), K.slide_in(320, -60, 0.5, 1.2)]),
        K.Layer("photo", [im(l["photo"])], [K.appear(1.75, 0.3), K.slide_in(0, -70, 1.75, 0.5)]),
        *stamp_layers(l["stamp"], 2.3),
    ], K.click_rect(0, 0, 1080, h))
    l07 = K.screen(h, full(l["static"], h) + pulse(l["hint"]) + unbox)

    P = K.paragraph
    return K.article([
        P(COPY["article"]["intro"], 15, "#3e3e3e", "left", margin="0 0 16px"),
        cover,
        l02,
        l07,
        P("（v2 原型：封面 + 第 02 站 + 第 07 站）", 13, "#8A8478", "center", margin="20px 0 28px"),
    ])


if __name__ == "__main__":
    write_outputs("flightlog_v2", build, keys(), local_dir="assets/v2", title=COPY["article"]["title"])
