"""Leg screens as visa pages of the flight log.

Every leg page shares one system: security print in the leg's tint, a giant typographic
watermark behind the diorama, the diorama cut out of its backdrop, bilingual title/body,
entry fields and two MRZ lines. Each leg then gets its own tap: L02 thaws the frosted page
and heats the battery; L07 unboxes a crate and the dealers' test flights glide in.

python3 build/v2/legs.py [L02 L07]  -> assets/v2/l0x_*.jpg|png + assets/v2/layout_legs.json
"""
from __future__ import annotations

import json
import math
import random
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageChops

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import kit as K  # noqa: E402
from kit import E  # noqa: E402

ROOT = K.ROOT
OUT = ROOT / "assets" / "v2"
WORK = ROOT / "assets" / "work" / "v2"
COPY = {l["id"]: l for l in json.loads((ROOT / "content" / "copy.json").read_text(encoding="utf-8"))["legs"]}
W, H = 1080, 1800
HINT_Y = 1084                       # hint pill row, between hero and text
COLD = "#5F89A6"

# ---------------------------------------------------------------- per-leg content

LEGS = {
    "L02": dict(
        scene="L02_v1", obj_w=900, obj_bottom=1066, obj_cx=540,
        watermark="−30°C", wm_size=372, wm_y=468,
        sub="SPRING FESTIVAL GALA · −30°C",
        fields=[("口岸", "Port", "央视春晚"), ("事由", "Purpose", "低温飞行"),
                ("机型", "Aircraft", "Urban"), ("日期", "Date", "2026.02")],
        mrz=[("V", "CFY", "LEG02", "", "CCTV SPRING GALA"), ("URBAN", "", "2602", "M30C", "THERMAL OK")],
        air=[dict(sprite="urban_pilot", g=(372, 792), w=330, alt=150)],
        hint="轻触 · 给电池加热",
        text_w=760,
        photo=dict(x=626, y=150, w=384, rot=4, caption="春晚现场 · 2026.02"),
        stamp=dict(key="L02", cx=640, cy=548, scale=.66),
        cols=[70, 308, 546, 784],
    ),
    "L07": dict(
        scene="L07_v1", obj_w=780, obj_bottom=1050, obj_cx=420,
        watermark="CANADA", wm_size=262, wm_y=420,
        sub="FIRST DELIVERIES",
        fields=[("口岸", "Port", "加拿大"), ("事由", "Purpose", "交付 · 试飞"),
                ("机型", "Aircraft", "Dream Pro · ST"), ("日期", "Date", "2026 Q3")],
        mrz=[("V", "CFY", "LEG07", "", "DELIVERY NORTH AMERICA"), ("DREAMPRO", "DREAMST", "", "2026Q3", "DEALER TEST")],
        air=[dict(sprite="dreampro_pilot", g=(300, 640), w=330, alt=120),
             dict(sprite="dreamst_pilot", g=(590, 760), w=330, alt=120)],
        hint="轻触 · 开箱验货",
        text_w=650,
        crate=dict(cx=790, bottom=1000, w=262),
        photo=dict(x=636, y=146, w=374, rot=-3, caption="加拿大 · 经销商试飞"),
        stamp=dict(key="L07", cx=858, cy=1262, scale=.56),
        cols=[70, 262, 486, 836],
    ),
}

# ---------------------------------------------------------------- dot-matrix perforation (passport serial)

DOT_FONT = {
    "0": ["01110", "10001", "10011", "10101", "11001", "10001", "01110"],
    "1": ["00100", "01100", "00100", "00100", "00100", "00100", "01110"],
    "2": ["01110", "10001", "00001", "00010", "00100", "01000", "11111"],
    "3": ["11110", "00001", "00001", "01110", "00001", "00001", "11110"],
    "4": ["00010", "00110", "01010", "10010", "11111", "00010", "00010"],
    "5": ["11111", "10000", "11110", "00001", "00001", "10001", "01110"],
    "6": ["00110", "01000", "10000", "11110", "10001", "10001", "01110"],
    "7": ["11111", "00001", "00010", "00100", "01000", "01000", "01000"],
    "8": ["01110", "10001", "10001", "01110", "10001", "10001", "01110"],
    "9": ["01110", "10001", "10001", "01111", "00001", "00010", "01100"],
    "C": ["01110", "10001", "10000", "10000", "10000", "10001", "01110"],
    "F": ["11111", "10000", "10000", "11110", "10000", "10000", "10000"],
}


