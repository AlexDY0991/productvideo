"""Compose every screen's images from the chosen scenes + sprites + text layers.

python3 build/compose.py            -> assets/final/*.jpg|png + assets/final/layout.json
python3 build/compose.py --preview  -> also assets/work/preview_<screen>.jpg (all layers, after-click state)

Static things (scene, shadows, stands, parked aircraft, text) are baked into one
background per screen. Only what moves is a separate layer: flying aircraft
(hover loop), the cover aircraft (take-off), stamps, photos and hints.
"""
from __future__ import annotations

import json
import math
import subprocess
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

sys.path.insert(0, str(Path(__file__).resolve().parent))
from scene_prep import PAPER, flatten_bg, grade_sprite  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
COPY = json.loads((ROOT / "content" / "copy.json").read_text(encoding="utf-8"))
CFG = json.loads((ROOT / "content" / "scenes.json").read_text(encoding="utf-8"))
FINAL = ROOT / "assets" / "final"
WORK = ROOT / "assets" / "work"
PHOTOS = ROOT / "assets" / "photos"
PAPER_RGB = tuple(int(v) for v in PAPER)
W = 1080
SS = 3  # supersampling for drawn shapes

FONT_REG = "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc"
FONT_MED = "/usr/share/fonts/opentype/noto/NotoSansCJK-Medium.ttc"
FONT_LIGHT = "/usr/share/fonts/opentype/noto/NotoSansCJK-Light.ttc"
INK = (29, 29, 31)
ORANGE = (255, 90, 0)
GREY = (138, 132, 120)

# leg screen geometry
LEG_H = 1420
TEXT_Y = 1040
COVER_H = 1920
COVER_SCENE_Y = 560
S01_H = 1000
S11_TEXT_Y = 1030


# ------------------------------------------------------------------ helpers

def font(path: str, size: int) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(path, size)


def soft_ellipse(w: float, h: float, opacity: float, blur: float, color=(40, 36, 30)) -> Image.Image:
    pad = int(blur * 3) + 2
    m = Image.new("L", (int(w) + 2 * pad, int(h) + 2 * pad), 0)
    ImageDraw.Draw(m).ellipse([pad, pad, pad + w, pad + h], fill=int(255 * opacity))
    m = m.filter(ImageFilter.GaussianBlur(blur))
    out = Image.new("RGBA", m.size, color + (0,))
    out.putalpha(m)
    return out


def paste_center(base: Image.Image, layer: Image.Image, cx: float, cy: float) -> None:
    base.alpha_composite(layer, (round(cx - layer.width / 2), round(cy - layer.height / 2)))


def crop_alpha(im: Image.Image) -> Image.Image:
    a = im.getchannel("A").point(lambda v: 255 if v > 8 else 0)
    return im.crop(a.getbbox())


_sprite_cache: dict[str, Image.Image] = {}


def sprite(key: str, width: int) -> Image.Image:
    spec = CFG["sprites"][key]
    if key not in _sprite_cache:
        im = crop_alpha(Image.open(ROOT / spec["src"]).convert("RGBA"))
        if spec.get("grade") == "render":
            im = grade_sprite(im)
        else:
            im = grade_sprite(im, warmth=0.03, contrast=0.97, sat=0.96)
        _sprite_cache[key] = im
    im = _sprite_cache[key]
    return im.resize((width, round(im.height * width / im.width)), Image.LANCZOS)


def sprite_box(a: dict, offset=(0, 0)) -> tuple[Image.Image, int, int]:
    """Sprite image and its top-left (x, y) for a placement dict, in screen coords."""
    sp = sprite(a["sprite"], a["w"])
    fx, fy = CFG["sprites"][a["sprite"]]["foot"]
    gx, gy = a["g"]
    x = round(gx - fx * sp.width + offset[0])
    y = round(gy - a.get("alt", 0) - fy * sp.height + offset[1])
    return sp, x, y


