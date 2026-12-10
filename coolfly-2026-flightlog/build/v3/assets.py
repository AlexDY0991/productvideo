"""Render every image of the v3 journey: world slices (with stands, tags and the cover title baked in),
aircraft sprites and their shadows, event cards, tip pills and the launch-screen text.

python3 build/v3/assets.py            -> assets/v3/*  and assets/v3/manifest.json
"""
from __future__ import annotations

import json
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
import layout as L  # noqa: E402

OUT = ROOT / "assets" / "v3"
WORK = ROOT / "assets" / "work" / "v3"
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

def card_html(idx: str, meta: str, title: str, body: str, w: int = 680, kicker_color: str = ORANGE) -> str:
    return (
        f'<div style="position:absolute;left:28px;top:20px;width:{w - 56}px;box-sizing:border-box;padding:38px 44px 42px;'
        f'background:{PAGE};border-radius:28px;box-shadow:0 22px 44px rgba(52,40,26,.30),0 3px 8px rgba(52,40,26,.16);">'
        f'<div style="display:flex;align-items:center;gap:18px;font:600 26px/1 {F_MONO};color:{kicker_color};'
        f'letter-spacing:2px">{idx}<span style="flex:1;height:2px;background:{ORANGE};opacity:.35"></span>'
        f'<span style="color:{GREY};font-weight:500;letter-spacing:1px">{meta}</span></div>'
        f'<div style="font:700 52px/1.25 {F_CJK};color:{INK};margin-top:22px;letter-spacing:1px">{title}</div>'
        f'<div style="font:400 33px/1.62 {F_CJK};color:{BODY};margin-top:14px;text-align:justify">{body}</div>'
        f'</div>'
    )


def pill_html(text: str, dark: bool = True) -> str:
    bg, fg = (INK, "#fff") if dark else ("rgba(255,255,255,.94)", INK)
    return (
        f'<div style="position:absolute;left:16px;top:12px;display:inline-flex;align-items:center;gap:16px;'
        f'padding:18px 32px 18px 26px;background:{bg};border-radius:60px;font:500 32px/1 {F_CJK};color:{fg};'
        f'letter-spacing:3px;box-shadow:0 10px 22px rgba(0,0,0,.26)">'
        f'<span style="width:16px;height:16px;border-radius:50%;background:{ORANGE};box-shadow:0 0 0 6px rgba(255,90,0,.28)">'
        f'</span>{text}</div>'
    )


def tag_html(idx: str, label: str) -> str:
    return (
        f'<div style="position:absolute;left:10px;top:8px;display:inline-flex;align-items:center;gap:12px;'
        f'padding:11px 20px 11px 14px;background:rgba(255,255,255,.93);border-radius:40px;'
        f'font:600 23px/1 {F_MONO};color:{INK};letter-spacing:1.5px;box-shadow:0 6px 14px rgba(40,30,20,.22)">'
        f'<span style="display:inline-block;min-width:34px;height:34px;line-height:34px;border-radius:17px;'
        f'background:{ORANGE};color:#fff;text-align:center;font-size:19px;letter-spacing:0">{idx}</span>'
        f'<span style="font-family:{F_MONO}">{label}</span></div>'
    )


def title_html() -> str:
    return (
        f'<div style="position:absolute;left:0;top:0;width:1080px;text-align:center">'
        f'<div style="font:600 26px/1 {F_MONO};color:{ORANGE};letter-spacing:9px;margin-top:118px">'
        f'COOLFLY · FLIGHT LOG 2026</div>'
        f'<div style="font:700 112px/1.08 {F_PLEX};color:{INK};margin-top:34px;letter-spacing:-1px">CoolFly 2026</div>'
        f'<div style="font:700 112px/1.08 {F_CJK};color:{INK};letter-spacing:14px;margin-top:4px">飞行日志</div>'
        f'<div style="font:400 36px/1 {F_CJK};color:{BODY};margin-top:34px;letter-spacing:6px">'
        f'{COPY["S00"]["title_after_click"]}</div>'
        f'</div>'
    )