def perforation(text: str, x: float, y: float, pitch: float = 8.5, r: float = 2.4) -> str:
    """Laser-perforated serial along the page edge (one glyph under the other)."""
    out = []
    for gi, ch in enumerate(text):
        for row, bits in enumerate(DOT_FONT[ch]):
            for col, b in enumerate(bits):
                if b == "1":
                    cx, cy = x + col * pitch, y + gi * 8 * pitch + row * pitch
                    out.append(f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r}" fill="#D8CEBD"/>'
                               f'<circle cx="{cx + .5:.1f}" cy="{cy + .6:.1f}" r="{r - .9}" fill="#EDE6DA"/>')
    return "".join(out)


# ---------------------------------------------------------------- frost (procedural fern crystals)

def frost_svg(seed: int = 4) -> str:
    rng = random.Random(seed)
    lines: list[tuple[list, float]] = []

    def grow(x, y, ang, length, depth, width):
        pts = [(x, y)]
        seg = 4.2
        n = max(2, int(length / seg))
        for i in range(1, n + 1):
            ang += rng.gauss(0, 0.045)
            x += seg * math.cos(ang)
            y += seg * math.sin(ang)
            pts.append((x, y))
            if depth > 0 and i % 2 == 0 and i < n - 1:
                rem = (n - i) * seg
                for s in (-1, 1):
                    if rng.random() < 0.82:
                        grow(x, y, ang + s * math.radians(rng.uniform(54, 66)), rem * rng.uniform(0.18, 0.40),
                             depth - 1, width * 0.6)
        lines.append((pts, width))

    def seed_edge(x0, y0, x1, y1, inward, step):
        L = math.hypot(x1 - x0, y1 - y0)
        t = rng.uniform(0, step)
        while t < L:
            f = t / L
            corner = max(0.0, 1 - min(f, 1 - f) * 2.6)            # 1 at corners, 0 mid-edge
            length = rng.uniform(40, 120) + corner * rng.uniform(120, 260)
            ang = inward + rng.gauss(0, 0.42)
            grow(x0 + (x1 - x0) * f, y0 + (y1 - y0) * f, ang, length, 3 if length > 120 else 2,
                 rng.uniform(1.2, 2.0))
            t += step * rng.uniform(0.6, 1.3)

    seed_edge(0, 0, W, 0, math.pi / 2, 52)
    seed_edge(0, H, W, H, -math.pi / 2, 52)
    seed_edge(0, 0, 0, H, 0, 58)
    seed_edge(W, 0, W, H, math.pi, 58)
    by_w: dict[float, list[str]] = {}
    for pts, w in lines:
        key = round(w, 1)
        by_w.setdefault(key, []).append("M" + " L".join(f"{x:.1f} {y:.1f}" for x, y in pts))
    paths = "".join(f'<path d="{" ".join(ds)}" stroke-width="{w}"/>' for w, ds in sorted(by_w.items()))
    return f'<g fill="none" stroke="#FFFFFF" stroke-linecap="round" stroke-linejoin="round">{paths}</g>'


def frost_layer() -> str:
    defs = """
      <filter id="fglow" x="-5%" y="-5%" width="110%" height="110%">
        <feGaussianBlur in="SourceGraphic" stdDeviation="2.2" result="b"/>
        <feMerge><feMergeNode in="b"/><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>
      <filter id="edgeblur" x="-20%" y="-20%" width="140%" height="140%"><feGaussianBlur stdDeviation="70"/></filter>
      <filter id="speck" x="0" y="0" width="100%" height="100%">
        <feTurbulence type="fractalNoise" baseFrequency="0.55" numOctaves="2" seed="9"/>
        <feColorMatrix type="matrix" values="0 0 0 0 1  0 0 0 0 1  0 0 0 0 1  0 0 0 2.6 -1.35"/></filter>
      <mask id="edge" maskUnits="userSpaceOnUse" x="0" y="0" width="1080" height="1800">
        <rect width="1080" height="1800" fill="#fff"/>
        <rect x="120" y="150" width="840" height="1500" rx="200" fill="#000" filter="url(#edgeblur)"/></mask>"""
    body = (f'<g mask="url(#edge)"><rect width="{W}" height="{H}" fill="#EEF5FA" opacity=".64"/>'
            f'<rect width="{W}" height="{H}" filter="url(#speck)" opacity=".9"/></g>'
            f'<g filter="url(#fglow)" opacity=".92">{frost_svg()}</g>')
    return K.svg(W, H, body, defs)


