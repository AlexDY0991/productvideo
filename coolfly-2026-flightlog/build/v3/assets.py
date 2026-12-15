"""Render every image of the v3 journey: world slices (with stands and the cover title baked in, then the finale
cloud band), aircraft sprites and their shadows, event cards, clay stop pins and tap buttons (build/v3/clay.py),
the finale sign and the launch-screen text.

python3 build/v3/assets.py            -> assets/v3/*  and assets/v3/manifest.json
LOOK=2d python3 build/v3/assets.py     -> assets/v3_2d/*: the same journey on the 2D hand-painted world
                                          (assets/work/v3_strip_2d.png, from build/v3/restyle_stitch.py)
"""
from __future__ import annotations

import json
import os
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageFilter

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "build"))
sys.path.insert(0, str(ROOT / "build" / "v2"))
sys.path.insert(0, str(ROOT / "build" / "v3"))
from compose import draw_stand, soft_ellipse, sprite  # noqa: E402
from kit import BODY, F_CJK, F_MONO, GREY, INK, ORANGE, PAGE, render  # noqa: E402
import cards as C  # noqa: E402
import layout as L  # noqa: E402

LOOK = os.environ.get("LOOK", "clay")              # clay (miniature) | 2d (hand-painted animation)
SUFFIX = "" if LOOK == "clay" else f"_{LOOK}"
OUT = ROOT / "assets" / f"v3{SUFFIX}"
WORK = ROOT / "assets" / "work" / f"v3{SUFFIX}"
COPY = json.loads((ROOT / "content" / "copy.json").read_text())
LEGS = {l["id"]: l for l in COPY["legs"]}
F_PLEX = "'IBM Plex Sans','Noto Sans CJK SC',sans-serif"


def crop_alpha(path: Path, pad: int = 2) -> tuple[int, int]:
    im = Image.open(path).convert("RGBA")
    x0, y0, x1, y1 = im.getbbox()
    im = im.crop((max(0, x0 - pad), max(0, y0 - pad), min(im.width, x1 + pad), min(im.height, y1 + pad)))
    im.save(path)
    return im.size


# ---------------------------------------------------------------- text images

def title_html() -> str:
    return (
        f'<div style="position:absolute;left:0;top:0;width:1080px;text-align:center">'
        f'<div style="font:600 26px/1 {C.F_CODE};color:{ORANGE};letter-spacing:9px;margin-top:118px">'
        f'COOLFLY · FLIGHT LOG 2026</div>'
        f'<div style="font:700 116px/1.08 {C.F_DISP};color:{INK};margin-top:34px;letter-spacing:-2px">CoolFly 2026</div>'
        f'<div style="font:700 112px/1.08 {C.F_DISP};color:{INK};letter-spacing:14px;margin-top:4px">飞行日志</div>'
        f'<div style="font:400 38px/1 {C.F_TXT};color:{BODY};margin-top:36px;letter-spacing:6px">'
        f'{COPY["S00"]["title_after_click"]}</div>'
        f'</div>'
    )


def warp_to_quad(src: Image.Image, quad: list[tuple[float, float]]) -> tuple[Image.Image, int, int]:
    """Perspective-warp src onto quad (tl, tr, br, bl in strip coords). Returns image and its top-left."""
    import cv2
    xs, ys = [p[0] for p in quad], [p[1] for p in quad]
    x0, y0 = int(min(xs)) - 2, int(min(ys)) - 2
    w, h = int(max(xs)) - x0 + 4, int(max(ys)) - y0 + 4
    s = np.float32([[0, 0], [src.width, 0], [src.width, src.height], [0, src.height]])
    d = np.float32([[x - x0, y - y0] for x, y in quad])
    m = cv2.getPerspectiveTransform(s, d)
    a = cv2.warpPerspective(np.asarray(src.convert("RGBA")), m, (w, h), flags=cv2.INTER_AREA)
    return Image.fromarray(a, "RGBA"), x0, y0


def unique_sizes(man: dict) -> None:
    """Give every uploaded image its own pixel size (transparent rows at the bottom), so that build/match_urls.py
    can tell same-layout cards apart after WeChat re-encodes them."""
    seen: set = set()
    old = OUT / "manifest.json"          # images already in the last manifest first: a new one must not shift them
    known = json.loads(old.read_text()) if old.exists() else {}
    def order(k):                         # known images in the order of their old height, so each keeps it
        o = known.get(k)
        return (not isinstance(o, dict), o.get("h", 0) if isinstance(o, dict) else 0, k)
    for key in sorted(man, key=order):
        m = man[key]
        p = OUT / m["file"]
        if p.suffix != ".png":
            continue
        w, h = m["w"], m["h"]
        while (w, h) in seen:
            h += 1
        if h != m["h"]:
            im = Image.open(p).convert("RGBA")
            pad = Image.new("RGBA", (w, h), (0, 0, 0, 0))
            pad.paste(im, (0, 0))
            pad.save(p)
            m["h"] = h
        seen.add((w, h))