def screen_text_html() -> str:
    return (
        f'<div style="position:absolute;left:0;top:0;width:600px;height:460px;display:flex;flex-direction:column;'
        f'align-items:center;justify-content:center;background:{INK}">'
        f'<div style="font:600 40px/1 {F_MONO};color:{ORANGE};letter-spacing:10px">COOLFLY</div>'
        f'<div style="font:700 92px/1.05 {F_PLEX};color:#fff;margin-top:26px;letter-spacing:2px">BORN TO</div>'
        f'<div style="font:700 92px/1.05 {F_PLEX};color:#fff;letter-spacing:2px">RISE</div>'
        f'<div style="font:500 44px/1 {F_CJK};color:#fff;opacity:.85;margin-top:26px;letter-spacing:12px">生而向上</div>'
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


# ---------------------------------------------------------------- sprites

def hero_shadow(w: int) -> Image.Image:
    return soft_ellipse(w * 0.62, w * 0.17, 0.34, 9)


def make_sprites(man: dict) -> None:
    def save(key: str, im: Image.Image) -> None:
        p = OUT / f"sp_{key}.png"
        im.save(p)
        man[f"sp_{key}"] = dict(file=p.name, w=im.width, h=im.height)

    save("hero", sprite("dreamst_pilot", L.HERO_W))
    save("hero_shadow", hero_shadow(L.HERO_W))
    save("urban_pilot", sprite("urban_pilot", 140))
    save("urban_robot", sprite("urban_robot", 150))
    save("urban_shadow", soft_ellipse(110, 32, 0.32, 8))
    save("pro_pilot", sprite("dreampro_pilot", 150))
    save("pro_shadow", hero_shadow(150))
    save("st_pilot_s", sprite("dreamst_pilot", 132))
    save("st_shadow_s", hero_shadow(132))
    save("pro_pilot_s", sprite("dreampro_pilot", 132))
    save("urban_pilot_s", sprite("urban_pilot", 92))
    save("urban_shadow_s", soft_ellipse(74, 22, 0.30, 7))


# ---------------------------------------------------------------- world

def bake_world(man: dict, text_png: dict) -> None:
    import cv2
    import edits
    bgr = edits.apply(cv2.imread(str(ROOT / "assets" / "work" / "v3_strip_full.png")))
    strip = Image.fromarray(cv2.cvtColor(bgr, cv2.COLOR_BGR2RGB)).convert("RGBA").crop((0, 0, 1080, L.H_END))
    for s in L.STATICS:
        if "stand" in s:
            cx, cy, rx = s["stand"]
            draw_stand(strip, cx, cy, rx)
        sp = sprite(s["sprite"], s["w"])
        fx, fy = s["foot"]
        sh = soft_ellipse(s["w"] * 0.7, s["w"] * 0.2, 0.38, 6)
        strip.alpha_composite(sh, (round(fx - sh.width / 2), round(fy - sh.height / 2)))
        strip.alpha_composite(sp, (round(fx - sp.width / 2), round(fy - sp.height * 0.86)))
    title = Image.open(text_png["title"]).convert("RGBA")
    strip.alpha_composite(title, (0, 0))
    for i, (idx, label, x, y) in enumerate(L.TAGS):
        t = Image.open(text_png[f"tag{i}"]).convert("RGBA")
        strip.alpha_composite(t, (x, y))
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
    for i, (idx, label, *_ ) in enumerate(L.TAGS):
        job(f"tag{i}", tag_html(idx, label), 520, 80, keep_canvas=True)
    job("screen_src", screen_text_html(), 600, 460, keep_canvas=True)
    s01 = COPY["S01"]["lines"]
    job("card_S01", card_html("2026", "HGH", "这一年的航程", "".join(s01), w=490), 490, 760)
    for lid, leg in LEGS.items():
        meta = {"L01": "2026.01 · LAS", "L02": "2026.02 · 春晚", "L03": "2026.07 · OSH", "L04": "08.13 · HGH",
                "L05": "2026.09 · BER/FR", "L06": "2026.09–10", "L07": "2026 Q3", "L08": "2026.10 · MLE",
                "L09": "2026.11–12"}[lid]
        job(f"card_{lid}", card_html(lid[1:], meta, leg["title"], leg["body"]), 680, 700)
    s11 = COPY["S11"]["lines"]
    job("card_S11", card_html("NEXT", "2027.01 · LAS", "下一站：CES 2027",
                              f'{s11[0]}<br><span style="color:{INK};font-weight:700">{s11[2]}</span><br>'
                              f'<span style="font-family:{F_MONO};color:{ORANGE};font-weight:600;letter-spacing:2px">'
                              f'{s11[3]}</span>', w=960), 960, 620)
    job("tip_go", pill_html("轻触 · 起飞"), 420, 120)
    job("tip_next", pill_html("轻触 · 继续飞行"), 460, 120)
    render([{k: v for k, v in j.items() if k in ("html", "width", "height", "out")} for j in jobs])
    for j in jobs:
        if not j["keep"]:
            w, h = crop_alpha(Path(j["out"]))
            man[j["key"]] = dict(file=Path(j["out"]).name, w=w, h=h)
        elif j["key"].startswith("tag"):
            crop_alpha(Path(j["out"]), pad=0)
    # launch screen: perspective onto the blank stage screen
    scr, x0, y0 = warp_to_quad(Image.open(text_png["screen_src"]),
                               [(808, 11657), (968, 11693), (966, 11828), (806, 11790)])
    scr.save(OUT / "screen_l04.png")
    man["screen_l04"] = dict(file="screen_l04.png", w=scr.width, h=scr.height, x=x0, y=y0)
    make_sprites(man)
    bake_world(man, text_png)
    (OUT / "manifest.json").write_text(json.dumps(man, indent=1, ensure_ascii=False))
    print(json.dumps({k: v for k, v in man.items() if k != "bg"}, ensure_ascii=False)[:1500])
    print("bg", [(b["file"], b["kb"]) for b in man["bg"]])


if __name__ == "__main__":
    main()