# ---------------------------------------------------------------- pieces

def diorama(scene_key: str) -> tuple[Path, Path]:
    WORK.mkdir(parents=True, exist_ok=True)
    p, ps = WORK / f"cut_{scene_key}.png", WORK / f"cutsh_{scene_key}.png"
    if not p.exists():
        from scene_prep import cutout_scene
        src = (ROOT / "assets/style/style_ref.png" if scene_key == "style_ref"
               else ROOT / "assets/raw/round1" / f"{scene_key}.png")
        o, sh = cutout_scene(Image.open(src))
        o.save(p)
        a = np.asarray(sh).astype(np.float32) / 255 * 1.14
        rgba = np.zeros((*a.shape, 4), np.uint8)
        rgba[..., :3] = (40, 30, 22)
        rgba[..., 3] = (np.clip(a, 0, 1) * 255).astype(np.uint8)
        Image.fromarray(rgba, "RGBA").save(ps)
    return p, ps


def scene_map(spec: dict, p_cut: Path) -> tuple[float, float, float]:
    """scale k and offset (ox, oy) that place the 1080 scene so its object has obj_w / obj_cx / obj_bottom."""
    a = Image.open(p_cut).getchannel("A").point(lambda v: 255 if v > 20 else 0)
    x0, y0, x1, y1 = a.getbbox()
    k = spec["obj_w"] / (x1 - x0)
    ox = spec["obj_cx"] - k * (x0 + x1) / 2
    oy = spec["obj_bottom"] - k * y1
    return k, ox, oy


def aircraft_layers(spec: dict, k: float, ox: float, oy: float) -> tuple[Image.Image, dict, Image.Image]:
    """(group sprite, its box, full-page shadow layer) for the flying aircraft of a leg."""
    from compose import CFG, soft_ellipse, sprite
    shadow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    boxes = []
    for a in spec["air"]:
        w = round(a["w"] * k)
        alt = a["alt"] * k
        gx, gy = ox + a["g"][0] * k, oy + a["g"][1] * k
        sp = sprite(a["sprite"], w)
        fx, fy = CFG["sprites"][a["sprite"]]["foot"]
        boxes.append((sp, round(gx - fx * sp.width), round(gy - alt - fy * sp.height), gy))
        sh = soft_ellipse(w * 0.58, w * 0.16, 0.36, 10 + alt * 0.05)
        shadow.alpha_composite(sh, (round(gx - sh.width / 2), round(gy - sh.height / 2)))
    x0 = min(b[1] for b in boxes)
    y0 = min(b[2] for b in boxes)
    x1 = max(b[1] + b[0].width for b in boxes)
    y1 = max(b[2] + b[0].height for b in boxes)
    grp = Image.new("RGBA", (x1 - x0, y1 - y0), (0, 0, 0, 0))
    for sp, x, y, _ in sorted(boxes, key=lambda b: b[3]):
        grp.alpha_composite(sp, (x - x0, y - y0))
    return grp, dict(x=x0, y=y0, w=x1 - x0, h=y1 - y0), shadow


def watermark(text: str, size: int, y: float, tint: str) -> str:
    defs = (f'<pattern id="wv" width="36" height="7" patternUnits="userSpaceOnUse" patternTransform="rotate(-8)">'
            f'<path d="M0 3.5 Q9 0.5 18 3.5 T36 3.5" fill="none" stroke="{tint}" stroke-width="1.25"/></pattern>')
    t = (f'x="{W / 2}" y="{y}" text-anchor="middle" font-family="IBM Plex Sans Condensed" font-weight="700" '
         f'font-size="{size}" letter-spacing="-4"')
    body = (f'<text {t} fill="none" stroke="{tint}" stroke-width="9" stroke-linejoin="round" opacity=".42">{E(text)}</text>'
            f'<text {t} fill="none" stroke="{K.PAGE}" stroke-width="5" stroke-linejoin="round">{E(text)}</text>'
            f'<text {t} fill="url(#wv)">{E(text)}</text>')
    return K.svg(W, H, body, defs)