# ---------------------------------------------------------------- sprites

def hero_shadow(w: int) -> Image.Image:
    return soft_ellipse(w * 0.62, w * 0.17, 0.34, 9)


def toon(key: str, width: int) -> Image.Image:
    """Official render in a cel look for the painted world: flattened colour, soft inner lines, ink outline.
    Pure image processing of the render (the aircraft is never redrawn by a model)."""
    import cv2
    big = np.array(sprite(key, width * 2))
    rgb, a = big[..., :3].copy(), big[..., 3]
    sm = rgb
    for _ in range(2):
        sm = cv2.bilateralFilter(sm, 7, 38, 7)
    m = a > 100
    px = sm[m].reshape(-1, 3).astype(np.float32)
    k = min(14, max(2, len(px) // 50))
    _, lab, cen = cv2.kmeans(px, k, None, (cv2.TERM_CRITERIA_EPS + cv2.TERM_CRITERIA_MAX_ITER, 20, 1.0), 2,
                             cv2.KMEANS_PP_CENTERS)
    flat = sm.copy()
    flat[m] = cen[lab.ravel()].astype(np.uint8)
    out = (0.6 * flat + 0.4 * sm).astype(np.float32)
    # lift the darkest greys a little: carbon parts read as painted, not as black holes
    out = 255 - (255 - out) * 0.9
    ink = np.array([62, 52, 44], np.float32)
    body = (a > 128).astype(np.uint8)
    ring = cv2.dilate(body, np.ones((3, 3), np.uint8)) - body
    out[ring > 0] = ink
    alpha = np.maximum(a, (ring * 230).astype(np.uint8))
    im = Image.fromarray(np.dstack([np.clip(out, 0, 255).astype(np.uint8), alpha]), "RGBA")
    return im.resize((width, round(im.height * width / im.width)), Image.LANCZOS)


def look_sprite(key: str, width: int) -> Image.Image:
    return toon(key, width) if LOOK == "2d" else sprite(key, width)


def make_sprites(man: dict) -> None:
    def save(key: str, im: Image.Image) -> None:
        p = OUT / f"sp_{key}.png"
        im.save(p)
        man[f"sp_{key}"] = dict(file=p.name, w=im.width, h=im.height)

    save("hero", look_sprite("dreamst_pilot", L.HERO_W))
    save("hero_shadow", hero_shadow(L.HERO_W))
    save("hero_hi", look_sprite("dreamst_pilot", L.HERO_W * 3))          # the finale climb scales it up
    save("urban_pilot", look_sprite("urban_pilot", 140))
    save("urban_robot", look_sprite("urban_robot", 150))
    save("urban_shadow", soft_ellipse(110, 32, 0.32, 8))
    save("pro_pilot", look_sprite("dreampro_pilot", 150))
    save("pro_shadow", hero_shadow(150))
    save("st_pilot_s", look_sprite("dreamst_pilot", 132))
    save("st_shadow_s", hero_shadow(132))
    save("pro_pilot_s", look_sprite("dreampro_pilot", 132))
    save("urban_pilot_s", look_sprite("urban_pilot", 92))
    save("urban_shadow_s", soft_ellipse(74, 22, 0.30, 7))


# ---------------------------------------------------------------- clay pins and buttons

def make_clay(man: dict) -> None:
    """Stop pins (anchor = the pin's tip) and tap buttons (anchor = the orange button's centre)."""
    import clay
    for i, (im, (ax, ay)) in enumerate(clay.pins([(idx, label) for idx, label, *_ in L.TAGS])):
        p = OUT / f"pin_{i:02d}.png"
        im.save(p, optimize=True)
        man[f"pin_{i:02d}"] = dict(file=p.name, w=im.width, h=im.height, ax=ax, ay=ay)
    keys = {"tip_go": "轻触 · 起飞", "tip_next": "轻触 · 继续飞行", "tip_up": COPY["FIN"]["tap"],
            "tip_music": "轻触 · 打开配乐"}
    for key, (im, (ax, ay)) in zip(keys, clay.buttons(list(keys.values()))):
        p = OUT / f"{key}.png"
        im.save(p, optimize=True)
        man[key] = dict(file=p.name, w=im.width, h=im.height, ax=ax, ay=ay)


# ---------------------------------------------------------------- world

def bake_world(man: dict, text_png: dict) -> None:
    import cv2
    import edits
    import finale
    import respace
    if LOOK == "clay":
        bgr = finale.extend(respace.apply(edits.apply(cv2.imread(str(ROOT / "assets" / "work" / "v3_strip_full.png")))))
    else:                        # repainted from the edited strip, edits already in
        bgr = cv2.imread(str(ROOT / "assets" / "work" / f"v3_strip{SUFFIX}.png"))
        if bgr.shape[0] < L.H_END:
            raise SystemExit(f"{LOOK}: the repainted strip still has the old spacing ({bgr.shape[0]} rows < {L.H_END}); "
                             "repaint the re-spaced strip first (build/jimeng/restyle.py, build/v3/restyle_stitch.py)")
    strip = Image.fromarray(cv2.cvtColor(bgr, cv2.COLOR_BGR2RGB)).convert("RGBA").crop((0, 0, 1080, L.H_END))
    for s in L.STATICS:
        if "stand" in s:
            cx, cy, rx = s["stand"]
            draw_stand(strip, cx, cy, rx)
        sp = look_sprite(s["sprite"], s["w"])
        fx, fy = s["foot"]
        sh = soft_ellipse(s["w"] * 0.7, s["w"] * 0.2, 0.38, 6)
        strip.alpha_composite(sh, (round(fx - sh.width / 2), round(fy - sh.height / 2)))
        strip.alpha_composite(sp, (round(fx - sp.width / 2), round(fy - sp.height * 0.86)))
    title = Image.open(text_png["title"]).convert("RGBA")
    strip.alpha_composite(title, (0, 0))
    full = strip.convert("RGB")
    WORK.mkdir(parents=True, exist_ok=True)
    full.save(WORK / "world_baked.jpg", quality=88)
    slices = []
    for i, y0 in enumerate(range(0, L.H_END, L.SLICE_H)):
        # 3 px of overlap with the next slice hides sub-pixel gaps between stacked images
        part = full.crop((0, y0, 1080, min(L.H_END, y0 + L.SLICE_H + 3)))
        p = OUT / f"bg_{i:02d}.jpg"
        part.save(p, quality=85, optimize=True, progressive=True)
        slices.append(dict(file=p.name, y=y0, h=part.height, kb=round(p.stat().st_size / 1024)))
    man["bg"] = slices


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    WORK.mkdir(parents=True, exist_ok=True)
    man: dict = {}
    jobs, text_png = [], {}

    def job(key: str, html: str, w: int, h: int, keep_canvas: bool = False):
        out = (WORK if keep_canvas else OUT) / f"{key}.png"
        jobs.append(dict(html=html, width=w, height=h, out=str(out), key=key, keep=keep_canvas))
        text_png[key] = out

    job("title", title_html(), 1080, 520, keep_canvas=True)
    job("screen_src", C.launch_screen(), 600, 460, keep_canvas=True)
    s01 = COPY["S01"]
    job("card_S01", C.preface_card(s01["kicker"], s01["title"], s01["lines"]), 540, 1200)
    for leg in COPY["legs"]:
        job(f"card_{leg['id']}", C.stop_card(leg["id"][1:], leg["place"], leg["date"], leg["title"], leg["body"],
                                              of=len(COPY["legs"])), 960, 800)
    s11 = COPY["S11"]
    import base64
    logo = "data:image/png;base64," + base64.b64encode((ROOT / "assets" / "brand" / "logo_dark.png").read_bytes()).decode()
    job("card_S11", C.finale_card(s11["kicker"], s11["place"], s11["line"], s11["when"]), 1020, 820)
    fin = COPY["FIN"]
    job("finale_sign", C.finale_sign(fin["kicker"], fin["lead"], fin["sign"], logo), 1080, 760)
    render([{k: v for k, v in j.items() if k in ("html", "width", "height", "out")} for j in jobs])
    for j in jobs:
        if not j["keep"]:
            w, h = crop_alpha(Path(j["out"]))
            man[j["key"]] = dict(file=Path(j["out"]).name, w=w, h=h)
    make_clay(man)
    unique_sizes(man)
    # launch screen: perspective onto the blank stage screen
    scr, x0, y0 = warp_to_quad(Image.open(text_png["screen_src"]),
                               [(808, 12847), (968, 12883), (966, 13018), (806, 12980)])
    scr.save(OUT / "screen_l04.png")
    man["screen_l04"] = dict(file="screen_l04.png", w=scr.width, h=scr.height, x=x0, y=y0)
    make_sprites(man)
    bake_world(man, text_png)
    (OUT / "manifest.json").write_text(json.dumps(man, indent=1, ensure_ascii=False))
    print(json.dumps({k: v for k, v in man.items() if k != "bg"}, ensure_ascii=False)[:1500])
    print("bg", [(b["file"], b["kb"]) for b in man["bg"]])


if __name__ == "__main__":
    main()
