"""Full article: cover take-off, preface, 9 legs (tap to stamp), next stop + egg.

python3 build/compose.py && python3 build/render_long.py && python3 build/build_article.py
  -> dist/flightlog.preview.html, dist/flightlog.preview.standalone.html
  -> dist/flightlog.article.wechat.html + dist/flightlog.insert.js (once url_map.json has every image)
S10 (annual data) is on hold and left out.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))
import svgkit as K  # noqa: E402
from wechat_out import write_outputs  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
FINAL = ROOT / "assets" / "final"
COPY = json.loads((ROOT / "content" / "copy.json").read_text(encoding="utf-8"))
LAYOUT = json.loads((FINAL / "layout.json").read_text(encoding="utf-8"))
EGG_LONG = "egg_long.jpg"
EGG_LONG_H = Image.open(FINAL / EGG_LONG).height

HOVER_PHASES = [0, -1.1, -2.3, -0.6, -1.7, -2.8]


def keys() -> list[str]:
    ks = {EGG_LONG}
    for lay in LAYOUT.values():
        for v in lay.values():
            if isinstance(v, dict) and "img" in v:
                ks.add(v["img"])
    return sorted(ks)


def build(u) -> str:
    def layer(screen: str, name: str, dx: float = 0, dy: float = 0) -> str:
        L = LAYOUT[screen][name]
        return K.image(u(L["img"]), L["x"] + dx, L["y"] + dy, L["w"], L["h"])

    def pulse(screen: str, name: str) -> str:
        return K.leaf(layer(screen, name), K.loop_opacity([1, 0.35, 1], 1.6))

    def hint_patch(screen: str) -> str:
        bg, h = LAYOUT[screen]["bg"], LAYOUT[screen]["hint"]
        return K.image_crop(u(bg["img"]), bg["w"], bg["h"], h["x"] - 8, h["y"] - 8, h["w"] + 16, h["h"] + 16)

    hover_i = iter(HOVER_PHASES * 3)

    def hover(screen: str) -> str:
        return K.leaf(layer(screen, "air"),
                      K.loop_translate([(0, 0), (0, -14), (0, 0)], dur=3.2, begin=next(hover_i)))

    # ---------------- S00 cover: tap to take off
    S = "S00"
    lay = LAYOUT[S]
    up = lay["takeoff"]
    cover_static = layer(S, "bg") + layer(S, "parked") + pulse(S, "hint")
    cover_chain = K.chain([
        K.Layer("patch", [layer(S, "bg")], [K.appear(0)]),
        K.Layer("aircraft", [K.leaf(layer(S, "air", dy=-up),
                                    K.loop_translate([(0, 0), (0, -16), (0, 0)], dur=3.2))],
                [K.slide_in(0, up, 0, 1.4, "0.4 0 0.2 1")]),
        K.Layer("title", [layer(S, "title")], [K.appear(1.5, 0.6), K.slide_in(0, 40, 1.5, 0.6)]),
        K.Layer("arrow", [K.leaf(layer(S, "arrow"), K.loop_translate([(0, 0), (0, 14), (0, 0)], dur=1.2))],
                [K.appear(2.4, 0.5)]),
    ], K.click_rect(0, 0, 1080, lay["h"]))
    cover = K.screen(lay["h"], cover_static + cover_chain)

    # ---------------- S01 preface: dot travels along the route
    S = "S01"
    lay = LAYOUT[S]
    pts, kt = K.path_points_even([tuple(p) for p in lay["route"]])
    dot = K.leaf(layer(S, "dot"), K.loop_translate(pts, dur=12, key_times=kt, spline=None))
    preface = K.screen(lay["h"], layer(S, "bg") + dot)

    # ---------------- legs: tap to stamp, photo slides out
    legs = []
    for leg in COPY["legs"]:
        S = leg["id"]
        lay = LAYOUT[S]
        static = layer(S, "bg") + (hover(S) if "air" in lay else "") + pulse(S, "hint")
        ch = K.chain([
            K.Layer("hint patch", [hint_patch(S)], [K.appear(0)]),
            K.Layer("stamp", [layer(S, "stamp")], [K.appear(0, 0.12), K.slide_in(0, -90, 0, 0.32, K.EASE_IN)]),
            K.Layer("photo", [layer(S, "photo")], [K.appear(0.6, 0.5), K.slide_in(0, 50, 0.6, 0.5)]),
        ], K.click_rect(0, 0, 1080, lay["h"]))
        legs.append(K.screen(lay["h"], static + ch))

    # ---------------- S11 next stop + egg
    end = K.screen(LAYOUT["S11"]["h"], layer("S11", "bg"))
    ic = LAYOUT["EGG"]["icon"]
    icon = K.leaf(layer("EGG", "icon"), K.loop_rotate([-6, 6, -6], ic["x"] + ic["w"] / 2, ic["y"] + ic["h"], 1.6))
    egg = K.expand(u(LAYOUT["EGG"]["btn"]["img"]), LAYOUT["EGG"]["h"], u(EGG_LONG), EGG_LONG_H, overlay=icon)

    P = K.paragraph
    return K.article([
        P(COPY["article"]["intro"], 15, "#3e3e3e", "left", margin="0 0 16px"),
        cover,
        preface,
        *legs,
        end,
        egg,
        P(COPY["article"]["comment_prompt"], 15, "#1D1D1F", "center", margin="24px 0 32px"),
    ])


if __name__ == "__main__":
    write_outputs("flightlog", build, keys(), local_dir="assets/final", title=COPY["article"]["title"])