def security(tint: str, tint2: str, leg_no: str) -> str:
    seam = ('<linearGradient id="seam" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#5A4632" stop-opacity=".16"/>'
            '<stop offset="1" stop-color="#5A4632" stop-opacity="0"/></linearGradient>'
            '<radialGradient id="pv" cx=".5" cy=".5" r=".75"><stop offset=".6" stop-color="#7A6248" stop-opacity="0"/>'
            '<stop offset="1" stop-color="#7A6248" stop-opacity=".10"/></radialGradient>')
    body = "".join([
        f'<rect width="{W}" height="{H}" fill="{K.PAGE}"/>',
        K.line_field(W, H, tint2, gap=8, amp=6, period=260, width=.55, opacity=.55),
        K.spiro(540, 640, 330, 121, 150, tint, .7, .30),
        K.rosette(540, 640, 150, 10, 30, 12, 8, tint, .7, .28),
        K.wave_band(60, W - 60, 128, 22, 7, 10, tint, .9, .85),
        K.wave_band(60, W - 60, 1612, 18, 6, 13, tint2, .9, .9),
        K.rosette(958, 1690, 30, 4, 16, 5, 5, tint, .8, .55),
        perforation("CF" + leg_no, 1030, 560),
        f'<rect width="{W}" height="{H}" fill="url(#pv)"/>',
        f'<rect width="{W}" height="30" fill="url(#seam)"/><rect width="{W}" height="1.5" fill="#DCD2C2"/>',
    ])
    return K.svg(W, H, body, seam)


def text_block(leg_id: str, spec: dict) -> str:
    c = COPY[leg_id]
    no = leg_id[1:]
    tw = spec["text_w"]
    head = (f'<div style="position:absolute;left:64px;top:62px;font:500 23px/1 {K.F_CJK};letter-spacing:7px;color:{K.INK}">'
            f'飞行日志 <span style="font:300 21px/1 {K.F_SANS};letter-spacing:5px;color:{K.GREY}">FLIGHT LOG · 2026</span></div>'
            f'<div style="position:absolute;right:64px;top:58px;font:400 24px/1 {K.F_MONO};letter-spacing:3px;color:{K.GREY}">'
            f'签证页 VISA <span style="color:{K.ORANGE};font-weight:600">{no}</span><span style="opacity:.6"> / 09</span></div>')
    title = (f'<div style="position:absolute;left:70px;top:1152px;width:{tw}px">'
             f'<div style="font:500 24px/1 {K.F_MONO};letter-spacing:4px;color:{K.ORANGE}">{E(c["date"].replace(".", " · "))}'
             f'<span style="color:{K.GREY};margin-left:22px;letter-spacing:3px">{E(spec["sub"])}</span></div>'
             f'<div style="font:700 74px/1.12 {K.F_CJK};color:{K.INK};margin-top:22px;letter-spacing:1px">{E(c["title"])}</div>'
             f'<div style="font:400 35px/1.62 {K.F_CJK};color:{K.BODY};margin-top:22px;text-align:justify">{E(c["body"])}</div></div>')
    cols = spec.get("cols", [70, 308, 546, 784]) + [1010]
    fields = "".join(K.field(cn, en, v, cols[i], 1498, w=cols[i + 1] - cols[i] - 12, vsize=31, mono=False)
                     for i, (cn, en, v) in enumerate(spec["fields"]))
    rule = (f'<div style="position:absolute;left:70px;top:1476px;width:940px;height:1.5px;background:#D9D0C1"></div>')
    mrz = K.mrz([K.mrz_line(*spec["mrz"][0], n=36), K.mrz_line(*spec["mrz"][1], n=36)], 70, 1640, size=31,
                spacing=3.4, opacity=.8)
    micro = K.microtext(70, 1757, 820, size=11)
    page_no = (f'<div style="position:absolute;right:64px;top:1752px;font:500 20px/1 {K.F_MONO};letter-spacing:3px;'
               f'color:{K.GREY}">— {no} —</div>')
    return head + title + rule + fields + mrz + micro + page_no


def img(path: Path, x, y, w=None, extra="") -> str:
    ws = f"width:{w}px;" if w else ""
    return f'<img src="{K.data_uri(path)}" style="position:absolute;left:{x}px;top:{y}px;{ws}{extra}">'


# ---------------------------------------------------------------- L02 battery

BAT = dict(x=880, y=1196, w=110, h=200)