def draw_stand(base: Image.Image, cx: float, cy: float, rx: float) -> None:
    """Low round exhibition stand, matching the clay look (cream top, grey side, thin orange rim)."""
    ry = rx * 0.40
    t = 16
    shadow = soft_ellipse(rx * 2.25, ry * 2.4, 0.30, 16)
    paste_center(base, shadow, cx + 6, cy + t + 8)
    w, h = int(2 * rx + 8), int(2 * ry + t + 8)
    lay = Image.new("RGBA", (w * SS, h * SS), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    ox, oy = 4 * SS, 4 * SS
    R, Ry, T = rx * SS, ry * SS, t * SS
    side = (196, 189, 177, 255)
    d.ellipse([ox, oy + T, ox + 2 * R, oy + T + 2 * Ry], fill=side)
    d.rectangle([ox, oy + Ry, ox + 2 * R, oy + Ry + T], fill=side)
    d.ellipse([ox, oy, ox + 2 * R, oy + 2 * Ry], fill=ORANGE + (255,))
    d.ellipse([ox + 2 * SS, oy + 2 * SS, ox + 2 * R - 2 * SS, oy + 2 * Ry - 2 * SS], fill=(236, 231, 222, 255))
    lay = lay.resize((w, h), Image.LANCZOS)
    # gentle top light
    g = np.asarray(lay).astype(np.float32)
    yy = np.linspace(1.03, 0.97, h)[:, None]
    g[..., :3] = np.clip(g[..., :3] * yy[..., None], 0, 255)
    lay = Image.fromarray(g.astype(np.uint8), "RGBA")
    base.alpha_composite(lay, (round(cx - w / 2), round(cy - ry - 4)))


def ground_shadow(base: Image.Image, a: dict, offset=(0, 0)) -> None:
    w, alt = a["w"], a.get("alt", 0)
    gx, gy = a["g"][0] + offset[0], a["g"][1] + offset[1]
    if alt:
        sh = soft_ellipse(w * 0.56, w * 0.15, 0.20, 14 + alt * 0.06)
    else:
        sh = soft_ellipse(w * 0.62, w * 0.15, 0.36, 9)
    paste_center(base, sh, gx, gy)


def place_static(base: Image.Image, a: dict, offset=(0, 0)) -> None:
    gx, gy = a["g"][0] + offset[0], a["g"][1] + offset[1]
    if a.get("stand"):
        draw_stand(base, gx, gy, a["w"] * 0.40)
    ground_shadow(base, a, offset)
    sp, x, y = sprite_box(a, offset)
    base.alpha_composite(sp, (x, y))


def group_layer(items: list[dict], offset=(0, 0)) -> tuple[Image.Image, int, int]:
    """All flying aircraft of a screen as one PNG (one hover loop), cropped, with its screen position."""
    boxes = [sprite_box(a, offset) for a in items]
    x0 = min(x for _, x, _ in boxes)
    y0 = min(y for _, _, y in boxes)
    x1 = max(x + s.width for s, x, _ in boxes)
    y1 = max(y + s.height for s, _, y in boxes)
    lay = Image.new("RGBA", (x1 - x0, y1 - y0), (0, 0, 0, 0))
    # far (smaller y ground) first
    for (s, x, y), a in sorted(zip(boxes, items), key=lambda t: t[1]["g"][1]):
        lay.alpha_composite(s, (x - x0, y - y0))
    return lay, x0, y0


def scene(key: str) -> Image.Image:
    p = WORK / f"scene_{key}.jpg"
    src = ROOT / CFG["scenes"][key]["src"]
    if not p.exists() or p.stat().st_mtime < src.stat().st_mtime:
        flatten_bg(Image.open(src)).save(p, quality=95)
    return Image.open(p).convert("RGBA")


def paper(h: int) -> Image.Image:
    return Image.new("RGBA", (W, h), PAPER_RGB + (255,))


def text_layer(name: str) -> Image.Image:
    return Image.open(ROOT / "assets" / "text" / f"{name}.png").convert("RGBA")


def stamp_img(sid: str) -> Image.Image:
    return Image.open(ROOT / "assets" / "sprites" / f"stamp_{sid}.png").convert("RGBA")


def polaroid(leg: dict, tilt: float) -> Image.Image:
    """White print with the real photo (assets/photos/<id>.jpg) or a placeholder."""
    cw, ch, b, bb = 440, 390, 18, 66
    card = Image.new("RGBA", (cw, ch), (252, 251, 248, 255))
    iw, ih = cw - 2 * b, ch - b - bb
    photo = None
    for ext in ("jpg", "jpeg", "png"):
        p = PHOTOS / f"{leg['id']}.{ext}"
        if p.exists():
            photo = Image.open(p).convert("RGB")
            break
    if photo is not None:
        s = max(iw / photo.width, ih / photo.height)
        photo = photo.resize((math.ceil(photo.width * s), math.ceil(photo.height * s)), Image.LANCZOS)
        l, t = (photo.width - iw) // 2, (photo.height - ih) // 2
        card.paste(photo.crop((l, t, l + iw, t + ih)), (b, b))
    else:
        ph = Image.new("RGB", (iw, ih), (222, 216, 205))
        d = ImageDraw.Draw(ph)
        f = font(FONT_REG, 30)
        msg = "实拍照片待补"
        tw = d.textlength(msg, font=f)
        d.text(((iw - tw) / 2, ih / 2 - 18), msg, font=f, fill=(150, 143, 131))
        card.paste(ph, (b, b))
    d = ImageDraw.Draw(card)
    cap = f"{leg['stamp']['place']}  ·  {leg['date']}"
    f = font(FONT_REG, 27)
    d.text((b + 4, ch - bb + 16), cap, font=f, fill=(110, 104, 94))
    # shadow + tilt
    pad = 40
    out = Image.new("RGBA", (cw + 2 * pad, ch + 2 * pad), (0, 0, 0, 0))
    sh = Image.new("L", out.size, 0)
    ImageDraw.Draw(sh).rectangle([pad + 4, pad + 10, pad + cw + 4, pad + ch + 10], fill=70)
    sh = sh.filter(ImageFilter.GaussianBlur(12))
    shadow = Image.new("RGBA", out.size, (40, 34, 28, 0))
    shadow.putalpha(sh)
    out.alpha_composite(shadow)
    out.alpha_composite(card, (pad, pad))
    out = out.rotate(tilt, resample=Image.BICUBIC, expand=True)
    return crop_alpha(out)


# ------------------------------------------------------------------ outputs

LAYOUT: dict = {}


def save_jpg(im: Image.Image, name: str, q: int = 84) -> None:
    p = FINAL / name
    im.convert("RGB").save(p, "JPEG", quality=q, optimize=True, progressive=True)


def save_png(im: Image.Image, name: str) -> None:
    p = FINAL / name
    im.save(p, optimize=True)
    try:
        subprocess.run(["pngquant", "--force", "--skip-if-larger", "--quality", "70-95",
                        "--output", str(p), str(p)], check=False, capture_output=True)
    except FileNotFoundError:
        pass


def reg(screen: str, layer: str, name: str, x: int, y: int, im: Image.Image) -> None:
    LAYOUT.setdefault(screen, {})[layer] = {"img": name, "x": x, "y": y, "w": im.width, "h": im.height}


# ------------------------------------------------------------------ screens

def build_cover() -> None:
    cfg = CFG["scenes"]["S00"]
    a = cfg["aircraft"][0]
    off = (0, COVER_SCENE_Y)
    bg = paper(COVER_H)
    sc = scene("S00")
    bg.alpha_composite(sc, (0, COVER_SCENE_Y))
    # flying shadow stays on the pad after take-off
    fly = dict(a, alt=a["takeoff"])
    ground_shadow(bg, fly, off)
    logo = Image.open(ROOT / "assets" / "brand" / "logo_dark.png").convert("RGBA")
    logo = logo.resize((250, round(logo.height * 250 / logo.width)), Image.LANCZOS)
    bg.alpha_composite(logo, ((W - logo.width) // 2, 96))
    bg.alpha_composite(text_layer("text_S00_head"), (0, 150))
    save_jpg(bg, "s00_bg.jpg")
    reg("S00", "bg", "s00_bg.jpg", 0, 0, bg)

    # parked: sprite + its contact shadow, one layer (the patch removes both)
    sp, x, y = sprite_box(a, off)
    park = Image.new("RGBA", (sp.width + 80, sp.height + 60), (0, 0, 0, 0))
    gx, gy = a["g"][0] + off[0], a["g"][1] + off[1]
    px, py = x - 40, y - 20
    sh = soft_ellipse(a["w"] * 0.62, a["w"] * 0.15, 0.36, 9)
    park.alpha_composite(sh, (round(gx - px - sh.width / 2), round(gy - py - sh.height / 2)))
    park.alpha_composite(sp, (x - px, y - py))
    l, t, r, b = park.getchannel("A").getbbox()
    park = park.crop((l, t, r, b))
    save_png(park, "s00_parked.png")
    reg("S00", "parked", "s00_parked.png", px + l, py + t, park)
    save_png(sp, "s00_air.png")
    reg("S00", "air", "s00_air.png", x, y, sp)
    LAYOUT["S00"]["takeoff"] = a["takeoff"]

    title = text_layer("text_S00_title")
    reg("S00", "title", "s00_title.png", 0, 1650, title)
    save_png(title, "s00_title.png")
    arrow = text_layer("text_S00_arrow")
    reg("S00", "arrow", "s00_arrow.png", (W - arrow.width) // 2, 1780, arrow)
    save_png(arrow, "s00_arrow.png")
    hint = Image.open(ROOT / "assets" / "sprites" / "hint_takeoff.png").convert("RGBA")
    reg("S00", "hint", "hint_takeoff.png", (W - hint.width) // 2, 1665, hint)
    save_png(hint, "hint_takeoff.png")
    LAYOUT["S00"]["h"] = COVER_H


ROUTE_Y = 760


def build_preface() -> None:
    bg = Image.open(ROOT / "assets" / "text" / "text_S01.png").convert("RGBA")
    if bg.size != (W, S01_H):
        bg = bg.resize((W, S01_H))
    legs = COPY["legs"]
    n = len(legs)
    x0, x1 = 120, 960
    pts = []
    for i in range(n):
        x = x0 + (x1 - x0) * i / (n - 1)
        y = ROUTE_Y + 70 * math.sin(i / (n - 1) * math.pi * 2.2 + 0.4)
        pts.append((x, y))
    big = Image.new("RGBA", (W * SS, S01_H * SS), (0, 0, 0, 0))
    d = ImageDraw.Draw(big)
    # dashed polyline through a smooth curve
    curve = []
    for i in range(len(pts) - 1):
        (xa, ya), (xb, yb) = pts[i], pts[i + 1]
        for k in range(40):
            t = k / 40
            curve.append((xa + (xb - xa) * t, ya + (yb - ya) * (0.5 - 0.5 * math.cos(math.pi * t))))
    curve.append(pts[-1])
    dash, gap, acc, on = 14, 11, 0.0, True
    for (xa, ya), (xb, yb) in zip(curve, curve[1:]):
        seg = math.hypot(xb - xa, yb - ya)
        if on:
            d.line([(xa * SS, ya * SS), (xb * SS, yb * SS)], fill=(205, 196, 182, 255), width=3 * SS)
        acc += seg
        if acc >= (dash if on else gap):
            acc, on = 0.0, not on
    f = font(FONT_MED, 30 * SS)
    for i, ((x, y), leg) in enumerate(zip(pts, legs)):
        r = 11 * SS
        d.ellipse([x * SS - r, y * SS - r, x * SS + r, y * SS + r], fill=PAPER_RGB + (255,),
                  outline=ORANGE + (255,), width=3 * SS)
        label = leg["stamp"]["code"].replace(" · ", "·")
        tw = d.textlength(label, font=f)
        ly = (y + (24 if i % 2 == 0 else -66)) * SS
        d.text((x * SS - tw / 2, ly), label, font=f, fill=GREY + (255,))
    big = big.resize((W, S01_H), Image.LANCZOS)
    bg.alpha_composite(big)
    save_jpg(bg, "s01_bg.jpg")
    reg("S01", "bg", "s01_bg.jpg", 0, 0, bg)
    # plane dot
    dot = Image.new("RGBA", (64 * SS, 64 * SS), (0, 0, 0, 0))
    dd = ImageDraw.Draw(dot)
    c = 32 * SS
    dd.ellipse([c - 26 * SS, c - 26 * SS, c + 26 * SS, c + 26 * SS], fill=ORANGE + (60,))
    dd.ellipse([c - 14 * SS, c - 14 * SS, c + 14 * SS, c + 14 * SS], fill=ORANGE + (255,))
    dd.ellipse([c - 5 * SS, c - 5 * SS, c + 5 * SS, c + 5 * SS], fill=(255, 255, 255, 255))
    dot = dot.resize((64, 64), Image.LANCZOS)
    save_png(dot, "plane_dot.png")
    reg("S01", "dot", "plane_dot.png", -32, -32, dot)
    # route for the dot: the smooth curve, thinned
    LAYOUT["S01"]["route"] = [(round(x), round(y)) for x, y in curve[::8]] + [tuple(map(round, pts[-1]))]
    LAYOUT["S01"]["h"] = S01_H


def build_leg(i: int, leg: dict) -> None:
    sid = leg["id"]
    cfg = CFG["scenes"][sid]
    odd = i % 2 == 0          # L01, L03 ... : stamp right, photo left
    if cfg.get("photo"):
        odd = cfg["photo"] == "left"
    bg = paper(LEG_H)
    sc = scene(sid)
    flyers = [a for a in cfg["aircraft"] if a.get("alt", 0) > 0]
    for a in sorted(cfg["aircraft"], key=lambda a: a["g"][1]):
        if a.get("alt", 0) > 0:
            ground_shadow(sc, a)
        else:
            place_static(sc, a)
    bg.alpha_composite(sc, (0, 0))
    full = sc.copy()
    if flyers:
        lay, x, y = group_layer(flyers)
        full.alpha_composite(lay, (x, y))
    full.convert("RGB").save(WORK / f"scene_full_{sid}.jpg", quality=90)
    bg.alpha_composite(text_layer(f"text_{sid}"), (0, TEXT_Y))
    name = f"{sid.lower()}_bg.jpg"
    save_jpg(bg, name)
    reg(sid, "bg", name, 0, 0, bg)
    if flyers:
        lay, x, y = group_layer(flyers)
        save_png(lay, f"{sid.lower()}_air.png")
        reg(sid, "air", f"{sid.lower()}_air.png", x, y, lay)
    st = stamp_img(sid)
    sx = W - 34 - st.width if odd else 34
    reg(sid, "stamp", f"stamp_{sid}.png", sx, 36, st)
    save_png(st, f"stamp_{sid}.png")
    ph = polaroid(leg, 3.5 if odd else -3.5)
    px = 26 if odd else W - 26 - ph.width
    reg(sid, "photo", f"photo_{sid}.png", px, 600, ph)
    save_png(ph, f"photo_{sid}.png")
    hint = Image.open(ROOT / "assets" / "sprites" / "hint_stamp.png").convert("RGBA")
    hx = W - 70 - hint.width if odd else 70
    reg(sid, "hint", "hint_stamp.png", hx, 935, hint)
    save_png(hint, "hint_stamp.png")
    LAYOUT[sid]["h"] = LEG_H
    LAYOUT[sid]["side"] = "right" if odd else "left"


def build_end() -> None:
    cfg = CFG["scenes"]["S11"]
    h = S11_TEXT_Y + 440
    bg = paper(h)
    sc = scene("S11")
    for a in cfg["aircraft"]:
        place_static(sc, a)
    bg.alpha_composite(sc, (0, 0))
    st = stamp_img("S11")
    st = st.rotate(-6, resample=Image.BICUBIC, expand=True)
    bg.alpha_composite(st, (W - 40 - st.width, 40))
    bg.alpha_composite(text_layer("text_S11"), (0, S11_TEXT_Y))
    save_jpg(bg, "s11_bg.jpg")
    reg("S11", "bg", "s11_bg.jpg", 0, 0, bg)
    LAYOUT["S11"]["h"] = h


def build_egg_button() -> None:
    h = 360
    bg = paper(h)
    d = ImageDraw.Draw(bg)
    # thin dashed rule on top, like a perforated page
    for x in range(60, W - 60, 24):
        d.line([(x, 20), (x + 12, 20)], fill=(214, 207, 194), width=2)
    f = font(FONT_REG, 34)
    msg = "2026 飞行日志总表"
    tw = d.textlength(msg, font=f)
    d.text(((W - tw) / 2 + 60, 120), msg, font=f, fill=INK)
    hint = Image.open(ROOT / "assets" / "sprites" / "hint_expand.png").convert("RGBA")
    bg.alpha_composite(hint, ((W - hint.width) // 2 + 60, 200))
    save_jpg(bg, "egg_btn.jpg", q=88)
    reg("EGG", "btn", "egg_btn.jpg", 0, 0, bg)
    # notebook icon, wobbles (separate layer)
    S = SS
    ic = Image.new("RGBA", (150 * S, 170 * S), (0, 0, 0, 0))
    di = ImageDraw.Draw(ic)
    di.rounded_rectangle([18 * S, 14 * S, 128 * S, 158 * S], radius=10 * S, fill=(52, 52, 56, 255))
    di.rounded_rectangle([12 * S, 10 * S, 122 * S, 154 * S], radius=10 * S, fill=(29, 29, 31, 255))
    di.rectangle([92 * S, 10 * S, 104 * S, 154 * S], fill=ORANGE + (255,))
    fi = font(FONT_MED, 20 * S)
    for k, line in enumerate(("FLIGHT", "LOG", "2026")):
        di.text((24 * S, (34 + 28 * k) * S), line, font=fi, fill=(242, 238, 230, 255))
    ic = ic.resize((150, 170), Image.LANCZOS)
    save_png(ic, "egg_icon.png")
    reg("EGG", "icon", "egg_icon.png", round((W - tw) / 2 + 60 - 190), 92, ic)
    LAYOUT["EGG"]["h"] = h


def preview() -> None:
    """After-click state of every screen stacked into one tall JPG per screen."""
    for key, lay in LAYOUT.items():
        if "h" not in lay:
            continue
        canvas = paper(lay["h"])
        order = ["bg", "air", "title", "arrow", "photo", "stamp", "icon"]
        for ln in order:
            if ln in lay:
                L = lay[ln]
                im = Image.open(FINAL / L["img"]).convert("RGBA")
                y = L["y"] - (lay.get("takeoff", 0) if (key == "S00" and ln == "air") else 0)
                canvas.alpha_composite(im, (max(L["x"], 0), y) if ln != "icon" else (L["x"], L["y"]))
        canvas.convert("RGB").save(WORK / f"preview_{key}.jpg", quality=80)


def uniquify_sizes() -> None:
    """Give every uploaded image its own pixel size (transparent padding on PNGs), so
    match_urls.py can tell look-alikes apart (photo placeholders, the same aircraft at
    two widths). Padding is right/bottom and the layer is drawn unscaled, so nothing moves."""
    seen: dict[tuple[int, int], str] = {}
    files: dict[str, list[dict]] = {}
    for lay in LAYOUT.values():
        for v in lay.values():
            if isinstance(v, dict) and "img" in v:
                files.setdefault(v["img"], []).append(v)
    for name in sorted(files, key=lambda n: (not n.endswith(".jpg"), n)):
        im = Image.open(FINAL / name)
        size = im.size
        if size in seen and name.endswith(".png"):
            w, h = size
            while (w, h) in seen:
                w += 1
                h += 1
            pad = Image.new("RGBA", (w, h), (0, 0, 0, 0))
            pad.alpha_composite(im.convert("RGBA"))
            save_png(pad, name)
            size = pad.size
        seen[size] = name
        for v in files[name]:
            v["w"], v["h"] = size


def main() -> None:
    FINAL.mkdir(parents=True, exist_ok=True)
    WORK.mkdir(parents=True, exist_ok=True)
    build_cover()
    build_preface()
    for i, leg in enumerate(COPY["legs"]):
        build_leg(i, leg)
    build_end()
    build_egg_button()
    uniquify_sizes()
    (FINAL / "layout.json").write_text(json.dumps(LAYOUT, ensure_ascii=False, indent=1), encoding="utf-8")
    if "--preview" in sys.argv:
        preview()
    sizes = {p.name: p.stat().st_size // 1024 for p in sorted(FINAL.iterdir()) if p.suffix in (".jpg", ".png")}
    print(json.dumps(sizes, ensure_ascii=False))
    print("total", sum(sizes.values()), "KB")


if __name__ == "__main__":
    main()