def battery(warm: bool) -> tuple[str, list[dict]]:
    """Battery gauge beside the text: cold blue and empty, or warm with its slots ready to fill."""
    x, y, w, h = BAT["x"], BAT["y"], BAT["w"], BAT["h"]
    col = K.ORANGE if warm else COLD
    slots, pad, gap = 4, 13, 8
    sh = (h - 2 * pad - (slots - 1) * gap) / slots
    bars = [dict(x=x + pad, y=round(y + h - pad - (i + 1) * sh - i * gap, 1), w=w - 2 * pad, h=round(sh, 1))
            for i in range(slots)]
    body = (f'<rect x="{x + w / 2 - 22}" y="{y - 13}" width="44" height="16" rx="5" fill="{col}"/>'
            f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="20" fill="{K.PAGE}" stroke="{col}" stroke-width="5"/>')
    for b in bars:
        body += (f'<rect x="{b["x"]}" y="{b["y"]}" width="{b["w"]}" height="{b["h"]}" rx="6" fill="none" '
                 f'stroke="{col}" stroke-width="1.6" stroke-dasharray="3 4" opacity=".7"/>')
    if not warm:
        cx, cy = x + w / 2, y + h / 2
        arms = "".join(f'<g transform="rotate({a} {cx} {cy})"><line x1="{cx}" y1="{cy - 34}" x2="{cx}" y2="{cy + 34}"/>'
                       f'<polyline points="{cx - 9},{cy - 26} {cx},{cy - 17} {cx + 9},{cy - 26}"/>'
                       f'<polyline points="{cx - 9},{cy + 26} {cx},{cy + 17} {cx + 9},{cy + 26}"/></g>'
                       for a in (0, 60, 120))
        body += f'<g stroke="{COLD}" stroke-width="4" stroke-linecap="round" fill="none">{arms}</g>'
    label = ("热管理 · ON" if warm else "低温 · −30°C")
    html = (K.svg(W, H, body)
            + f'<div style="position:absolute;left:{x - 40}px;top:{y + h + 22}px;width:{w + 80}px;text-align:center;'
              f'font:500 19px/1.5 {K.F_SANS};letter-spacing:2px;color:{K.GREY}">电池 BATTERY<br>'
              f'<span style="font:600 22px/1.6 {K.F_MONO};color:{col};letter-spacing:1px">{label}</span></div>')
    return html, bars


# ---------------------------------------------------------------- L07 crate

def crate_layers(spec: dict) -> dict:
    """Closed crate and opened crate (+ Dream Pro on its pallet) with shadows, as page-sized HTML."""
    from compose import soft_ellipse, sprite
    c = spec["crate"]
    closed = Image.open(ROOT / "assets/raw/props_v2/crate_closed_v1.png").convert("RGBA")
    closed = closed.crop(closed.getchannel("A").point(lambda v: 255 if v > 24 else 0).getbbox())
    opened = Image.open(ROOT / "assets/raw/props_v2/crate_open_v2.png").convert("RGBA")
    opened = opened.crop(opened.getchannel("A").point(lambda v: 255 if v > 24 else 0).getbbox())
    wc = c["w"]
    hc = round(closed.height * wc / closed.width)
    closed = closed.resize((wc, hc), Image.LANCZOS)
    xc, yc = round(c["cx"] - wc / 2), round(c["bottom"] - hc)
    pal = (c["cx"], yc + 0.86 * hc)                          # pallet centre of the closed crate
    wo = round(wc * 1.64)
    ho = round(opened.height * wo / opened.width)
    opened = opened.resize((wo, ho), Image.LANCZOS)
    xo, yo = round(pal[0] - 0.506 * wo), round(pal[1] - 0.59 * ho)
    ac = sprite("dreampro_empty", round(wo * 0.6))
    xa, ya = round(xo + 0.19 * wo), round(yo + 0.205 * wo)
    WORK.mkdir(parents=True, exist_ok=True)
    closed.save(WORK / "crate_closed.png")
    opened.save(WORK / "crate_open.png")
    ac.save(WORK / "crate_pro.png")
    sh_c = soft_ellipse(wc * 1.02, wc * 0.30, 0.34, 14)
    sh_o = soft_ellipse(wo * 0.98, ho * 0.62, 0.20, 18)
    sh_a = soft_ellipse(ac.width * 0.52, ac.width * 0.12, 0.28, 9)
    sh_c.save(WORK / "crate_sh_c.png")
    sh_o.save(WORK / "crate_sh_o.png")
    sh_a.save(WORK / "crate_sh_a.png")
    closed_html = (img(WORK / "crate_sh_c.png", round(c["cx"] - sh_c.width / 2 + 8), round(c["bottom"] - sh_c.height / 2 - 18))
                   + img(WORK / "crate_closed.png", xc, yc))
    open_html = (img(WORK / "crate_sh_o.png", round(xo + wo / 2 - sh_o.width / 2 + 6), round(yo + ho * 0.55 - sh_o.height / 2))
                 + img(WORK / "crate_open.png", xo, yo)
                 + img(WORK / "crate_sh_a.png", round(pal[0] - sh_a.width / 2), round(pal[1] - 10 - sh_a.height / 2))
                 + img(WORK / "crate_pro.png", xa, ya))
    return dict(closed=closed_html, open=open_html)


# ---------------------------------------------------------------- shared small layers

def photo_card(caption: str, w: int, rot: float) -> tuple[str, int, int]:
    """Placeholder instant photo pinned to the page (the real photo replaces the grey area)."""
    pw = w - 28
    ph = round(pw * 0.80)
    hh = ph + 28 + 66
    cam = (f'<svg width="64" height="50" viewBox="0 0 64 50" style="display:block;margin:0 auto 14px">'
           f'<rect x="3" y="10" width="58" height="37" rx="8" fill="none" stroke="#A49C8F" stroke-width="3.5"/>'
           f'<rect x="21" y="3" width="22" height="10" rx="3" fill="#A49C8F"/>'
           f'<circle cx="32" cy="28" r="11" fill="none" stroke="#A49C8F" stroke-width="3.5"/></svg>')
    pad = 40
    box = (f'<div style="position:absolute;left:{pad}px;top:{pad}px;width:{w}px;height:{hh}px;background:#FDFBF7;'
           f'transform:rotate({rot}deg);box-shadow:0 18px 30px rgba(60,45,30,.22),0 3px 6px rgba(60,45,30,.16)">'
           f'<div style="position:absolute;left:14px;top:14px;width:{pw}px;height:{ph}px;'
           f'background:linear-gradient(160deg,#E4DED3,#D5CEC1)">'
           f'<div style="position:absolute;left:0;right:0;top:{ph / 2 - 56}px;text-align:center;font:500 24px/1.6 {K.F_CJK};'
           f'color:#9A9285;letter-spacing:3px">{cam}实拍照片 · 待补</div></div>'
           f'<div style="position:absolute;left:18px;bottom:20px;font:500 20px/1 {K.F_MONO};letter-spacing:2px;'
           f'color:{K.GREY}">{E(caption)}</div></div>')
    return box, w + 2 * pad, hh + 2 * pad


def hint_pill(text: str) -> tuple[str, int, int]:
    w, h = 26 * len(text) + 120, 64
    pad = 16
    html = (f'<div style="position:absolute;left:{pad}px;top:{pad}px;width:{w}px;height:{h}px;border-radius:32px;'
            f'background:{K.INK};box-shadow:0 8px 18px rgba(29,29,31,.22);display:flex;align-items:center;justify-content:center;'
            f'font:500 26px/1 {K.F_CJK};letter-spacing:3px;color:#F6F2EA">'
            f'<span style="width:14px;height:14px;border-radius:7px;background:{K.ORANGE};margin-right:16px;'
            f'box-shadow:0 0 0 6px rgba(255,90,0,.25)"></span>{E(text)}</div>')
    return html, w + 2 * pad, h + 2 * pad


# ---------------------------------------------------------------- build

def save_jpg(png: Path, jpg: Path, q: int = 86) -> None:
    Image.open(png).convert("RGB").save(jpg, quality=q, optimize=True, progressive=True)


def build_leg(leg_id: str) -> dict:
    spec = LEGS[leg_id]
    tint, tint2 = K.TINTS[leg_id]
    lo = leg_id.lower()
    p_cut, p_sh = diorama(spec["scene"])
    k, ox, oy = scene_map(spec, p_cut)
    size = round(1080 * k)
    grp, gbox, air_shadow = aircraft_layers(spec, k, ox, oy)
    grp.save(OUT / f"{lo}_air.png")
    air_shadow.save(WORK / f"{lo}_airsh.png")

    base = (security(tint, tint2, leg_id[1:])
            + watermark(spec["watermark"], spec["wm_size"], spec["wm_y"], tint)
            + img(p_sh, round(ox), round(oy), size) + img(p_cut, round(ox), round(oy), size))
    text = text_block(leg_id, spec)
    layout: dict = dict(h=H, air=dict(img=f"{lo}_air.png", **gbox))
    jobs = []
    if leg_id == "L02":
        cold, _ = battery(False)
        warm, bars = battery(True)
        page = base + img(WORK / f"{lo}_airsh.png", 0, 0) + text
        jobs += [dict(html=page + cold + frost_layer(), width=W, height=H, out=str(WORK / f"{lo}_static.png")),
                 dict(html=page + warm, width=W, height=H, out=str(WORK / f"{lo}_after.png"))]
        layout.update(bars=bars, static=f"{lo}_frost.jpg", after=f"{lo}_page.jpg")
    elif leg_id == "L07":
        cr = crate_layers(spec)
        page_c = base + cr["closed"] + text
        page_o = base + img(WORK / f"{lo}_airsh.png", 0, 0) + cr["open"] + text
        jobs += [dict(html=page_c, width=W, height=H, out=str(WORK / f"{lo}_static.png")),
                 dict(html=page_o, width=W, height=H, out=str(WORK / f"{lo}_after.png"))]
        layout.update(static=f"{lo}_page.jpg")
    # photo, stamp, hint
    ph = spec["photo"]
    box, pw, phh = photo_card(ph["caption"], ph["w"], ph["rot"])
    jobs.append(dict(html=box, width=pw, height=phh, out=str(OUT / f"{lo}_photo.png")))
    layout["photo"] = dict(img=f"{lo}_photo.png", x=ph["x"] - 40, y=ph["y"] - 40, w=pw, h=phh)
    pill, hw, hh = hint_pill(spec["hint"])
    jobs.append(dict(html=pill, width=hw, height=hh, out=str(OUT / f"{lo}_hint.png")))
    layout["hint"] = dict(img=f"{lo}_hint.png", x=round(W / 2 - hw / 2), y=HINT_Y - 16, w=hw, h=hh)
    K.render(jobs)

    st = Image.open(OUT / f"stamp_{spec['stamp']['key']}.png")
    sc = spec["stamp"].get("scale", 1)
    st = st.resize((round(st.width * sc), round(st.height * sc)), Image.LANCZOS)
    st.save(OUT / f"{lo}_stamp.png")
    layout["stamp"] = dict(img=f"{lo}_stamp.png", x=round(spec["stamp"]["cx"] - st.width / 2),
                           y=round(spec["stamp"]["cy"] - st.height / 2), w=st.width, h=st.height)
    if leg_id == "L02":
        save_jpg(WORK / f"{lo}_static.png", OUT / f"{lo}_frost.jpg")
        save_jpg(WORK / f"{lo}_after.png", OUT / f"{lo}_page.jpg")
    else:
        save_jpg(WORK / f"{lo}_static.png", OUT / f"{lo}_page.jpg")
        a = Image.open(WORK / f"{lo}_static.png").convert("RGB")
        b = Image.open(WORK / f"{lo}_after.png").convert("RGB")
        diff = ImageChops.difference(a, b).convert("L").point(lambda v: 255 if v > 3 else 0)
        x0, y0, x1, y1 = diff.getbbox()
        x0, y0, x1, y1 = max(0, x0 - 6), max(0, y0 - 6), min(W, x1 + 6), min(H, y1 + 6)
        b.crop((x0, y0, x1, y1)).save(OUT / f"{lo}_open.jpg", quality=88, optimize=True)
        layout["open"] = dict(img=f"{lo}_open.jpg", x=x0, y=y0, w=x1 - x0, h=y1 - y0)
    return layout


def main(ids: list[str]) -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    WORK.mkdir(parents=True, exist_ok=True)
    lp = OUT / "layout_legs.json"
    layout = json.loads(lp.read_text()) if lp.exists() else {}
    for i in ids:
        layout[i] = build_leg(i)
        print("built", i)
    lp.write_text(json.dumps(layout, indent=1, ensure_ascii=False))


if __name__ == "__main__":
    main(sys.argv[1:] or list(LEGS))
